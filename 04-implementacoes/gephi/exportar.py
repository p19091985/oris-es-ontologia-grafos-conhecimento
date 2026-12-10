"""Exporta a mesma projeção CSV/RDF do Neo4j para um multigrafo GEXF dirigido."""

from pathlib import Path
import hashlib
import importlib.util
import json
import math
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[2]
PASTA = Path(__file__).resolve().parent
NS = "http://gexf.net/1.3"
VIZ = "http://gexf.net/1.3/viz"
ET.register_namespace("", NS)
ET.register_namespace("viz", VIZ)
CORES = {"Pessoas": (25, 106, 173), "Organizações": (117, 72, 158),
         "Ofertas": (36, 137, 115), "Eventos": (200, 119, 26),
         "Vínculos e participações": (184, 63, 86)}


def modelo():
    spec = importlib.util.spec_from_file_location("oris_projecao", BASE / "04-implementacoes/neo4j/modelo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.projetar(*mod.carregar())


def grupo(no):
    tipos = set(no["rotulos"])
    if "Pessoa" in tipos:
        return "Pessoas"
    if "Organizacao" in tipos:
        return "Organizações"
    if tipos & {"Capacitacao", "ProgramaServico"}:
        return "Ofertas"
    if tipos & {"EventoParticipacaoCapacitacao", "SaidaSistemaPrisional"}:
        return "Eventos"
    return "Vínculos e participações"


def atributos(no):
    # Datas ficam como texto ISO; o grafo é estático e não avalia janelas temporais.
    valores = {"iri": no["iri"], "classes": json.dumps(no["rotulos"], ensure_ascii=False),
               "grupo_visual": grupo(no), **no["propriedades"], **no["datas"]}
    # 'id' é coluna reservada no Gephi; o identificador completo fica no ID do nó.
    valores["id_local"] = valores.pop("id")
    return {k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else str(v)
            for k, v in valores.items()}


def id_aresta(rel):
    texto = json.dumps([rel["origem"], rel["tipo"], rel["destino"]], ensure_ascii=False)
    return "e-" + hashlib.sha256(texto.encode()).hexdigest()[:24]


def gerar(destino=PASTA / "oris-es.gexf"):
    m = modelo()
    raiz = ET.Element(f"{{{NS}}}gexf", version="1.3")
    meta = ET.SubElement(raiz, "meta")
    ET.SubElement(meta, "creator").text = "ORIS-ES · exportar.py"
    ET.SubElement(meta, "description").text = "Exemplos fictícios; projeção RDFS selecionada, compartilhada com o Neo4j."
    grafo = ET.SubElement(raiz, "graph", defaultedgetype="directed", mode="static")
    colunas = sorted({k for n in m["nos"] for k in atributos(n)})
    for classe, nomes in [("node", colunas), ("edge", ["propriedade", "iri_propriedade", "inferida"])]:
        attrs = ET.SubElement(grafo, "attributes", {"class": classe, "mode": "static"})
        for nome in nomes:
            ET.SubElement(attrs, "attribute", id=nome, title=nome, type="boolean" if nome == "inferida" else "string")
    nodes = ET.SubElement(grafo, "nodes")
    for i, no in enumerate(m["nos"]):
        node = ET.SubElement(nodes, "node", id=no["iri"], label=no["propriedades"]["id"])
        attrs = ET.SubElement(node, "attvalues")
        for k, v in sorted(atributos(no).items()):
            ET.SubElement(attrs, "attvalue", {"for": k, "value": v})
        r, g, b = CORES[grupo(no)]
        ET.SubElement(node, f"{{{VIZ}}}color", r=str(r), g=str(g), b=str(b))
        ET.SubElement(node, f"{{{VIZ}}}size", value="9")
        angulo = 2 * math.pi * i / len(m["nos"])
        ET.SubElement(node, f"{{{VIZ}}}position", x=f"{500*math.cos(angulo):.4f}", y=f"{500*math.sin(angulo):.4f}", z="0")
    edges = ET.SubElement(grafo, "edges")
    for rel in m["relacoes"]:
        # 'kind' distingue propriedades paralelas entre os mesmos indivíduos.
        edge = ET.SubElement(edges, "edge", id=id_aresta(rel), source=rel["origem"], target=rel["destino"],
                             kind=rel["tipo"], label=rel["tipo"], weight="1.0")
        attrs = ET.SubElement(edge, "attvalues")
        for k, v in {"propriedade": rel["tipo"], "iri_propriedade": "https://w3id.org/oris-es#" + rel["tipo"],
                     "inferida": str(rel["inferida"]).lower()}.items():
            ET.SubElement(attrs, "attvalue", {"for": k, "value": v})
    ET.indent(raiz)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(ET.tostring(raiz, encoding="utf-8", xml_declaration=True))
    return m


if __name__ == "__main__":
    m = gerar()
    print(f"GEXF: {len(m['nos'])} nós, {len(m['relacoes'])} arestas dirigidas.")
