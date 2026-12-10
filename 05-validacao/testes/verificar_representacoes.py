"""Confere a fonte Tonto e as representações OWL direta e exportada."""

from datetime import date
import hashlib
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, XSD
from rdflib.compare import isomorphic


RAIZ = Path(__file__).resolve().parents[2]
ONTOLOGIA = RAIZ / "01-ontologia"
EVIDENCIAS = RAIZ / "05-validacao/evidencias"


def conferir():
    fonte = hashlib.sha256((ONTOLOGIA / "oris_es.tonto").read_bytes()).hexdigest()
    visualizacao = json.loads((EVIDENCIAS / "visualizacao-tonto.json").read_text(encoding="utf-8"))
    if fonte != visualizacao["sha256_modelo"]:
        raise ValueError("A fonte entregue diverge do SHA-256 do Tonto de referência.")

    ttl = Graph().parse(ONTOLOGIA / "oris_es.ttl")
    rdfxml = Graph().parse(ONTOLOGIA / "oris_es.owl", format="xml")
    if not isomorphic(ttl, rdfxml):
        raise ValueError("As serializações Turtle e RDF/XML da ontologia direta divergem.")

    oris = Namespace("https://w3id.org/oris-es#")
    dc = Namespace("http://purl.org/dc/terms/")
    vann = Namespace("http://purl.org/vocab/vann/")
    for prop in (dc.title, dc.description, dc.creator, dc.created, dc.modified, dc.bibliographicCitation, dc.language, dc.license,
                 dc.source, vann.preferredNamespacePrefix, vann.preferredNamespaceUri):
        assert (prop, RDF.type, OWL.AnnotationProperty) in ttl, prop
    assert (URIRef(str(oris)[:-1]), dc.source, URIRef("urn:sha256:" + fonte)) in ttl
    ontologia = URIRef(str(oris)[:-1])
    modificacao, = ttl.objects(ontologia, dc.modified)
    assert modificacao.datatype == XSD.date, "A data de modificação deve usar xsd:date."
    criacao = ttl.value(ontologia, dc.created)
    assert date.fromisoformat(str(modificacao)) >= date.fromisoformat(str(criacao))
    citacao, = ttl.objects(ontologia, dc.bibliographicCitation)
    assert citacao.language == "pt-BR", "A citação deve identificar o idioma."
    assert str(ttl.value(ontologia, OWL.versionInfo)) in str(citacao)
    assert str(ttl.value(ontologia, OWL.versionIRI)) in str(citacao)
    modalidade = {oris.InsercaoLaboralFormal, oris.InsercaoLaboralInformal}
    marcos = {oris.InicioCapacitacao, oris.ConclusaoCapacitacao}
    gufo = Graph().parse(ONTOLOGIA / "gufo/oris_es.ttl")
    for grafo in (ttl, gufo):
        conjuntos = [set(grafo.items(lista)) for lista in grafo.objects(None, OWL.members)]
        assert modalidade in conjuntos and marcos in conjuntos
        for classe in marcos:
            assert (classe, RDFS.subClassOf, oris.EventoParticipacaoCapacitacao) in grafo
        unioes = [set(grafo.items(lista)) for classe in grafo.objects(oris.InsercaoLaboral, OWL.equivalentClass)
                  for lista in grafo.objects(classe, OWL.unionOf)]
        assert modalidade in unioes
        assert not list(grafo.objects(oris.EventoParticipacaoCapacitacao, OWL.equivalentClass))
    inventario = json.loads((RAIZ / "04-implementacoes/mapeamentos/estrutura-conceitual.json").read_text(encoding="utf-8"))
    classes = {d["name"]: d for d in inventario["packages"][0]["declarations"] if d["$type"] == "ClassDeclaration"}
    assert classes["EventoParticipacaoCapacitacao"]["stereotype"] == "category"
    assert classes["EventoParticipacaoCapacitacao"]["natures"] == ["events"]
    assert all(classes[n]["stereotype"] == "event" for n in ("InicioCapacitacao", "ConclusaoCapacitacao"))
    material = oris["AcompanhamentoInstitucional.contaCom"]
    inversas = set(ttl.subjects(OWL.inverseOf, material))
    for classe, caminhos, alvo in [(oris.AcompanhamentoInstitucional, {material}, oris.Profissional),
                                    (oris.Profissional, inversas, oris.AcompanhamentoInstitucional)]:
        assert any(ttl.value(r, OWL.onProperty) in caminhos and (r, OWL.someValuesFrom, alvo) in ttl
                   for r in ttl.objects(classe, RDFS.subClassOf)), classe
    if not isomorphic(Graph().parse(ONTOLOGIA / "restricoes.ttl"),
                      Graph().parse(ONTOLOGIA / "gufo/restricoes.ttl")):
        raise ValueError("Os dois perfis devem validar o mesmo retrato de dados com SHACL.")

    registro = json.loads((EVIDENCIAS / "exportacao-tonto.json").read_text(encoding="utf-8"))
    documento, = registro["structuredContent"]["files"]
    exportado = (ONTOLOGIA / "gufo/oris_es.ttl").read_text(encoding="utf-8")
    if documento["content"].splitlines() != exportado.splitlines():
        raise ValueError("O Turtle gUFO diverge da saída registrada pela extensão.")
    print(f"Fonte Tonto e exportação gUFO conferidas. OWL direto: {len(ttl)} triplas nas duas serializações.")


if __name__ == "__main__":
    conferir()
