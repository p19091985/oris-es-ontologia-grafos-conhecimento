"""Confere a distribuição Pages, a versão w3id e os links do HTML publicado."""

import argparse
from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from rdflib import Graph, Literal, URIRef, RDF, OWL
from rdflib.compare import isomorphic

W3ID = 'https://w3id.org/oris-es'
PAGES = 'https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/'


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.hashes = [], [], []
        self.titulos = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'h1':
            self.titulos += 1
        for atributo in ('href', 'src'):
            if atributo in attrs and not (tag == 'link' and attrs.get('rel') == 'canonical'):
                self.links.append(attrs[atributo])
        if tag == 'meta' and attrs.get('name') == 'oris-turtle-sha256':
            self.hashes.append(attrs['content'])


def verificar(raiz):
    fonte = raiz / '01-ontologia/oris_es.ttl'
    turtle = raiz / 'oris_es.ttl'
    original = Graph().parse(fonte)
    pages = Graph().parse(turtle)
    assert isomorphic(pages, Graph().parse(raiz / 'oris_es.owl', format='xml')), 'RDF/XML diverge do Turtle Pages'
    assert list(pages.subjects(RDF.type, OWL.Ontology)) == [URIRef(PAGES)]
    assert list(original.subjects(RDF.type, OWL.Ontology)) == [URIRef(W3ID)]
    versao_original = str(original.value(URIRef(W3ID), OWL.versionIRI))
    versao_pages = str(pages.value(URIRef(PAGES), OWL.versionIRI))
    assert versao_pages.startswith(PAGES)
    assert (raiz / versao_pages.removeprefix(PAGES)).read_bytes() == turtle.read_bytes()

    def reverter(termo):
        if isinstance(termo, URIRef):
            s = str(termo)
            if s == PAGES:
                return URIRef(W3ID)
            if s == versao_pages:
                return URIRef(versao_original)
            if s.startswith(PAGES + '#'):
                return URIRef(W3ID + s[len(PAGES):])
        if isinstance(termo, Literal):
            texto = str(termo).replace(versao_pages, versao_original).replace(PAGES + '#', W3ID + '#')
            return Literal(texto, lang=termo.language, datatype=termo.datatype)
        return termo

    revertido = Graph()
    for tripla in pages:
        revertido.add(tuple(reverter(t) for t in tripla))
    assert isomorphic(revertido, original), 'Os axiomas mudaram além da renomeação de IRIs'
    registro = json.loads((raiz / 'publicacao-pages.json').read_text())
    assert registro['fonte_sha256'] == hashlib.sha256(fonte.read_bytes()).hexdigest()
    assert registro['turtle_pages_sha256'] == hashlib.sha256(turtle.read_bytes()).hexdigest()
    html = (raiz / 'index.html').read_text(encoding='utf-8')
    pagina = Pagina(); pagina.feed(html)
    assert pagina.titulos == 1
    assert not [i for i, n in Counter(pagina.ids).items() if n > 1], 'IDs duplicados'
    assert pagina.hashes == [registro['turtle_pages_sha256']], 'HTML não corresponde ao Turtle publicado'
    assert 'pyLODE' in html and 'Classes' in html
    for link in pagina.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        if url.path:
            assert (raiz / unquote(url.path)).is_file(), f'Link quebrado: {link}'
        elif url.fragment:
            assert unquote(url.fragment) in pagina.ids, f'Âncora ausente: {link}'
    termos = {str(s).removeprefix(PAGES + '#') for tipo in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
              for s in pages.subjects(RDF.type, tipo) if str(s).startswith(PAGES + '#')}
    assert termos <= set(pagina.ids), f'IRIs de termos sem âncora HTML: {termos - set(pagina.ids)}'
    workflow = (raiz / '.github/workflows/publicar.yml').read_text()
    assert workflow == (raiz / '04-implementacoes/publicacao/github-pages.yml').read_text()
    print(f'Publicação conferida: {len(pages)} triplas equivalentes, {len(termos)} termos navegáveis e {len(pagina.links)} links HTML.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destino', type=Path)
    verificar(parser.parse_args().destino.resolve())
