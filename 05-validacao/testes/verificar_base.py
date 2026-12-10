"""Confere que a base fictícia entregue corresponde à importação verificada."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from contextlib import closing
import sqlite3
from rdflib import Graph, RDF, RDFS, Namespace, URIRef

BASE = Path(__file__).resolve().parents[2]


def verificar(raiz=BASE, exigir_ontologia_atual=False):
    pasta = raiz/'08-base'
    registro = json.loads((pasta/'importacao.json').read_text())
    inventario = json.loads((pasta/'inventario.json').read_text())
    vocabulario = json.loads((pasta/'primeiros-nomes.json').read_text())
    for chave, arquivo in [('sqlite', pasta/'oris-es.sqlite'), ('turtle', pasta/'dados.ttl'),
                           ('vocabulario', pasta/'primeiros-nomes.json')]:
        assert registro['sha256_'+chave] == hashlib.sha256(arquivo.read_bytes()).hexdigest(), (
            f'{arquivo.name} mudou após a importação; regenere a base e execute bash 08-base/executar.sh.')
    with closing(sqlite3.connect((pasta/'oris-es.sqlite').resolve().as_uri()+'?mode=ro', uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        tabelas = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        contagens = {t: db.execute('SELECT count(*) FROM "'+t.replace('"','""')+'"').fetchone()[0] for t in tabelas}
        pessoas = db.execute('SELECT id,primeiro_nome FROM pessoas').fetchall()
        saidas = db.execute('SELECT id,pessoa,data FROM saidas').fetchall()
        for tabela, prefixo in [('disponibilizacoes','disponibilizacao'),('participacoes','participacao'),
                               ('insercoes','insercao'),('acompanhamentos','acompanhamento')]:
            assert all(re.fullmatch(prefixo+r'-\d{4,}', identificador)
                       for identificador, in db.execute(f'SELECT id FROM "{tabela}"')), (
                f'{tabela}: identificadores devem ser independentes dos nomes dos exemplos.')
    assert contagens == inventario['tabelas'] and sum(contagens.values()) == inventario['registros']
    nomes = {nome for _,nome in pessoas}
    assert nomes == set(vocabulario['nomes'])
    assert len(nomes) == vocabulario['quantidade'] == inventario['primeiros_nomes_distintos']
    assert len(pessoas) == inventario['pessoas']
    dados = Graph().parse(pasta/'dados.ttl')
    assert not any(re.search(r'(?:^|-)(?:ana|bruno|carla)(?:-|$)',str(termo).rsplit('/',1)[-1])
                   for tripla in dados for termo in tripla if isinstance(termo,URIRef)
                   and str(termo).startswith('https://example.org/oris-es/dados/')), (
        'A base ampliada não deve herdar nomes dos exemplos nos identificadores RDF.')
    fonte_ontologia = raiz/'01-ontologia/oris_es.ttl'
    ontologia = Graph().parse(fonte_ontologia)
    ontologia_atual = registro['sha256_ontologia'] == hashlib.sha256(fonte_ontologia.read_bytes()).hexdigest()
    if exigir_ontologia_atual:
        assert ontologia_atual, 'Ontologia alterada após a importação; execute bash 08-base/executar.sh.'
    o = Namespace('https://w3id.org/oris-es#')
    ex = Namespace('https://example.org/oris-es/dados/')
    assert len(dados) == registro['triplas_instancias']
    if ontologia_atual:
        assert len(dados+ontologia) == registro['triplas_total']
    assert set(dados.subjects(RDF.type,o.PessoaEgressa)) == {ex[p] for p,_ in pessoas}
    assert all(re.fullmatch(r'saida-\d{4,}', s) for s,_,_ in saidas), 'As saídas devem usar identificadores neutros.'
    assert set(dados.subjects(RDF.type,o.SaidaSistemaPrisional)) == {ex[s] for s,_,_ in saidas}
    assert set(dados.subject_objects(o['Pessoa.saiuEm'])) == {(ex[p],ex[s]) for s,p,_ in saidas}
    for identificador,_,data in saidas:
        assert str(dados.value(ex[identificador],o['SaidaSistemaPrisional.ocorreuEm'])) == data
    for identificador,nome in pessoas:
        assert identificador.startswith('pessoa-ficticia-')
        assert str(dados.value(ex[identificador],RDFS.label)).startswith(nome+' (personagem fictício ')
        assert dados.value(ex[identificador],RDFS.comment)
    consultas = json.loads((pasta/'resultados/consultas.json').read_text())
    pares_saidas = {(str(ex[p]),str(ex[s])) for s,p,_ in saidas}
    assert all((linha['pessoa'],linha['saida']) in pares_saidas
               for linhas in consultas.values() for linha in linhas), 'Consulta referencia uma saída de outra pessoa ou inexistente.'
    assert {k:len(v) for k,v in consultas.items()} == registro['quantidades_cq']
    for cq,linhas in consultas.items():
        with (pasta/'resultados'/f'{cq}.csv').open(newline='') as f:
            csv_linhas = [{k:v for k,v in r.items() if v} for r in csv.DictReader(f)]
        canon = lambda rows: sorted(json.dumps(r,sort_keys=True) for r in rows)
        assert canon(csv_linhas) == canon(linhas), cq
    for campo in ['shacl','duas_cargas_isomorfas','reinicio_real','consultas_iguais_antes_depois_reinicio']:
        assert registro[campo] is True, campo
    assert 'Conforms: True' in (pasta/'validacao-shacl.txt').read_text()
    print(f'Base conferida: {len(pessoas)} personagens, {len(nomes)} nomes e {sum(contagens.values())} registros.')
    if not ontologia_atual:
        print('A documentação será regenerada do Turtle atual. A evidência de importação conserva o hash da ontologia testada anteriormente; reexecute a importação para atualizá-la.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raiz', nargs='?', type=Path, default=BASE)
    parser.add_argument('--exigir-ontologia-atual', action='store_true')
    args = parser.parse_args()
    verificar(args.raiz.resolve(), args.exigir_ontologia_atual)
