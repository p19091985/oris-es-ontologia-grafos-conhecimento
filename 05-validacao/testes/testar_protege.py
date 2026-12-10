"""Abre duas sessões isoladas do Protégé e consulta o plugin SPARQL via OSGi.

Requer instalação original 5.6.9 com os plugins SPARQL 3.0.0/RDF Library 3.0.1,
JDK 17+ e uma sessão gráfica DISPLAY. Não equivale à inspeção visual da GUI.
"""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / '04-implementacoes/prototipo'))
from ambiente import dados_usuario, executavel_java
from preparar_protege import comando_protege, preparar
from colecao import texto_consulta


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--instalacao',type=Path,default=Path(os.environ.get('PROTEGE_HOME') or dados_usuario()/'Protege-5.6.9').expanduser())
    args=parser.parse_args()
    resultados=BASE/'05-validacao/resultados/protege'
    resultados.mkdir(parents=True,exist_ok=True)
    dados={}
    with tempfile.TemporaryDirectory(prefix='oris-protege-teste-') as temp:
        tmp=Path(temp);app=tmp/'Protege';preparar(args.instalacao.resolve(),app)
        classes=tmp/'classes';classes.mkdir()
        cp=os.pathsep.join([str(app/'bundles/*'),str(app/'plugins/*')])
        subprocess.run([executavel_java('javac'),'--release','11','-encoding','UTF-8','-cp',cp,'-d',str(classes),str(Path(__file__).with_name('ProtegeConsultaTest.java'))],check=True)
        with ZipFile(app/'plugins/oris-teste.jar','w',ZIP_DEFLATED) as jar:
            jar.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\nBundle-ManifestVersion: 2\r\nBundle-SymbolicName: oris.teste\r\nBundle-Version: 1.0.0\r\nBundle-Activator: oris.teste.ProtegeConsultaTest\r\nDynamicImport-Package: *\r\n\r\n')
            for f in classes.rglob('*.class'):jar.write(f,f.relative_to(classes).as_posix())
        consultas=tmp/'consultas';consultas.mkdir()
        for n in range(1,6):(consultas/f'CQ{n:02}.rq').write_text(texto_consulta(n),encoding='utf-8')
        for perfil in ('direto','gufo'):
            entrada=BASE/('01-ontologia/gufo' if perfil=='gufo' else '01-ontologia')/'demonstracao.owl'
            saida=tmp/(perfil+'.json');userdir=tmp/('home-'+perfil);userdir.mkdir()
            comando = comando_protege(app, entrada, f'-Duser.home={userdir}',
                                      f'-Doris.resultado={saida}', f'-Doris.consultas={consultas}')
            with (resultados/f'{perfil}.log').open('w') as log:
                proc=subprocess.Popen(comando,cwd=app,stdout=log,stderr=subprocess.STDOUT)
                try:rc=proc.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    proc.kill();proc.wait()
                    raise RuntimeError(f'Protégé excedeu 180 segundos: {perfil}; veja o log')
            if rc or not saida.exists():
                with (resultados/f'{perfil}.log').open('a',encoding='utf-8') as log:
                    for raiz in (app,userdir):
                        for registro in raiz.rglob('*.log'):
                            log.write('\n'+registro.name+'\n'+registro.read_text(encoding='utf-8',errors='replace'))
                    if saida.exists():log.write('\n'+saida.read_text(encoding='utf-8'))
                raise RuntimeError(f'Falha no Protégé ({perfil}), código {rc}; veja o log')
            dados[perfil]=json.loads(saida.read_text(encoding='utf-8'))
            assert len(dados[perfil]['importacoes']) == (3 if perfil=='gufo' else 2), dados[perfil]
            for n in range(1,6):
                nome=f'CQ{n:02}'
                with (BASE/f'05-validacao/resultados/{perfil}/{nome}.csv').open(encoding='utf-8',newline='') as f:
                    esperado=[{k:v for k,v in r.items() if v} for r in csv.DictReader(f)]
                normal=lambda rows: sorted(json.dumps(r,sort_keys=True) for r in rows)
                assert normal(dados[perfil]['resultados'][nome])==normal(esperado),(perfil,nome,dados[perfil]['resultados'][nome],esperado)
            (resultados/f'{perfil}.json').write_text(json.dumps(dados[perfil],ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    arquivos=[BASE/'03-consultas/consultas_sparql.rq',Path(__file__),Path(__file__).with_name('ProtegeConsultaTest.java')]
    for pasta in ('01-ontologia','01-ontologia/gufo'):
        arquivos += [BASE/pasta/n for n in ('oris_es.ttl','catalog-v001.xml','demonstracao.owl')]
    arquivos += [BASE/'01-ontologia/gufo/gufo.ttl']
    evid={'data':datetime.now().astimezone().isoformat(),'aplicacao':'Protégé Desktop 5.6.9',
          'procedimento':'Duas sessões novas do aplicativo; plugin temporário OSGi chama BasicSparqlReasoner com o OWLOntologyManager aberto. Dez SELECTs comparados integralmente aos CSVs.',
          'conferidos':True,'consultas_aprovadas':10,'resultados':dados,
          'limite':'Teste de integração pela API interna; não é inspeção visual nem clique na aba SPARQL.',
          'arquivos_sha256':{p.relative_to(BASE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in arquivos}}
    (BASE/'05-validacao/evidencias/protege-consultas.json').write_text(json.dumps(evid,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Protégé: 10 consultas aprovadas nos arquivos atuais (2 sessões OSGi).')

if __name__=='__main__': main()
