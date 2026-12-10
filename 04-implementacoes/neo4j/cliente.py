"""Cliente HTTP da instalação Neo4j 5.26, sem bibliotecas adicionais."""

import json
import os
import re
import urllib.request
from pathlib import Path

PASTA = Path(__file__).resolve().parent
URL = os.environ.get("ORIS_NEO4J_URL", "http://127.0.0.1:17474")


def executar(comandos, url=URL):
    body = {"statements": [{"statement": q, "parameters": params} for q, params in comandos]}
    req = urllib.request.Request(url + "/db/neo4j/tx/commit",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as resposta:
        resultado = json.load(resposta)
    if resultado.get("errors"):
        raise RuntimeError(json.dumps(resultado["errors"], ensure_ascii=False))
    return [{"colunas": item["columns"], "linhas": [r["row"] for r in item["data"]]}
            for item in resultado["results"]]


def consultar(query, url=URL):
    return executar([(query, {})], url)[0]


def consultas():
    partes = re.split(r"^// (CQ0[1-5])$", (PASTA / "consultas.cypher").read_text(encoding="utf-8"), flags=re.M)
    if partes[1::2] != [f"CQ{n:02}" for n in range(1, 6)]:
        raise ValueError("A coleção Cypher deve conter CQ01 a CQ05 em ordem.")
    return {k: v.strip().removesuffix(";") for k, v in zip(partes[1::2], partes[2::2])}


def importar(modelo, url=URL):
    from modelo import comandos
    consultar("CREATE CONSTRAINT oris_iri IF NOT EXISTS FOR (n:ORIS) REQUIRE n.iri IS UNIQUE", url)
    executar(list(comandos(modelo)), url)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("acao", choices=("importar", "CQ01", "CQ02", "CQ03", "CQ04", "CQ05"))
    args = parser.parse_args()
    if args.acao == "importar":
        from modelo import carregar, projetar, exportar
        modelo = projetar(*carregar())
        exportar(modelo)
        importar(modelo)
        print(f"Importados {len(modelo['nos'])} nós e {len(modelo['relacoes'])} relações.")
    else:
        print(json.dumps(consultar(consultas()[args.acao]), ensure_ascii=False, indent=2))
