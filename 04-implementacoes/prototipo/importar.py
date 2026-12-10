"""Importa tabelas CSV de domínio para o dataset dedicado ORIS-ES."""

from pathlib import Path
import argparse, json, urllib.request
from rdflib import Graph
from pyshacl import validate
from avaliar import BASE
import sys
sys.path.insert(0, str(BASE / "04-implementacoes/mapeamentos"))
from csv_dominio import converter


def importar(endpoint):
    data = converter()
    ontology = Graph().parse(BASE / "01-ontologia/oris_es.ttl")
    conforms, _, report = validate(
        data,
        shacl_graph=Graph().parse(BASE / "01-ontologia/restricoes.ttl"),
        ont_graph=ontology,
        inference="rdfs",
        advanced=True,
    )
    if not conforms:
        raise ValueError(report)
    combined = ontology + data
    payload = combined.serialize(format="turtle").encode()
    # PUT substitui o grafo padrão do dataset dedicado em uma única operação.
    request = urllib.request.Request(
        endpoint + "/data?default",
        data=payload,
        method="PUT",
        headers={"Content-Type": "text/turtle"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        status = response.status
    output = BASE / "05-validacao/resultados/fuseki"
    output.mkdir(exist_ok=True)
    data.serialize(output / "importado.ttl", format="turtle")
    result = {
        "endpoint": endpoint,
        "status_http": status,
        "triplas_instancias": len(data),
        "triplas_total": len(combined),
        "shacl": True,
    }
    (output / "importacao.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://localhost:3340/oris")
    args = parser.parse_args()
    importar(args.endpoint)
