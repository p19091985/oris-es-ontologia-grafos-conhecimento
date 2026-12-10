"""Confere as respostas, os limites temporais e a conformidade SHACL."""
import argparse
import json
from rdflib import Graph, Literal, RDF, RDFS, XSD, URIRef
from pyshacl import validate
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "04-implementacoes/prototipo"))
from avaliar import E, O, avaliar, carregar, consulta, linhas, pasta_resultados


def verificar_regressoes(graph, results, perfil):
    checks = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append({"verificacao": name, "resultado": "passou"})

    expected = {1: 2, 2: 7, 3: 1, 4: 1, 5: 3}
    for n, total in expected.items():
        check(f"CQ{n:02} quantidade de linhas", len(results[f"CQ{n:02}"]) == total)

    def rows(n, p, s):
        return linhas(consulta(graph, n, p, s))

    a = rows(1, "ana", "saida-ana")
    check(
        "29/02 incluído e aniversário 28/02 excluído",
        len(a) == 1 and a[0]["disponibilizacao"] == str(E["disp-ana"]),
    )
    a = rows(1, "ana", "saida-ana-2")
    check(
        "Segunda saída selecionada explicitamente",
        len(a) == 1 and a[0]["disponibilizacao"] == str(E["disp-ana-2"]),
    )
    a = rows(2, "ana", "saida-ana")
    check(
        "Fase concluída preserva início e conclusão",
        {r["marco"] for r in a} == {"inicio", "conclusao"},
    )
    check(
        "Informal e modalidade desconhecida não entram em CQ03",
        not rows(3, "bruno", "saida-bruno") and not rows(3, "carla", "saida-carla"),
    )
    check(
        "CQ04 exclui inserção no mesmo dia da conclusão",
        not rows(4, "bruno", "saida-bruno"),
    )
    check(
        "CQ04 retorna sequência posterior de Ana",
        results["CQ04"][0]["insercao"] == str(E["trab-ana"]),
    )
    a = rows(5, "ana", "saida-ana")
    check(
        "Profissional que ingressou depois do primeiro ano excluído",
        {r["profissional"] for r in a} == {str(E["psicologa"]), str(E["dentista"])},
    )
    a = rows(5, "ana", "saida-ana-2")
    check(
        "Período aberto e segunda saída",
        len(a) == 1 and a[0]["profissional"] == str(E["advogado"]),
    )
    try:
        consulta(graph, 1, "ana", "saida-bruno")
    except ValueError:
        check("Saída de outra pessoa rejeitada", True)
    else:
        check("Saída de outra pessoa rejeitada", False)
    ontology, data, shapes = carregar(perfil)
    # A conclusão efetiva especializa a conclusão do processo no modelo.
    # A mesma informação pode estar declarada apenas na propriedade específica.
    dados_especificos = Graph() + data
    participacao, evento = E["part-ana"], E["part-ana-fim"]
    generica = O["ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao"]
    especifica = O["ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao"]
    assert (participacao, generica, evento) in data and (participacao, especifica, evento) in data
    dados_especificos.remove((participacao, generica, evento))
    conforme, _, _ = validate(
        dados_especificos, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", advanced=True
    )
    check("SHACL aceita a conclusão de Ana apenas pela subpropriedade", conforme)
    grafo_especifico = ontology + dados_especificos
    for numero in (2, 4):
        obtidas = linhas(consulta(grafo_especifico, numero, "ana", "saida-ana"))
        check(
            f"CQ{numero:02} preserva as respostas de Ana com a conclusão apenas pela subpropriedade",
            obtidas == rows(numero, "ana", "saida-ana"),
        )

    variante = Graph() + data
    variante.remove((E["disp-ana"], RDF.type, O.DisponibilizacaoServico))
    variante.remove((E["trab-ana"], RDF.type, O.InsercaoLaboralFormal))
    conforme, _, _ = validate(variante, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", advanced=True)
    check("Tipos inferíveis pelos domínios preservam a conformidade SHACL", conforme)
    for numero in (1, 4):
        check(f"CQ{numero:02} reconhece o tipo implícito",
              linhas(consulta(ontology + variante, numero)) == results[f"CQ{numero:02}"])
    especializacao = Graph() + graph
    especializacao.remove((E["trab-ana"], RDF.type, O.InsercaoLaboralFormal))
    especializacao.add((E["tipo-formal"], RDFS.subClassOf, O.InsercaoLaboralFormal))
    especializacao.add((E["trab-ana"], RDF.type, E["tipo-formal"]))
    check("CQ03 reconhece uma subclasse formal", linhas(consulta(especializacao, 3)) == results["CQ03"])
    incoerente = Graph() + data
    # Trocar o profissional da atuação deixa a relação material antiga sem testemunha.
    incoerente.set((E["atuacao-dentista"], O["AtuacaoProfissional.envolveProfissional"], E["psicologa"]))
    conforme, relatorio, _ = validate(incoerente, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", advanced=True)
    check("SHACL exige atuação correspondente a contaCom",
          not conforme and any("declarado em contaCom" in str(msg)
                               for msg in relatorio.objects(None, URIRef("http://www.w3.org/ns/shacl#resultMessage"))))
    mutations = [
        (
            "Conclusão anterior ao início",
            E["part-ana-fim"],
            O["EventoParticipacaoCapacitacao.ocorreuEm"],
            Literal("2024-03-01", datatype=XSD.date),
        ),
        (
            "Atuação anterior ao acompanhamento",
            E["atuacao-psicologa"],
            O["AtuacaoProfissional.dataInicio"],
            Literal("2024-01-01", datatype=XSD.date),
        ),
        (
            "Vínculo termina antes da atuação",
            E["vinc-psicologa"],
            O["VinculoProfissional.dataFim"],
            Literal("2024-07-01", datatype=XSD.date),
        ),
        (
            "Fim anterior ao início",
            E["disp-ana"],
            O["DisponibilizacaoServico.dataFim"],
            Literal("2024-01-01", datatype=XSD.date),
        ),
        ("Modalidades disjuntas", E["trab-ana"], RDF.type, O.InsercaoLaboralInformal),
        ("Duas fases simultâneas", E["part-ana"], RDF.type, O.ParticipacaoSuspensa),
    ]
    for name, s, p, o in mutations:
        invalid = Graph() + data
        if p == RDF.type:
            invalid.add((s, p, o))
        else:
            invalid.set((s, p, o))
        valid, _, _ = validate(
            invalid,
            shacl_graph=shapes,
            ont_graph=ontology,
            inference="rdfs",
            advanced=True,
        )
        check("SHACL rejeita " + name, not valid)
    (pasta_resultados(perfil) / "verificacoes.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(checks)} verificações passaram. CQ01-CQ05 e SHACL executados.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pessoa")
    parser.add_argument("--saida")
    parser.add_argument("--perfil", choices=("direto", "gufo"), default="direto")
    args = parser.parse_args()
    graph, results = avaliar(args.perfil)
    verificar_regressoes(graph, results, args.perfil)
    if args.pessoa or args.saida:
        for n in range(1, 6):
            print(
                f"CQ{n:02}",
                json.dumps(
                    linhas(consulta(graph, n, args.pessoa, args.saida)),
                    ensure_ascii=False,
                ),
            )
