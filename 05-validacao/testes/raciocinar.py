"""Verifica a estrutura OWL com HermiT. SHACL verifica os valores de data."""

from pathlib import Path
import json, tempfile, subprocess
from rdflib import Graph, OWL
import owlready2

import sys
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "04-implementacoes/prototipo"))
from avaliar import pasta_resultados
from ambiente import executavel_java
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--perfil", choices=("direto", "gufo"), default="direto")
perfil = parser.parse_args().perfil
from importacoes import carregar_fechamento
graph = carregar_fechamento(perfil)
# As importações são incorporadas antes da execução offline.
for triple in list(graph.triples((None, OWL.imports, None))):
    graph.remove(triple)
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "modelo.owl"
    graph.serialize(path, format="xml")
    jar = Path(owlready2.__file__).parent / "hermit/HermiT.jar"
    result_process = subprocess.run(
        [
            executavel_java(),
            "-cp",
            str(jar),
            "org.semanticweb.HermiT.cli.CommandLine",
            "-k",
            "-U",
            "--ignoreUnsupportedDatatypes",
            path.as_uri(),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    output = result_process.stdout + result_process.stderr
    (pasta_resultados(perfil) / "hermit.txt").write_text(output, encoding="utf-8")
    print(output)
    if "http://www.w3.org/2002/07/owl#Thing is satisfiable." not in output:
        raise AssertionError(output)
    impossible = [
        line.strip()
        for line in output.split("Classes equivalent to 'owl:Nothing':", 1)[
            1
        ].splitlines()
        if line.strip() and line.strip() != "owl:Nothing"
    ]
    if impossible:
        raise AssertionError(impossible)
result = {
    "consistencia_estrutural": True,
    "classes_insatisfativeis": impossible,
    "motor": "HermiT, distribuição incluída no Owlready2",
    "limite": "Datatypes não suportados, incluindo xsd:date, abstraídos pelo HermiT. Valores e ordem das datas são verificados por SHACL e pelas consultas.",
}
(pasta_resultados(perfil) / "raciocinio-owl.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
