"""Compara as respostas do Fuseki com as respostas locais verificadas."""

import json, argparse, urllib.request, urllib.parse
from avaliar import BASE, avaliar, texto_consulta


def verificar(endpoint):
    _, expected = avaliar()
    actual = {}
    for n in range(1, 6):
        name = f"CQ{n:02}"
        query = texto_consulta(n)
        request = urllib.request.Request(
            endpoint + "/query",
            data=urllib.parse.urlencode({"query": query}).encode(),
            headers={"Accept": "application/sparql-results+json"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        actual[name] = [
            {k: v["value"] for k, v in row.items()}
            for row in result["results"]["bindings"]
        ]
        canonical = lambda rows: sorted(json.dumps(r, sort_keys=True) for r in rows)
        if canonical(actual[name]) != canonical(expected[name]):
            raise AssertionError(name + " divergiu entre Fuseki e RDFLib")
    (BASE / "05-validacao/resultados/fuseki/fuseki-consultas.json").write_text(
        json.dumps(actual, ensure_ascii=False, indent=2), encoding="utf-8")
    print("As cinco consultas do Fuseki coincidem com os resultados locais.")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://localhost:3340/oris")
    args = parser.parse_args()
    verificar(args.endpoint)
