"""Resolve owl:imports pelo catálogo local, sem acesso à rede."""

from pathlib import Path
import json
import xml.etree.ElementTree as ET
from rdflib import Graph, OWL, RDF, BNode

from avaliar import BASE, pasta_ontologia, pasta_resultados


def carregar_fechamento(perfil="direto"):
    folder = pasta_ontologia(perfil)
    entries = ET.parse(folder / "catalog-v001.xml").getroot()
    catalog = {e.attrib["name"]: folder / e.attrib["uri"] for e in entries}
    result, visited, resolved = Graph(), set(), []

    def visit(path):
        path = path.resolve()
        if path in visited:
            return
        visited.add(path)
        current = Graph().parse(path, format="xml" if path.suffix == ".owl" else "turtle")
        for triple in current:
            result.add(triple)
        for imported in current.objects(None, OWL.imports):
            if str(imported) not in catalog:
                raise ValueError(f"Importação não mapeada no catálogo local: {imported}")
            target = catalog[str(imported)]
            resolved.append({"iri": str(imported), "arquivo": target.relative_to(BASE).as_posix()})
            visit(target)

    visit(folder / "demonstracao.owl")
    if not resolved:
        raise AssertionError("A demonstração deve importar a ontologia pelo catálogo.")
    orphan = [str(s) for s in result.subjects(OWL.inverseOf, None)
              if isinstance(s, BNode) and not any(result.triples((None, None, s)))]
    if orphan:
        raise AssertionError(f"Expressões inversas sem referência: {orphan}")
    evidence = {"resolucao_offline": True, "importacoes": resolved,
                "triplas_fechamento": len(result), "inversas_orfas": len(orphan)}
    (pasta_resultados(perfil) / "importacoes.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(f"Catálogo exercitado offline: {len(carregar_fechamento())} triplas no fechamento.")
