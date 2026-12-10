"""Confere que o HTML integrado reproduz diagramas, consultas e CSVs da entrega."""

from collections import Counter
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import csv
import json
import re
import sys

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "04-implementacoes/prototipo"))
from colecao import texto_consulta


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.imagens, self.linhas = [], [], [], []
        self.linha, self.celula = None, None
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "img":
            assert attrs.get("alt"), "Imagem sem texto alternativo"
            self.imagens.append(attrs["src"])
        if tag == "h1":
            self.h1 += 1
        if tag == "tr":
            self.linha = []
        if tag in ("th", "td"):
            self.celula = []

    def handle_data(self, data):
        if self.celula is not None:
            self.celula.append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.celula is not None:
            if self.linha is not None:
                self.linha.append("".join(self.celula).strip())
            self.celula = None
        if tag == "tr" and self.linha is not None:
            self.linhas.append(self.linha)
            self.linha = None


def verificar():
    arquivo = BASE / "02-documentacao/documentacao.html"
    html = arquivo.read_text(encoding="utf-8")
    pagina = Pagina(); pagina.feed(html)
    assert pagina.h1 == 1
    repetidos = [k for k, v in Counter(pagina.ids).items() if v > 1]
    assert not repetidos, repetidos
    esperadas = {"relatorio/diagramas/" + n + ext for n,ext in [
        ("01-trabalho-servicos", ".svg"), ("02-capacitacao", ".svg"),
        ("03-acompanhamento", ".svg"), ("modelo-completo", ".svg"),
        ("04-instancias-servico", ".png"), ("05-instancias-capacitacao", ".png"),
        ("06-instancias-acompanhamento", ".png")]}
    esperadas.add("../04-implementacoes/gephi/oris-es.svg")
    assert set(pagina.imagens) == esperadas
    assert {'oris-fuseki', 'oris-neo4j', 'oris-gephi'} <= set(pagina.ids)
    locais = 0
    for link in pagina.links + pagina.imagens:
        url = urlsplit(link)
        if url.scheme:
            continue
        if url.path:
            assert (arquivo.parent / unquote(url.path)).exists(), link
        elif url.fragment:
            assert unquote(url.fragment) in pagina.ids, link
        locais += 1
    blocos = re.split(r'^// (CQ0[1-5])$', (BASE / '04-implementacoes/neo4j/consultas.cypher').read_text(encoding="utf-8"), flags=re.M)
    cypher = dict(zip(blocos[1::2], blocos[2::2]))
    quantidades = []
    for n in range(1, 6):
        cq = f"CQ{n:02}"
        artigo = re.search(r'<article class="oris-cq" id="oris-'+cq+r'">([\s\S]*?)</article>', html)[1]
        codigos = [unescape(c) for c in re.findall(r'<pre><code>([\s\S]*?)</code></pre>', artigo)]
        assert codigos == [texto_consulta(n), cypher[cq].strip()], cq
        tabela = Pagina(); tabela.feed(artigo)
        with (BASE / f"05-validacao/resultados/direto/{cq}.csv").open(encoding="utf-8", newline="") as f:
            csvs = list(csv.reader(f))
        esperado = [[v.removeprefix('https://example.org/oris-es/dados/') or '—' for v in row] for row in csvs]
        assert tabela.linhas == esperado, cq
        with (BASE / f"05-validacao/resultados/neo4j/{cq}.csv").open(encoding="utf-8", newline="") as f:
            assert list(csv.reader(f)) == csvs, cq
        quantidades.append(len(csvs)-1)
    assert quantidades == [2,7,1,1,3]
    assert 'None. Defined' not in html and 'Defined in None' not in html
    return {"diagramas": 8, "consultas_sparql": 5, "consultas_cypher": 5,
            "tabelas_resultados": 5, "quantidades_cq": quantidades,
            "links_locais_conferidos": locais, "ids_duplicados": 0,
            "consultas_e_resultados_identicos_as_fontes": True,
            "previa_navegador": "Não realizada; esta verificação examina estrutura, conteúdo e links locais."}


if __name__ == "__main__":
    print(json.dumps(verificar(), ensure_ascii=False, indent=2))
