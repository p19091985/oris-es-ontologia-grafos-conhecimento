"""Renderização pyLODE compartilhada pelas publicações w3id e GitHub Pages."""
import re
from rdflib import Graph
from pylode.profiles.ontpub import OntPub


def renderizar(fonte, turtle_href):
    grafo = fonte if isinstance(fonte, Graph) else Graph().parse(fonte, format="turtle")
    html = OntPub(grafo, sort_subjects=True).make_html()
    tips = {
        "http://purl.org/vocab/vann/preferredNamespacePrefix": "Prefixo preferido para o namespace. Definido em VANN.",
        "http://purl.org/vocab/vann/preferredNamespaceUri": "URI preferida do namespace. Definida em VANN.",
        "http://purl.org/dc/terms/language": "Idioma do recurso. Definido em DCMI Metadata Terms.",
        "http://purl.org/dc/terms/modified": "Data de modificação do recurso. Definida em DCMI Metadata Terms.",
        "http://purl.org/dc/terms/bibliographicCitation": "Citação bibliográfica do recurso. Definida em DCMI Metadata Terms.",
        "https://linked.data.gov.au/def/ontpub/hasMember": "Membro da coleção apresentado pelo gerador pyLODE.",
        "http://www.w3.org/2002/07/owl#propertyChainAxiom": "Cadeia de propriedades. Definida no vocabulário OWL 2.",
    }
    for uri, tip in tips.items():
        html = re.sub(r'(href="'+re.escape(uri)+r'" title=")[^"]*(")',
                      lambda m: m[1]+tip+m[2], html)
    # O pyLODE aponta alguns nós anônimos para nomes de arquivo inexistentes.
    html = re.sub(r'<a href="(n[0-9a-f]+b[0-9]+)">\1</a>',
                  f'<a href="{turtle_href}">expressão anônima em Turtle</a>', html)
    assert "None. Defined" not in html and "Defined in None" not in html
    assert html.count("<h1>") == 1
    return html
