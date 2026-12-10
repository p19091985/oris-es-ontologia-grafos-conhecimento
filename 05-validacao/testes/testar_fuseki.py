"""Testa duas cargas e reinício real de um Fuseki/TDB2 isolado."""
from pathlib import Path
import json, socket, tempfile, urllib.request
from rdflib import Graph
from rdflib.compare import isomorphic
import sys
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "04-implementacoes/prototipo"))
from avaliar import E, O
from fuseki import iniciar_e_aguardar, parar
from importar import importar
from verificar_servidor import verificar
from importar import converter


def ler_grafo(endpoint):
    pedido = urllib.request.Request(endpoint + "/data?default", headers={"Accept": "text/turtle"})
    with urllib.request.urlopen(pedido, timeout=30) as retorno:
        return Graph().parse(data=retorno.read(), format="turtle")


def verificar_subpropriedade(endpoint, grafo, respostas):
    participacao, evento = E["part-ana"], E["part-ana-fim"]
    generica = (participacao, O["ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao"], evento)
    especifica = (participacao, O["ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao"], evento)
    if generica not in grafo or especifica not in grafo:
        raise AssertionError("O exemplo de Ana deve declarar as duas relações antes do teste.")
    # A base de teste é exclusiva e será descartada depois desta verificação.
    tripla = " ".join(termo.n3() for termo in generica)
    pedido = urllib.request.Request(
        endpoint + "/update",
        data=f"DELETE DATA {{ {tripla} . }}".encode(),
        headers={"Content-Type": "application/sparql-update"},
    )
    with urllib.request.urlopen(pedido, timeout=30):
        pass
    reduzido = ler_grafo(endpoint)
    esperado = Graph() + grafo
    esperado.remove(generica)
    if not isomorphic(reduzido, esperado) or especifica not in reduzido:
        raise AssertionError("A variante deve excluir somente a declaração genérica de Ana.")
    if verificar(endpoint) != respostas:
        raise AssertionError("As respostas mudaram com a conclusão apenas pela subpropriedade.")
    evidencia = {
        "triplas_antes": len(grafo), "triplas_na_variante": len(reduzido),
        "declaracao_especifica_preservada": True, "cinco_respostas_iguais": True,
    }
    (BASE / "05-validacao/resultados/fuseki/fuseki-subpropriedade.json").write_text(
        json.dumps(evidencia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main():
    # Porta livre e diretório temporário: não substitui um dataset em uso pelo autor.
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    endpoint = f'http://localhost:{port}/oris'
    expected_data = Graph().parse(BASE/'04-implementacoes/exemplos/exemplos.ttl')
    if not isomorphic(converter(), expected_data):
        raise AssertionError('O mapeamento CSV divergiu das instâncias de referência.')

    with tempfile.TemporaryDirectory(prefix='oris-fuseki-') as tmp:
        temporario = Path(tmp)
        arquivo_log = BASE / '05-validacao/resultados/fuseki/fuseki-verificacao.log'
        arquivo_log.write_bytes(b'')
        process = None

        def start():
            return iniciar_e_aguardar(temporario / 'tdb2', temporario / 'runtime', port, arquivo_log)

        try:
            process = start()
            before = len(ler_grafo(endpoint))
            first = importar(endpoint)
            first_graph = ler_grafo(endpoint)
            first_results = verificar(endpoint)
            second = importar(endpoint)
            second_graph = ler_grafo(endpoint)
            second_results = verificar(endpoint)
            if not isomorphic(first_graph, second_graph) or first_results != second_results:
                raise AssertionError('Segunda carga alterou o grafo ou as respostas')
            (BASE/'05-validacao/resultados/fuseki/repeticao-carga.json').write_text(json.dumps({
                'grafo_antes':before, 'apos_primeira_carga':len(first_graph),
                'apos_segunda_carga':len(second_graph), 'grafos_isomorfos':True,
                'respostas_iguais':True, 'operacao':'PUT no grafo padrão dedicado',
                'triplas_instancias':first['triplas_instancias'],
                'csv_equivalente_ao_rdf':True}, ensure_ascii=False, indent=2)+'\n', encoding="utf-8")
            parar(process)
            process = None
            process = start()
            restored = ler_grafo(endpoint)
            persisted_results = verificar(endpoint)
            if not isomorphic(second_graph, restored) or persisted_results != second_results:
                raise AssertionError('Grafo ou consultas divergiram após reiniciar TDB2')
            (BASE/'05-validacao/resultados/fuseki/persistencia.json').write_text(json.dumps({
                'reinicio_real':True, 'mesmo_diretorio_tdb2':True,
                'triplas_antes':len(second_graph),'triplas_depois':len(restored),
                'grafos_isomorfos':True, 'cinco_consultas_iguais':True,
                'isolamento':'Base de teste exclusiva; nenhum dataset existente alterado.'},ensure_ascii=False,indent=2)+'\n', encoding="utf-8")
            verificar_subpropriedade(endpoint, restored, persisted_results)
            print('Fuseki/TDB2: CSV, duas cargas, reinício e consulta pela subpropriedade verificados.')
        finally:
            if process and process.poll() is None:
                parar(process)
            # O transcript usa caminhos relativos ao diretório descartável da execução.
            texto = arquivo_log.read_text(encoding='utf-8', errors='replace')
            for prefixo in {str(temporario) + '\\', temporario.as_posix() + '/'}:
                texto = texto.replace(prefixo, '')
            arquivo_log.write_text(texto, encoding="utf-8")


if __name__ == '__main__':
    main()
