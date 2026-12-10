"""Projeta os exemplos RDF como property graph, preservando IRIs e relatores."""

from collections import defaultdict
from pathlib import Path
import importlib.util
import json
import re
from rdflib import Graph, URIRef, Literal, RDF, RDFS, XSD

BASE = Path(__file__).resolve().parents[2]
PASTA = Path(__file__).resolve().parent
O = "https://w3id.org/oris-es#"
E = "https://example.org/oris-es/dados/"
DATASET = "oris-es-exemplos"


def carregar():
    spec = importlib.util.spec_from_file_location(
        "csv_dominio", BASE / "04-implementacoes/mapeamentos/csv_dominio.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    dados = modulo.converter()
    ontologia = Graph().parse(BASE / "01-ontologia/oris_es.ttl")
    from pyshacl import validate
    valido, _, texto = validate(dados, ont_graph=ontologia, inference="rdfs",
        shacl_graph=Graph().parse(BASE / "01-ontologia/restricoes.ttl"), advanced=True)
    if not valido:
        raise ValueError("Os CSVs não satisfazem o SHACL da ORIS-ES:\n" + texto)
    return dados, ontologia


def identificador(iri):
    local = str(iri).removeprefix(O)
    if not str(iri).startswith(O) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]*", local):
        raise ValueError(f"Identificador fora do vocabulário suportado: {iri}")
    return local


def projetar(dados, ontologia):
    """Materializa somente subclasse, subpropriedade, domínio e imagem RDFS.

    Não executa inferência OWL. Tipos de terceiros podem participar do fechamento,
    mas só as classes ORIS-ES tornam-se rótulos. Relatores continuam sendo nós.
    """
    esquema = ontologia + dados
    individuos = {s for s, p, o in dados if p != RDFS.subClassOf}
    individuos.update(o for s, p, o in dados if isinstance(o, URIRef)
                      and p not in (RDF.type, RDFS.subClassOf))
    if any(not isinstance(i, URIRef) or not str(i).startswith(E) for i in individuos):
        raise ValueError("A projeção aceita os indivíduos nomeados do exemplo ORIS-ES.")
    tipos = defaultdict(set)
    atributos = defaultdict(lambda: defaultdict(set))
    arestas = {}
    for s, p, o in dados:
        if p == RDFS.subClassOf:
            continue
        if p == RDF.type:
            tipos[s].add(o)
            continue
        for prop in esquema.transitive_objects(p, RDFS.subPropertyOf):
            if not str(prop).startswith(O):
                continue
            tipos[s].update(t for t in esquema.objects(prop, RDFS.domain) if isinstance(t, URIRef))
            if isinstance(o, URIRef):
                tipos[o].update(t for t in esquema.objects(prop, RDFS.range) if isinstance(t, URIRef))
                chave = (str(s), identificador(prop), str(o))
                # Uma declaração explícita prevalece sobre a projeção inferida.
                arestas[chave] = arestas.get(chave, True) and (s, prop, o) not in dados
            elif prop == p and isinstance(o, Literal):
                if o.datatype not in (XSD.date, XSD.string, None):
                    raise ValueError(f"Datatype não suportado na projeção: {o.datatype}")
                atributos[s][identificador(p)].add((str(o), str(o.datatype or XSD.string)))
    nos = []
    for iri in sorted(individuos):
        classes = {identificador(c) for tipo in tipos[iri]
                   for c in esquema.transitive_objects(tipo, RDFS.subClassOf)
                   if str(c).startswith(O)}
        props = {"id": str(iri).removeprefix(E), "dataset": DATASET}
        datas = {}
        for prop, valores in sorted(atributos[iri].items()):
            valores = sorted(valores)
            if any(t == str(XSD.date) for _, t in valores):
                if len(valores) != 1:
                    raise ValueError(f"Data multivalorada não suportada: {iri} / {prop}")
                datas[prop] = valores[0][0]
            else:
                props[prop] = valores[0][0] if len(valores) == 1 else [v for v, _ in valores]
        nos.append({"iri": str(iri), "rotulos": sorted(classes), "propriedades": props, "datas": datas})
    relacoes = [{"origem": s, "tipo": p, "destino": o, "inferida": inferida}
                for (s, p, o), inferida in sorted(arestas.items())]
    return {"dataset": DATASET, "triplas_origem": len(dados), "nos": nos, "relacoes": relacoes}


def comandos(modelo):
    # Substitui apenas este conjunto de exemplos; as instruções são uma transação.
    yield "MATCH (n:ORIS {dataset: $dataset}) DETACH DELETE n", {"dataset": DATASET}
    for no in modelo["nos"]:
        rotulos = ":".join("`" + r + "`" for r in no["rotulos"])
        query = "MERGE (n:ORIS {iri: $iri}) SET n += $props"
        if rotulos:
            query += " SET n:" + rotulos
        params = {"iri": no["iri"], "props": no["propriedades"]}
        for i, (prop, valor) in enumerate(no["datas"].items()):
            query += f" SET n.`{prop}` = date($data{i})"
            params[f"data{i}"] = valor
        yield query, params
    for rel in modelo["relacoes"]:
        yield ("MATCH (a:ORIS {iri: $origem}), (b:ORIS {iri: $destino}) "
               f"MERGE (a)-[r:`{rel['tipo']}`]->(b) SET r.inferida = $inferida"), rel


def literal(valor):
    if isinstance(valor, dict):
        return "{" + ", ".join("`" + k + "`: " + literal(v) for k, v in valor.items()) + "}"
    return json.dumps(valor, ensure_ascii=False)


def exportar(modelo):
    (PASTA / "grafo.json").write_text(json.dumps(modelo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    linhas = ["// Gerado dos dez CSVs; substitui somente os nós ORIS do dataset oris-es-exemplos.",
              "CREATE CONSTRAINT oris_iri IF NOT EXISTS FOR (n:ORIS) REQUIRE n.iri IS UNIQUE;"]
    for query, params in comandos(modelo):
        linhas.append(re.sub(r"\$(\w+)", lambda m: literal(params[m[1]]), query) + ";")
    (PASTA / "importar.cypher").write_text("\n\n".join(linhas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    modelo = projetar(*carregar())
    exportar(modelo)
    print(f"{modelo['triplas_origem']} triplas: {len(modelo['nos'])} nós e {len(modelo['relacoes'])} relações.")
