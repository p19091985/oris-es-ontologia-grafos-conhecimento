"""Publicação em Pages derivada do Turtle original, preservado com IRIs w3id."""

import hashlib
import json
from rdflib import Graph, Literal, URIRef, RDF, OWL
from renderizar import renderizar

W3ID = 'https://w3id.org/oris-es'
PAGES = 'https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/'


def arquivos_raiz(raiz):
    publicacao = raiz / '04-implementacoes/publicacao'
    fonte = raiz / '01-ontologia/oris_es.ttl'
    original = Graph().parse(fonte, format='turtle')
    ontologia, = original.subjects(RDF.type, OWL.Ontology)
    if str(ontologia) != W3ID:
        raise ValueError('A fonte deve conservar a IRI w3id da ontologia.')
    versao = str(original.value(ontologia, OWL.versionInfo) or '')
    if not versao or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_' for c in versao):
        raise ValueError('Versão ausente ou imprópria para nome de arquivo.')
    nome_versao = f'oris_es-{versao}.ttl'
    iri_versao = str(original.value(ontologia, OWL.versionIRI))

    def endereco(valor):
        if valor == iri_versao:
            return PAGES + nome_versao
        if valor == W3ID:
            return PAGES
        if valor.startswith(W3ID + '#'):
            return PAGES + valor[len(W3ID):]
        return valor

    def termo(valor):
        if isinstance(valor, URIRef):
            return URIRef(endereco(str(valor)))
        if isinstance(valor, Literal):
            # Metadados VANN e citação também descrevem a distribuição Pages.
            texto = str(valor).replace(iri_versao, PAGES + nome_versao)
            texto = texto.replace(W3ID + '#', PAGES + '#')
            return Literal(texto, lang=valor.language, datatype=valor.datatype)
        return valor

    pages = Graph()
    for prefixo, namespace in original.namespaces():
        pages.bind(prefixo, URIRef(endereco(str(namespace))))
    for tripla in original:
        pages.add(tuple(termo(t) for t in tripla))
    turtle = pages.serialize(format='turtle', encoding='utf-8')
    # O HTML é produzido a partir dos mesmos bytes Turtle que serão publicados.
    html = renderizar(Graph().parse(data=turtle, format='turtle'), 'oris_es.ttl')
    html = html.replace('<html>', '<html lang="pt-BR">', 1)
    html = html.replace('<head>', '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">', 1)
    html = html.replace('</h1>', '''</h1><p>Documentação gerada com <strong>pyLODE</strong> a partir do próprio Turtle.</p>
    <nav aria-label="Publicação"><a href="oris_es.ttl">Turtle · GitHub Pages</a> ·
    <a href="oris_es.owl">RDF/XML · GitHub Pages</a> ·
    <a href="02-documentacao/documentacao.html">Versão w3id e documentação integrada</a> ·
    <a href="entrega.html">Materiais da entrega</a> ·
    <a href="https://github.com/p19091985/oris-es-ontologia-grafos-conhecimento">Repositório</a></nav>
    <p>Esta distribuição usa IRIs do GitHub Pages. A distribuição com IRIs
    <a href="https://w3id.org/oris-es">w3id.org/oris-es</a> está disponível no
    <a href="01-ontologia/oris_es.ttl">Turtle original</a>.
    A ativação do redirecionamento w3id depende do registro no serviço.</p>''', 1)
    html = html.replace('</head>', f'''<meta name="oris-turtle-sha256" content="{hashlib.sha256(turtle).hexdigest()}">
    <link rel="canonical" href="{PAGES}">
    <link rel="alternate" type="text/turtle" href="oris_es.ttl">
    <link rel="alternate" type="application/rdf+xml" href="oris_es.owl">
    <style>nav{{line-height:2}}#content{{max-width:1100px}}@media(max-width:900px){{body{{padding:1rem}}#content{{width:100%}}#toc{{position:static;width:auto;height:auto}}.entity{{overflow:auto}}}}</style></head>''', 1)
    registro = {
        'fonte': '01-ontologia/oris_es.ttl',
        'fonte_sha256': hashlib.sha256(fonte.read_bytes()).hexdigest(),
        'iri_original': W3ID, 'iri_pages': PAGES,
        'turtle_pages_sha256': hashlib.sha256(turtle).hexdigest(),
        'triplas_original': len(original), 'triplas_pages': len(pages),
        'transformacao': 'Substituição das IRIs da ontologia, versão e termos; atualização da citação e do namespace VANN. Os axiomas são preservados sob essa renomeação.',
    }
    return {
        'index.html': html.encode(),
        'oris_es.ttl': turtle,
        nome_versao: turtle,
        'oris_es.owl': pages.serialize(format='xml', encoding='utf-8'),
        'publicacao-pages.json': (json.dumps(registro, ensure_ascii=False, indent=2) + '\n').encode(),
        'entrega.html': (publicacao / 'index.html').read_bytes().replace(b'<base href="../../">', b''),
        'README.md': (publicacao / 'README.md').read_bytes().replace(b'](../../', b'](').replace(b'"../../', b'"'),
        '.github/workflows/publicar.yml': (publicacao / 'github-pages.yml').read_bytes(),
    }
