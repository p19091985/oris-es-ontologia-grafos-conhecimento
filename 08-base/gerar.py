"""Cria uma base SQLite fictícia a partir de cenários sintéticos da ORIS-ES."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os
import sqlite3
import tempfile
from contextlib import closing

BASE = Path(__file__).resolve().parents[1]
PASTA = Path(__file__).resolve().parent
TABELAS = ('pessoas','ofertas_e_organizacoes','profissionais','saidas','disponibilizacoes',
           'participacoes','insercoes','acompanhamentos','vinculos','atuacoes')
IDS = {'id','pessoa','instituicao','servico','capacitacao','profissional','acompanhamento','empregadores'}
REFERENCIAS = {'pessoa':'pessoas','instituicao':'ofertas_e_organizacoes','servico':'ofertas_e_organizacoes',
              'capacitacao':'ofertas_e_organizacoes','profissional':'profissionais','acompanhamento':'acompanhamentos',
              'empregadores':'ofertas_e_organizacoes'}
PREFIXOS_NEUTROS = {'saidas':'saida', 'disponibilizacoes':'disponibilizacao',
                   'participacoes':'participacao', 'insercoes':'insercao',
                   'acompanhamentos':'acompanhamento'}


def gerar(grupos=None):
    vocabulario=json.loads((PASTA/'primeiros-nomes.json').read_text(encoding='utf-8'))
    nomes=vocabulario['nomes']
    if not nomes or len(nomes)!=len(set(nomes)):
        raise ValueError('O vocabulário deve conter primeiros nomes únicos.')
    # Ordem sintética reproduzível; não usa a ordem nem frequências dos servidores.
    nomes=sorted(nomes,key=lambda nome:hashlib.sha256(('ORIS-ES-ficcao-v1:'+nome).encode()).hexdigest())
    grupos=grupos if grupos is not None else math.ceil(len(nomes)/3)
    if not 1 <= grupos <= 1000:
        raise ValueError('Use de 1 a 1000 grupos fictícios.')
    if grupos*3 < len(nomes):
        raise ValueError('A quantidade de grupos deve permitir usar todos os primeiros nomes.')
    with (BASE/'04-implementacoes/exemplos/csv/pessoas.csv').open(encoding='utf-8',newline='') as f:
        modelos=[row['id'] for row in csv.DictReader(f)]
    assert len(modelos)==3
    pessoas={(grupo,pessoa):f'pessoa-ficticia-{(grupo-1)*3+i+1:04}'
             for grupo in range(1,grupos+1) for i,pessoa in enumerate(modelos)}
    identificadores = {}
    for tabela, prefixo in PREFIXOS_NEUTROS.items():
        with (BASE/'04-implementacoes/exemplos/csv'/f'{tabela}.csv').open(encoding='utf-8',newline='') as f:
            originais = [row['id'] for row in csv.DictReader(f)]
        for grupo in range(1,grupos+1):
            for indice, original in enumerate(originais, 1):
                identificadores[grupo, original] = f'{prefixo}-{(grupo-1)*len(originais)+indice:04}'
    with tempfile.NamedTemporaryFile(dir=PASTA, suffix='.sqlite', delete=False) as f:
        temporario = Path(f.name)
    contagens = {}
    try:
        with closing(sqlite3.connect(temporario)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            for tabela in TABELAS:
                with (BASE/'04-implementacoes/exemplos/csv'/f'{tabela}.csv').open(encoding='utf-8', newline='') as f:
                    reader=csv.DictReader(f); campos=reader.fieldnames; linhas=list(reader)
                if tabela=='pessoas':campos=campos+['primeiro_nome']
                definicoes=[]
                for campo in campos:
                    tipo='TEXT PRIMARY KEY' if campo=='id' else 'TEXT NOT NULL'
                    if campo in REFERENCIAS:tipo+=' REFERENCES '+REFERENCIAS[campo]+'(id)'
                    definicoes.append(f'"{campo}" {tipo}')
                db.execute(f'CREATE TABLE "{tabela}" ({", ".join(definicoes)})')
                novos=[]
                for grupo in range(1,grupos+1):
                    for row in linhas:
                        row=dict(row)
                        original=row['id']
                        for campo in campos:
                            if campo=='pessoa' or (campo=='id' and tabela=='pessoas'):
                                row[campo]=pessoas[grupo,row[campo]]
                            elif campo in IDS:
                                row[campo]='|'.join(identificadores.get((grupo,v),f'g{grupo:02}-{v}') for v in row[campo].split('|'))
                        if tabela=='pessoas':row['primeiro_nome']=nomes[((grupo-1)*3+modelos.index(original))%len(nomes)]
                        if 'nome' in row:row['nome']+=f' — núcleo fictício {grupo:02}'
                        novos.append([row[c] for c in campos])
                db.executemany(f'INSERT INTO "{tabela}" VALUES ({",".join("?" for _ in campos)})', novos)
                contagens[tabela]=len(novos)
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        os.replace(temporario, PASTA/'oris-es.sqlite')
    finally:
        temporario.unlink(missing_ok=True)
    resultado={'natureza':'Personagens e trajetórias fictícios; primeiros nomes de vocabulário público, sem correspondência com servidores reais.',
               'origem':'Cópias dos cenários sintéticos já documentados, com IDs próprios. Datas e casos de fronteira preservados. Nomes atribuídos em ordem sintética independente da fonte.',
               'vocabulario':'08-base/primeiros-nomes.json','primeiros_nomes_distintos':len(nomes),
               'cobertura_dos_nomes':vocabulario['cobertura'],
               'grupos':grupos,'tabelas':contagens,'registros':sum(contagens.values()),'pessoas':contagens['pessoas']}
    (PASTA/'inventario.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grupos',type=int,help='Padrão: grupos suficientes para usar todos os primeiros nomes, três personagens por grupo.')
    gerar(parser.parse_args().grupos)
