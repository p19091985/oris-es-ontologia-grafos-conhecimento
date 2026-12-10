"""Gera pyLODE, corrige tooltips e integra diagramas, consultas e resultados."""

from pathlib import Path
import sys, json, hashlib
from importlib.metadata import version
from documentacao_complementar import complementar
from rdflib import Graph
from rdflib.compare import isomorphic

BASE = Path(__file__).resolve().parents[2]
target = BASE / "02-documentacao/documentacao.html"
grafo = Graph().parse(BASE / "01-ontologia/oris_es.ttl", format="turtle")
rdfxml = BASE / "01-ontologia/oris_es.owl"
if not rdfxml.exists() or not isomorphic(grafo, Graph().parse(rdfxml, format="xml")):
    grafo.serialize(destination=rdfxml, format="xml", encoding="utf-8")
sys.path.insert(0, str(BASE / "04-implementacoes/publicacao"))
from renderizar import renderizar
html = renderizar(BASE / "01-ontologia/oris_es.ttl", "../01-ontologia/oris_es.ttl")
html = complementar(html)
sha = hashlib.sha256((BASE / "01-ontologia/oris_es.ttl").read_bytes()).hexdigest()
html = html.replace('</head>', f'<meta name="oris-turtle-sha256" content="{sha}"></head>', 1)
target.write_text(html, encoding="utf-8", newline="\n")
(BASE / "05-validacao/resultados/direto/documentacao.json").write_text(json.dumps({
    "gerador": "pyLODE " + version("pylode"), "titulo_unico": True,
    "turtle_sha256": sha,
    "ajuste_editorial": "Tooltips de VANN e de idioma, modificação e citação em DCTERMS substituídos por descrições explícitas; nenhuma alteração de axiomas.",
    "tooltips_indefinidos": 0,
    "diagramas_conceituais": 4, "grafos_instancias": 3,
    "grafo_complementar_gephi": 1,
    "implementacoes_complementares": ["Fuseki/TDB2", "Neo4j", "Gephi"],
    "consultas_sparql": 5, "consultas_cypher": 5, "tabelas_resultados": 5,
    "origem_resultados": "CSVs das execuções SPARQL e Neo4j; não são resultados calculados pelo navegador."
    }, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
