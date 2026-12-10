"""Compara Cypher e SPARQL em Neo4j real, isolado e removido após os testes."""

from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import csv
import hashlib
import json
import sys
import uuid
from rdflib import Graph, Namespace, RDF, RDFS
from rdflib.compare import isomorphic

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "04-implementacoes/neo4j"))
sys.path.insert(0, str(BASE / "04-implementacoes/prototipo"))
from modelo import carregar, projetar, exportar
from cliente import consultar, consultas, importar
from servidor import criar, reiniciar, docker, examinar, IMAGEM
from colecao import texto_consulta

E = Namespace("https://example.org/oris-es/dados/")
O = Namespace("https://w3id.org/oris-es#")


def padronizar(colunas, linhas):
    return sorted([["" if v is None else str(v) for v in linha] for linha in linhas])


def snapshot(url):
    nos = consultar("MATCH (n:ORIS) RETURN n.iri AS iri, labels(n) AS rotulos, properties(n) AS props ORDER BY iri", url)
    for row in nos["linhas"]:
        row[1].sort()
    rel = consultar("MATCH (a:ORIS)-[r]->(b:ORIS) RETURN a.iri, type(r), b.iri, r.inferida ORDER BY a.iri, type(r), b.iri", url)
    return {"nos": nos["linhas"], "relacoes": rel["linhas"]}


def main():
    checks = []
    def check(nome, condicao):
        if not condicao:
            raise AssertionError(nome)
        checks.append({"verificacao": nome, "resultado": "passou"})

    dados, ontologia = carregar()
    check("Dez CSVs geram o mesmo RDF do exemplo", isomorphic(dados, Graph().parse(BASE / "04-implementacoes/exemplos/exemplos.ttl")))
    modelo = projetar(dados, ontologia)
    exportar(modelo)
    nome = "oris-es-neo4j-teste-" + uuid.uuid4().hex[:10]
    saida = BASE / "05-validacao/resultados/neo4j"
    saida.mkdir(parents=True, exist_ok=True)
    try:
        url = criar(nome, temporario=True)
        versao = consultar("CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition", url)
        importar(modelo, url)
        resultados = {}
        for cq, query in consultas().items():
            real = consultar(query, url)
            with (BASE / f"05-validacao/resultados/direto/{cq}.csv").open(encoding="utf-8", newline="") as f:
                esperado = list(csv.reader(f))
            check(cq + " coincide em colunas e valores com o CSV SPARQL",
                  real["colunas"] == esperado[0] and padronizar(real["colunas"], real["linhas"]) == sorted(esperado[1:]))
            with (saida / f"{cq}.csv").open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f); writer.writerow(real["colunas"]); writer.writerows(real["linhas"])
            resultados[cq] = real
        (saida / "consultas.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        antes = snapshot(url)
        check("Importação contém 40 indivíduos e 68 relações", len(antes["nos"]) == 40 and len(antes["relacoes"]) == 68)
        importar(modelo, url)
        check("Repetição da importação preserva todo o grafo sem duplicar", snapshot(url) == antes)
        url = reiniciar(nome)
        check("Reinício real preserva nós, rótulos, propriedades e relações", snapshot(url) == antes)
        for cq, query in consultas().items():
            check(cq + " preservada após reinício", consultar(query, url) == resultados[cq])
        check("Aniversário de 29/02/2024 é 28/02/2025",
              consultar("RETURN toString(date('2024-02-29') + duration('P1Y'))", url)["linhas"] == [["2025-02-28"]])
        # Variantes controladas avaliam a tradução das consultas; não são dados de entrega.
        variantes = []
        especifica = Graph() + dados
        especifica.remove((E['part-ana'], O['ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao'], E['part-ana-fim']))
        variantes.append(("Conclusão apenas na subpropriedade específica", especifica))
        subclasse = Graph() + dados
        subclasse.remove((E['trab-ana'], RDF.type, O.InsercaoLaboralFormal))
        subclasse.add((E['tipo-formal'], RDFS.subClassOf, O.InsercaoLaboralFormal))
        subclasse.add((E['trab-ana'], RDF.type, E['tipo-formal']))
        variantes.append(("Emprego formal por subclasse", subclasse))
        sem_atuacao = Graph() + dados
        for atuacao in list(sem_atuacao.subjects(RDF.type, O.AtuacaoProfissional)):
            sem_atuacao.remove((atuacao, None, None))
        variantes.append(("Acompanhamento sem atuação mantém OPTIONAL de CQ05", sem_atuacao))
        for descricao, variante in variantes:
            importar(projetar(variante, ontologia), url)
            for numero, (cq, query) in enumerate(consultas().items(), 1):
                real = consultar(query, url)
                rdf = (ontologia + variante).query(texto_consulta(numero))
                cols = [str(v) for v in rdf.vars]
                check(descricao + " / " + cq,
                      real["colunas"] == cols and padronizar(cols, real["linhas"]) == padronizar(cols, list(rdf)))
        origem = sorted((BASE / "04-implementacoes/exemplos/csv").glob("*.csv"))
        entradas = origem + [BASE / "01-ontologia/oris_es.ttl",
            BASE / "04-implementacoes/neo4j/modelo.py", BASE / "04-implementacoes/neo4j/cliente.py",
            BASE / "04-implementacoes/neo4j/servidor.py", BASE / "04-implementacoes/neo4j/consultas.cypher",
            Path(__file__)]
        evidencia = {"data": datetime.now(ZoneInfo("America/Sao_Paulo")).isoformat(),
            "imagem": IMAGEM, "componentes": versao, "triplas_rdf": len(dados),
            "nos": len(antes['nos']), "relacoes": len(antes['relacoes']),
            "testes": checks, "quantidade_testes": len(checks),
            "resultados_cq": {k: len(v['linhas']) for k, v in resultados.items()},
            "reinicio_real": True, "reimportacao_idempotente": True,
            "isolamento": "Contêiner de teste exclusivo, porta HTTP aleatória em loopback; removido ao terminar.",
            "limite": "Projeção de instâncias e fechamento RDFS selecionado. Não implementa o raciocínio OWL nem as restrições SHACL dentro do Neo4j. Os CSVs são validados em SHACL antes da carga regular.",
            "sha256_entradas": {p.relative_to(BASE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in entradas}}
        (saida / "verificacoes.json").write_text(json.dumps(evidencia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(checks)} verificações Neo4j passaram; respostas 2, 7, 1, 1 e 3.")
    finally:
        if examinar(nome):
            docker("rm", "--force", "--volumes", nome)


if __name__ == "__main__":
    main()
