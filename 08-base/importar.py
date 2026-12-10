"""Importa SQLite fictício em Fuseki/TDB2 local e verifica consultas e persistência."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import csv
import hashlib
import json
import re
import socket
import sqlite3
import sys
import tempfile
import urllib.parse
import urllib.request
from rdflib import Graph, Literal, XSD, RDFS, URIRef
from rdflib.compare import isomorphic
from pyshacl import validate

BASE=Path(__file__).resolve().parents[1]
PASTA=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/'04-implementacoes/mapeamentos'))
sys.path.insert(0,str(BASE/'04-implementacoes/prototipo'))
from csv_dominio import converter
from colecao import texto_consulta
from ambiente import dados_usuario
from fuseki import iniciar_e_aguardar, parar
from gerar import TABELAS


def preparar():
    arquivo=PASTA/'oris-es.sqlite'
    if not arquivo.is_file():raise FileNotFoundError('Execute python3 08-base/gerar.py primeiro.')
    with sqlite3.connect(arquivo.as_uri()+'?mode=ro',uri=True) as db,tempfile.TemporaryDirectory(prefix='oris-base-csv-') as tmp:
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        for tabela in TABELAS:
            cursor=db.execute(f'SELECT * FROM "{tabela}" ORDER BY id')
            with (Path(tmp)/(tabela+'.csv')).open('w',encoding='utf-8',newline='') as f:
                w=csv.writer(f);w.writerow([col[0] for col in cursor.description]);w.writerows(cursor)
        pares=db.execute('SELECT pessoa,id FROM saidas ORDER BY id').fetchall()
        dados=converter(Path(tmp))
        for identificador,nome in db.execute('SELECT id,primeiro_nome FROM pessoas ORDER BY id'):
            sujeito=URIRef('https://example.org/oris-es/dados/'+identificador)
            dados.add((sujeito,RDFS.label,Literal(f'{nome} (personagem fictício {identificador.rsplit("-",1)[-1]})',lang='pt-BR')))
            dados.add((sujeito,RDFS.comment,Literal('Personagem e trajetória inventados para testes; não representa servidor público nem pessoa egressa real.',lang='pt-BR')))
    ontologia=Graph().parse(BASE/'01-ontologia/oris_es.ttl')
    ok,_,relatorio=validate(dados,shacl_graph=Graph().parse(BASE/'01-ontologia/restricoes.ttl'),ont_graph=ontologia,inference='rdfs',advanced=True)
    if not ok:raise ValueError(relatorio)
    (PASTA/'validacao-shacl.txt').write_text(str(relatorio),encoding='utf-8')
    dados.serialize(destination=PASTA/'dados.ttl',format='turtle')
    consultas={}
    for n in range(1,6):
        parametros='VALUES (?pessoa ?saida) {\n'+'\n'.join(f'  (ex:{p} ex:{s})' for p,s in pares)+'\n}'
        consultas[f'CQ{n:02}']=re.sub(r'# INICIO_PARAMETROS[\s\S]*?# FIM_PARAMETROS',parametros,texto_consulta(n))
    (PASTA/'consultas.rq').write_text('\n\n'.join('# '+cq+'\n'+q for cq,q in consultas.items())+'\n',encoding='utf-8')
    return dados,ontologia+dados,consultas


def equivalentes(a,b):
    # RDF 1.1: um literal simples sem idioma equivale a xsd:string.
    # Jena serializa esses valores sem datatype; RDFLib distingue a forma lexical.
    def normalizar(g):
        out=Graph()
        for s,p,o in g:
            if isinstance(o,Literal) and not o.language and o.datatype is None:
                o=Literal(str(o),datatype=XSD.string)
            out.add((s,p,o))
        return out
    return isomorphic(normalizar(a),normalizar(b))


def canon(linhas):return sorted(json.dumps(r,sort_keys=True) for r in linhas)

def ler(endpoint):
    request=urllib.request.Request(endpoint+'/data?default',headers={'Accept':'text/turtle'})
    with urllib.request.urlopen(request,timeout=30) as r:return Graph().parse(data=r.read(),format='turtle')

def consultar(endpoint,consultas):
    resultados={}
    for cq,q in consultas.items():
        request=urllib.request.Request(endpoint+'/query',data=urllib.parse.urlencode({'query':q}).encode(),headers={'Accept':'application/sparql-results+json'})
        with urllib.request.urlopen(request,timeout=30) as r:res=json.load(r)
        resultados[cq]=[{k:v['value'] for k,v in row.items()} for row in res['results']['bindings']]
    return resultados


def importar():
    dados,grafo,consultas=preparar()
    esperados={cq:[{str(k):str(v) for k,v in row.asdict().items()} for row in grafo.query(q)] for cq,q in consultas.items()}
    # Cada versão dos dados/ontologia usa um diretório próprio; preserva cargas anteriores.
    assinatura=hashlib.sha256((PASTA/'oris-es.sqlite').read_bytes()+(BASE/'01-ontologia/oris_es.ttl').read_bytes()).hexdigest()[:16]
    cache=dados_usuario()/'base-ficticia-oris-es'/assinatura
    cache.mkdir(parents=True,exist_ok=True)
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));porta=sock.getsockname()[1]
    endpoint=f'http://localhost:{porta}/oris'
    processo=None
    with tempfile.TemporaryDirectory(prefix='oris-base-runtime-') as tmp:
        log_path=Path(tmp)/'fuseki.log'
        def iniciar():
            return iniciar_e_aguardar(cache, tmp, porta, log_path)
        try:
            processo=iniciar()
            anterior=ler(endpoint)
            if len(anterior) and not equivalentes(anterior,grafo):
                raise RuntimeError('A base TDB2 dedicada já contém outro grafo. Preserve-a antes de reconstruir o cenário.')
            status=[]
            for _ in range(2):
                request=urllib.request.Request(endpoint+'/data?default',data=grafo.serialize(format='turtle').encode(),method='PUT',headers={'Content-Type':'text/turtle'})
                with urllib.request.urlopen(request,timeout=60) as r:status.append(r.status)
                assert equivalentes(ler(endpoint),grafo),'Grafo importado diferente da fonte'
                resultado=consultar(endpoint,consultas)
                assert all(canon(resultado[cq])==canon(esperados[cq]) for cq in consultas),'Consultas divergentes'
            parar(processo);processo=None;processo=iniciar()
            assert equivalentes(ler(endpoint),grafo),'Grafo não persistiu após reinício'
            persistido=consultar(endpoint,consultas)
            assert all(canon(persistido[cq])==canon(esperados[cq]) for cq in consultas)
        finally:
            if processo and processo.poll() is None:parar(processo)
    saida=PASTA/'resultados';saida.mkdir(exist_ok=True)
    for cq,linhas in persistido.items():
        colunas=[str(v) for v in grafo.query(consultas[cq]).vars]
        with (saida/(cq+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=colunas);w.writeheader();w.writerows(linhas)
    (saida/'consultas.json').write_text(json.dumps(persistido,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    evidencia={'executado_em':datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),'fonte':'08-base/oris-es.sqlite',
               'sha256_sqlite':hashlib.sha256((PASTA/'oris-es.sqlite').read_bytes()).hexdigest(),
               'sha256_turtle':hashlib.sha256((PASTA/'dados.ttl').read_bytes()).hexdigest(),
               'sha256_ontologia':hashlib.sha256((BASE/'01-ontologia/oris_es.ttl').read_bytes()).hexdigest(),
               'sha256_vocabulario':hashlib.sha256((PASTA/'primeiros-nomes.json').read_bytes()).hexdigest(),
               'dados_reais':False,'natureza':'Trajetórias fictícias; apenas o vocabulário de primeiros nomes tem fonte pública, documentada em primeiros-nomes.json.',
               'shacl':True,'triplas_instancias':len(dados),'triplas_total':len(grafo),
               'status_http_cargas':status,'comparacao_rdf':'Isomorfismo com normalização de literais simples para xsd:string conforme RDF 1.1','duas_cargas_isomorfas':True,'reinicio_real':True,
               'consultas_iguais_antes_depois_reinicio':True,'quantidades_cq':{k:len(v) for k,v in persistido.items()},
               'persistencia':'TDB2 na área de dados do usuário: mestrado/base-ficticia-oris-es/'+assinatura,
               'servidor':'Local, em porta livre, encerrado após a verificação; arquivos TDB2 preservados fora da entrega.'}
    (PASTA/'importacao.json').write_text(json.dumps(evidencia,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidencia,ensure_ascii=False,indent=2))

if __name__=='__main__':importar()
