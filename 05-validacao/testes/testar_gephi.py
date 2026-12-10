"""Valida importação real, persistência e exportação Gephi contra a fonte CSV/RDF."""
from pathlib import Path
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[2]
PASTA = BASE / "04-implementacoes/gephi"
RESULTADOS = BASE / "05-validacao/resultados/gephi"
sys.path.insert(0, str(PASTA))
from exportar import modelo, atributos, id_aresta, gerar
from toolkit import executar, executavel_java, VERSAO, SHA256, URL
sys.path.insert(0, str(BASE/'04-implementacoes/publicacao'))
from normalizar_metadados import normalizador_para


def verificar_snapshot(arquivo, m):
    s = json.loads(arquivo.read_text(encoding="utf-8"))
    assert s["dirigido"] and s["multigrafo"]
    nos = {n["id"]: n for n in s["nos"]}
    arestas = {e["id"]: e for e in s["arestas"]}
    assert len(nos) == len(s["nos"]) == len(m["nos"]) == 40
    assert len(arestas) == len(s["arestas"]) == len(m["relacoes"]) == 68
    entradas = Counter(e["destino"] for e in m["relacoes"])
    saidas = Counter(e["origem"] for e in m["relacoes"])
    for no in m["nos"]:
        n = nos[no["iri"]]
        assert n["label"] == no["propriedades"]["id"]
        for k, v in atributos(no).items():
            assert n["atributos"][k] == v, (no["iri"], k)
        for k in ["x", "y", "tamanho"]:
            assert math.isfinite(n[k])
        assert n["atributos"]["grau_entrada"] == entradas[no["iri"]]
        assert n["atributos"]["grau_saida"] == saidas[no["iri"]]
    for rel in m["relacoes"]:
        e = arestas[id_aresta(rel)]
        assert e["origem"] == rel["origem"] and e["destino"] == rel["destino"]
        assert e["dirigida"] and e["kind"] == rel["tipo"]
        assert e["atributos"]["propriedade"] == rel["tipo"]
        assert e["atributos"]["iri_propriedade"] == "https://w3id.org/oris-es#" + rel["tipo"]
        assert e["atributos"]["inferida"] == rel["inferida"]
    return s


def main():
    m = modelo()  # Valida os CSVs por SHACL e refaz a projeção.
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    testes = []
    with tempfile.TemporaryDirectory(prefix="oris-gephi-teste-") as temp:
        tmp = Path(temp)
        gerar(tmp / "entrada.gexf")
        limpar = normalizador_para('entrada.gexf')
        assert limpar((tmp / "entrada.gexf").read_bytes()) == limpar((PASTA / "oris-es.gexf").read_bytes())
        testes.append("GEXF entregue corresponde à projeção atual dos dez CSVs validados por SHACL")
        executar("gerar", tmp / "entrada.gexf", tmp / "artefatos", tmp / "evidencias")
        verificar_snapshot(tmp / "evidencias/importacao.json", m)
        testes.append("Importação real pelo Toolkit preserva todos os nós, arestas, atributos e graus")
        for nome in ["oris-es.gephi", "oris-es-layout.gexf"]:
            for origem, rotulo in [(PASTA, "entregue"), (tmp / "artefatos", "regenerado")]:
                alvo = tmp / (nome + rotulo + ".json")
                executar("inspecionar", origem / nome, alvo)
                verificar_snapshot(alvo, m)
                testes.append(f"Reabertura em processo Java separado: {nome} {rotulo}")
                if rotulo == "entregue":
                    (RESULTADOS / ("reabertura-projeto.json" if nome.endswith(".gephi") else "reimportacao-gexf.json")).write_bytes(alvo.read_bytes())
        original = verificar_snapshot(RESULTADOS / "importacao.json", m)
        reaberto = json.loads((RESULTADOS / "reabertura-projeto.json").read_text(encoding="utf-8"))
        for chave in ["nos", "arestas"]:
            assert sorted(original[chave], key=lambda x:x["id"]) == sorted(reaberto[chave], key=lambda x:x["id"])
        testes.append("Projeto entregue preserva atributos, cores, posições e tamanhos após reabertura")
        svg = ET.parse(PASTA / "oris-es.svg")
        textos = ["".join(t.itertext()).strip() for t in svg.iter() if t.tag.endswith("}text")]
        assert set(n["propriedades"]["id"] for n in m["nos"]) <= set(textos)
        testes.append("SVG exportado pelo Gephi contém rótulos dos 40 indivíduos")
        estat = json.loads((tmp / "evidencias/estatisticas.json").read_text(encoding="utf-8"))
        assert estat["componentes_fracamente_conexos"] == 1 and estat["tamanhos_componentes"] == [40]
        testes.append("Estatística Gephi: um componente fracamente conexo com 40 nós")
    arquivos = [PASTA / n for n in ["exportar.py", "toolkit.py", "OrisGephi.java", "oris-es.gexf", "oris-es-layout.gexf", "oris-es.gephi", "oris-es.svg"]]
    arquivos += sorted((BASE / "04-implementacoes/exemplos/csv").glob("*.csv"))
    arquivos += [BASE / "01-ontologia/oris_es.ttl", BASE / "04-implementacoes/neo4j/modelo.py"]
    agora = datetime.now().astimezone()
    java = executavel_java()
    resultado = {"data": agora.date().isoformat(), "instante_execucao": agora.isoformat(),
        "gephi_toolkit": VERSAO, "url_toolkit": URL, "sha256_toolkit": SHA256,
        "java": subprocess.run([java, "-version"], capture_output=True, text=True, check=True).stderr.splitlines()[0],
        "nos": 40, "arestas": 68, "triplas_origem": m["triplas_origem"], "quantidade_testes": len(testes),
        "testes_aprovados": testes, "gui": "Não automatizada; importação, layout, exportação e reabertura executados pelo Toolkit oficial.",
        "limites": "Grafo estático; datas ISO são atributos textuais. Não executa SPARQL, Cypher, raciocínio OWL ou validação SHACL dentro do Gephi.",
        "sha256_arquivos": {p.relative_to(BASE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in arquivos}}
    (RESULTADOS / "verificacoes.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Gephi: {len(testes)} verificações aprovadas; 40 nós, 68 arestas.")


if __name__ == "__main__":
    main()
