"""Extrai somente primeiros nomes de CSVs ou páginas HTML exportados do portal.

Os arquivos originais são lidos localmente, nunca copiados para a entrega.
Não são conservadas frequências nem correspondências com linhas de servidores.
"""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import csv
import io
import json
import unicodedata

PASTA = Path(__file__).resolve().parent
FONTE = 'https://www.camaraanchieta.es.gov.br/transparencia/rh/servidores'


def normalizar(texto):
    return unicodedata.normalize('NFC', texto.strip())


class Tabelas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tabelas = []
        self.tabela = None
        self.linha = None
        self.celula = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table': self.tabela = []
        elif tag == 'tr' and self.tabela is not None: self.linha = []
        elif tag in ('td', 'th') and self.linha is not None: self.celula = []

    def handle_data(self, data):
        if self.celula is not None: self.celula.append(data)

    def handle_endtag(self, tag):
        if tag in ('td', 'th') and self.celula is not None:
            self.linha.append(' '.join(' '.join(self.celula).split()))
            self.celula = None
        elif tag == 'tr' and self.linha is not None:
            self.tabela.append(self.linha)
            self.linha = None
        elif tag == 'table' and self.tabela is not None:
            self.tabelas.append(self.tabela)
            self.tabela = None


def extrair(arquivo):
    bruto = arquivo.read_bytes()
    try: texto = bruto.decode('utf-8-sig')
    except UnicodeDecodeError: texto = bruto.decode('cp1252')
    if arquivo.suffix.lower() in ('.html', '.htm'):
        parser = Tabelas(); parser.feed(texto); tabelas = parser.tabelas
    else:
        dialect = csv.Sniffer().sniff(texto[:8192], delimiters=';,\t')
        tabelas = [list(csv.reader(io.StringIO(texto), dialect))]
    nomes = set()
    registros = 0
    for tabela in tabelas:
        for n, linha in enumerate(tabela):
            cabecalho = [normalizar(c).casefold() for c in linha]
            if 'nome' not in cabecalho: continue
            coluna = cabecalho.index('nome')
            for registro in tabela[n+1:]:
                if len(registro) != len(linha): continue
                partes = normalizar(registro[coluna]).split()
                if not partes: continue
                nome = partes[0].title()
                if not all(c.isalpha() or c in "-'’" for c in nome):
                    raise ValueError('Primeiro nome inválido; confira o formato da exportação.')
                nomes.add(nome)
                registros += 1
            break
    if not nomes: raise ValueError('Nenhum nome encontrado na coluna NOME da exportação.')
    return nomes, registros


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arquivos', nargs='+', type=Path)
    parser.add_argument('--cobertura', required=True, help='Descreva anos, filtros e páginas realmente lidos, e as lacunas.')
    args = parser.parse_args()
    nomes = set(); registros = 0
    for arquivo in args.arquivos:
        encontrados, quantidade = extrair(arquivo)
        nomes.update(encontrados); registros += quantidade
    resultado = {
        'fonte': FONTE,
        'coletado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),
        'cobertura': args.cobertura,
        'historico_completo_comprovado': False,
        'arquivos_lidos': len(args.arquivos),
        'linhas_lidas': registros,
        'quantidade': len(nomes),
        'tratamento': 'Primeiro token do nome, Unicode NFC, capitalização e deduplicação. Sem sobrenomes, matrículas, cargos, frequências ou correspondência com registros originais.',
        'uso': 'Vocabulário para personagens fictícios. Não é cadastro de servidores nem de pessoas egressas reais; primeiro nome isolado não é garantia de anonimização.',
        'nomes': sorted(nomes, key=str.casefold),
    }
    (PASTA/'primeiros-nomes.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'{len(nomes)} primeiros nomes distintos extraídos de {registros} linhas; cobertura registrada no JSON.')


if __name__ == '__main__': main()
