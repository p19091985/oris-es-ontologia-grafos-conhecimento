"""Valida instâncias e executa CQ01-CQ05 com resultados verificáveis."""

from pathlib import Path
import csv, json, re
from rdflib import Graph, Namespace, Literal, RDF, XSD, OWL, URIRef
from colecao import texto_consulta
from rdflib.compare import isomorphic

BASE = Path(__file__).resolve().parents[2]
O = Namespace("https://w3id.org/oris-es#")
E = Namespace("https://example.org/oris-es/dados/")


def pasta_ontologia(perfil):
    if perfil == "gufo":
        return BASE / "01-ontologia/gufo"
    if perfil == "direto":
        return BASE / "01-ontologia"
    raise ValueError(f"Perfil desconhecido: {perfil}")


def pasta_resultados(perfil):
    return BASE / "05-validacao/resultados" / perfil


def carregar(perfil="direto"):
    ontology = Graph().parse(pasta_ontologia(perfil) / "oris_es.ttl")
    data = Graph().parse(BASE / "04-implementacoes/exemplos/exemplos.ttl")
    shapes = Graph().parse(pasta_ontologia(perfil) / "restricoes.ttl")
    return ontology, data, shapes


def consulta(graph, number, pessoa=None, saida=None):
    query = texto_consulta(number)
    if (pessoa is None) != (saida is None):
        raise ValueError("Informe pessoa e saída juntas.")
    if pessoa is not None:
        # IDs locais simples impedem injeção na construção do bloco VALUES.
        if not all(re.fullmatch(r"[A-Za-z0-9_-]+", s) for s in [pessoa, saida]):
            raise ValueError("Identificador inválido.")
        if (E[pessoa], O["Pessoa.saiuEm"], E[saida]) not in graph:
            raise ValueError("A saída informada não pertence à pessoa.")
        query = re.sub(
            r"# INICIO_PARAMETROS.*?# FIM_PARAMETROS",
            f"VALUES (?pessoa ?saida) {{ ({E[pessoa].n3()} {E[saida].n3()}) }}",
            query,
            flags=re.S,
        )
    return graph.query(query)


def linhas(result):
    return [
        {str(v): str(row[v]) for v in result.vars if row[v] is not None}
        for row in result
    ]


def avaliar(perfil="direto"):
    from pyshacl import validate

    ontology, data, shapes = carregar(perfil)
    conforms, report, text = validate(
        data, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", advanced=True
    )
    output = pasta_resultados(perfil)
    output.mkdir(parents=True, exist_ok=True)
    (output / "validacao-shacl.txt").write_text(text, encoding="utf-8")
    if not conforms:
        raise AssertionError(text)
    graph = ontology + data
    demonstration = Graph() + data
    iri = URIRef("https://example.org/oris-es/demonstracao")
    demonstration.add((iri, RDF.type, OWL.Ontology))
    demonstration.add((iri, OWL.imports, URIRef("https://w3id.org/oris-es")))
    arquivo = pasta_ontologia(perfil) / "demonstracao.owl"
    if not isomorphic(demonstration, Graph().parse(arquivo, format="xml")):
        raise AssertionError(f"A demonstração do perfil {perfil} diverge das instâncias.")
    results = {}
    for number in range(1, 6):
        result = consulta(graph, number)
        rows = linhas(result)
        results[f"CQ{number:02}"] = rows
        with (output / f"CQ{number:02}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[str(v) for v in result.vars])
            writer.writeheader()
            writer.writerows(rows)
    (output / "consultas.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return graph, results
