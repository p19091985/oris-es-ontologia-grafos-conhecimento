"""Constrói a interpretação OWL direta, os dados fictícios e as restrições SHACL."""

from pathlib import Path
import hashlib
import json
from rdflib import Graph, Namespace, URIRef, BNode, Literal, RDF, RDFS, OWL, XSD
from rdflib.collection import Collection

BASE = Path(__file__).resolve().parents[2]
O = Namespace("https://w3id.org/oris-es#")
E = Namespace("https://example.org/oris-es/dados/")
SH = Namespace("http://www.w3.org/ns/shacl#")
DCT = Namespace("http://purl.org/dc/terms/")
VANN = Namespace("http://purl.org/vocab/vann/")
# Data da revisão dos metadados, preservada nas recompilações da mesma entrega.
DATA_MODIFICACAO = "2026-12-05"
ROTULOS = dict(zip(
    "Pessoa PessoaEgressa Profissional TipoProfissional Advogado Dentista Psicologo Organizacao Instituicao Empregador ProgramaServico Capacitacao SaidaSistemaPrisional DisponibilizacaoServico EventoParticipacaoCapacitacao InicioCapacitacao ConclusaoCapacitacao ParticipacaoCapacitacao ParticipacaoIniciada ParticipacaoConcluida ParticipacaoInterrompida ParticipacaoSuspensa InsercaoLaboral InsercaoLaboralFormal InsercaoLaboralInformal AcompanhamentoInstitucional VinculoProfissional AtuacaoProfissional".split(),
    ["Pessoa", "Pessoa egressa", "Profissional", "Tipo profissional", "Advogado", "Dentista", "Psicólogo", "Organização", "Instituição", "Empregador", "Programa ou serviço", "Capacitação", "Saída do sistema prisional", "Disponibilização de serviço", "Evento de participação em capacitação", "Início da capacitação", "Conclusão da capacitação", "Participação em capacitação", "Participação iniciada", "Participação concluída", "Participação interrompida", "Participação suspensa", "Inserção laboral", "Inserção laboral formal", "Inserção laboral informal", "Acompanhamento institucional", "Vínculo profissional", "Atuação profissional"]
))
ROTULOS_RELACOES = dict(zip(
    "saiuEm beneficia temInstituicaoResponsavel disponibiliza eventos inicio conclusao correspondeA realizaCapacitacao conclusaoEfetiva envolveTrabalhador temInstituicaoPromotora envolveEmpregador acompanha vinculaInstituicao vinculaProfissional integraAcompanhamento envolveProfissional contaCom".split(),
    ["saiu em", "beneficia", "tem instituição responsável", "disponibiliza", "tem evento constitutivo", "tem início", "tem conclusão", "corresponde à capacitação", "realiza capacitação", "tem conclusão efetiva", "envolve trabalhador", "tem instituição promotora", "envolve empregador", "acompanha", "vincula instituição", "vincula profissional", "integra acompanhamento", "envolve profissional", "conta com profissional"]
))
DECL = json.loads((BASE / "04-implementacoes/mapeamentos/estrutura-conceitual.json").read_text(encoding="utf-8"))[
    "packages"
][0]["declarations"]
CLASSES = [x for x in DECL if x["$type"] == "ClassDeclaration"]
DESCRICOES = {
    "Pessoa": "Ser humano que mantém sua identidade ao assumir ou deixar papéis sociais.",
    "Organizacao": "Organização identificável que pode exercer os papéis de instituição e empregador.",
    "ProgramaServico": "Programa ou serviço identificável que uma instituição pode disponibilizar à pessoa egressa.",
    "Advogado": "Profissional que exerce atuação jurídica no contexto do acompanhamento.",
    "Dentista": "Profissional que exerce atuação odontológica no contexto do acompanhamento.",
    "Psicologo": "Profissional que exerce atuação psicológica no contexto do acompanhamento.",
    "SaidaSistemaPrisional": "Evento de saída de uma pessoa do sistema prisional, cuja data pode delimitar a janela de consulta.",
    "InicioCapacitacao": "Evento ocorrido que marca o início de uma participação individual em capacitação.",
    "ConclusaoCapacitacao": "Evento ocorrido que marca a conclusão com êxito de uma participação individual em capacitação.",
}
RELACOES = {
    "saiuEm": "Associa a pessoa a cada saída prisional que integra sua história.",
    "beneficia": "Identifica a pessoa egressa à qual o serviço foi disponibilizado.",
    "temInstituicaoResponsavel": "Identifica a instituição responsável pela disponibilização ou pelo acompanhamento indicado no domínio da propriedade.",
    "disponibiliza": "Identifica o programa ou serviço disponibilizado nessa relação.",
    "eventos": "Relaciona a participação aos eventos já ocorridos que a constituem.",
    "inicio": "Identifica o único evento de início da participação.",
    "conclusao": "Identifica o evento de conclusão com êxito, quando existente.",
    "correspondeA": "Identifica a oferta de capacitação à qual a participação individual corresponde.",
    "realizaCapacitacao": "Relaciona a pessoa egressa ao processo individual de participação na capacitação.",
    "conclusaoEfetiva": "Identifica a conclusão exigida pela fase concluída e também pertencente ao histórico do processo.",
    "envolveTrabalhador": "Identifica a pessoa egressa que participa do vínculo laboral.",
    "temInstituicaoPromotora": "Identifica a instituição que promoveu a inserção laboral.",
    "envolveEmpregador": "Identifica uma ou mais organizações empregadoras na inserção laboral.",
    "acompanha": "Identifica a pessoa egressa acompanhada pela instituição.",
    "vinculaInstituicao": "Identifica a instituição do vínculo profissional.",
    "vinculaProfissional": "Identifica o profissional vinculado à instituição.",
    "integraAcompanhamento": "Identifica o acompanhamento no qual a atuação profissional ocorre.",
    "envolveProfissional": "Identifica o profissional que exerce a atuação datada.",
    "contaCom": "Relaciona acompanhamento e profissional por uma atuação profissional existente.",
}


def ref(r):
    return DECL[int(r["$ref"].split("declarations@")[1].split("/")[0])]["name"]


def bounds(c):
    return c.get("lowerBound", 1), c.get("upperBound", c.get("lowerBound", 1))


def relation_name(owner, r):
    return owner + "." + r.get("name", "isConstitutedBy" + ref(r["target"]))


def relations():
    for c in CLASSES:
        for r in c["relations"]:
            yield c["name"], r
    for r in DECL:
        if r["$type"] == "ExternalRelation":
            yield ref(r["source"]), r


def description(c):
    return DESCRICOES.get(
        c["name"], c.get("$documentation", {}).get("text", "").replace("\n", " ")
    )


def graph():
    g = Graph()
    for pre, ns in [
        ("oris", O),
        ("ex", E),
        ("owl", OWL),
        ("rdfs", RDFS),
        ("xsd", XSD),
        ("sh", SH),
        ("dcterms", DCT),
        ("vann", VANN),
    ]:
        g.bind(pre, ns)
    return g


def rdf_list(g, values):
    node = BNode()
    Collection(g, node, values)
    return node


def annotation(g, term, label, comment):
    g.add((term, RDFS.label, Literal(label, lang="pt-BR")))
    g.add((term, RDFS.comment, Literal(comment, lang="pt-BR")))
    g.add((term, RDFS.isDefinedBy, URIRef(str(O)[:-1])))


def restriction(g, owner, prop, target, card, datatype=False):
    low, high = bounds(card)
    for predicate, n in [
        (OWL.minQualifiedCardinality, low),
        (OWL.maxQualifiedCardinality, high),
    ]:
        if n == "*" or (predicate == OWL.minQualifiedCardinality and n == 0):
            continue
        b = BNode()
        g.add((owner, RDFS.subClassOf, b))
        g.add((b, RDF.type, OWL.Restriction))
        g.add((b, OWL.onProperty, prop))
        g.add((b, OWL.onDataRange if datatype else OWL.onClass, target))
        g.add((b, predicate, Literal(n, datatype=XSD.nonNegativeInteger)))


def build_ontology():
    g = graph()
    ont = URIRef(str(O)[:-1])
    g.add((ont, RDF.type, OWL.Ontology))
    g.add((ont, OWL.versionIRI, URIRef("https://w3id.org/oris-es/1.1.0-direta")))
    annotation(
        g,
        ont,
        "ORIS-ES operacional direta",
        "Interpretação OWL do recorte homologado. Dados fictícios avaliam cinco questões no primeiro ano após uma saída identificada.",
    )
    for p, v in [
        (OWL.versionInfo, Literal("1.1.0-direta")),
        (DCT.title, Literal("ORIS-ES operacional direta", lang="pt-BR")),
        (DCT.description, Literal("Interpretação operacional de um estado dos dados do recorte homologado, com eventos históricos e consultas no primeiro ano após uma saída identificada. As fases descrevem o estado atual, e não o histórico cumulativo de classificações.", lang="pt-BR")),
        (DCT.creator, Literal("Fabio da Silva Salvador")),
        (DCT.creator, Literal("Patrik Lima Pereira")),
        (DCT.created, Literal("2026-11-30", datatype=XSD.date)),
        (DCT.modified, Literal(DATA_MODIFICACAO, datatype=XSD.date)),
        (DCT.bibliographicCitation, Literal(
            "Salvador, Fabio da Silva; Pereira, Patrik Lima. ORIS-ES operacional direta. "
            "Versão 1.1.0-direta. Universidade Federal do Espírito Santo, 2026. "
            "https://w3id.org/oris-es/1.1.0-direta.",
            lang="pt-BR",
        )),
        (DCT.language, Literal("pt-BR")),
        (DCT.license, URIRef("https://creativecommons.org/licenses/by/4.0/")),
        (VANN.preferredNamespacePrefix, Literal("oris")),
        (VANN.preferredNamespaceUri, Literal(str(O), datatype=XSD.anyURI)),
    ]:
        g.add((ont, p, v))
    g.add(
        (
            ont,
            DCT.source,
            URIRef(
                "urn:sha256:" + hashlib.sha256((BASE / "01-ontologia/oris_es.tonto").read_bytes()).hexdigest()
            ),
        )
    )
    for prop in (DCT.title, DCT.description, DCT.creator, DCT.created, DCT.modified,
                 DCT.bibliographicCitation, DCT.language,
                 DCT.license, DCT.source, VANN.preferredNamespacePrefix, VANN.preferredNamespaceUri):
        g.add((prop, RDF.type, OWL.AnnotationProperty))
    for c in CLASSES:
        u = O[c["name"]]
        g.add((u, RDF.type, OWL.Class))
        annotation(g, u, ROTULOS[c["name"]], description(c))
        for parent in c["specializes"]:
            g.add((u, RDFS.subClassOf, O[ref(parent)]))
        if "instanceOf" in c:
            g.add((u, RDF.type, O[ref(c["instanceOf"])]))
        for a in c["attributes"]:
            p = O[c["name"] + "." + a["name"]]
            typ = XSD.string if a["name"] == "nome" else XSD.date
            g.add((p, RDF.type, OWL.DatatypeProperty))
            g.add((p, RDFS.domain, u))
            g.add((p, RDFS.range, typ))
            text = {
                "nome": f"Nome que identifica {ROTULOS[c['name']].lower()} nos registros do exemplo.",
                "ocorreuEm": "Data civil em que o evento ocorreu.",
                "dataInicio": "Primeiro dia do período de existência da relação.",
                "dataFim": "Último dia incluído no período. A ausência deixa o período aberto para as consultas.",
            }[a["name"]]
            attr = {"nome": "Nome", "ocorreuEm": "Data de ocorrência", "dataInicio": "Data de início", "dataFim": "Data de fim"}[a["name"]]
            annotation(g, p, attr + " — " + ROTULOS[c["name"]].lower(), text)
            restriction(g, u, p, typ, a.get("cardinality", {}), True)
    for owner, r in relations():
        p = O[relation_name(owner, r)]
        target = O[ref(r["target"])]
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.domain, O[owner]))
        g.add((p, RDFS.range, target))
        key = r.get("name", r.get("targetMeta", {}).get("name"))
        comment = RELACOES[key]
        if key == "temInstituicaoResponsavel":
            comment = "Identifica a instituição responsável " + ("por disponibilizar o programa ou serviço à pessoa egressa." if owner == "DisponibilizacaoServico" else "pelo acompanhamento institucional da pessoa egressa.")
        annotation(g, p, ROTULOS_RELACOES[key] + " — " + ROTULOS[owner].lower(), comment)
        if key == "contaCom":
            # Os dois extremos são 1..*. A cadeia admite existenciais em OWL 2 DL.
            inversa = BNode()
            g.add((inversa, OWL.inverseOf, p))
            for classe, caminho, preenchimento in ((O[owner], p, target), (target, inversa, O[owner])):
                existe = BNode()
                g.add((classe, RDFS.subClassOf, existe))
                g.add((existe, RDF.type, OWL.Restriction))
                g.add((existe, OWL.onProperty, caminho))
                g.add((existe, OWL.someValuesFrom, preenchimento))
        else:
            restriction(g, O[owner], p, target, r.get("targetCardinality", {}))
            source_card = r.get("sourceCardinality", {})
            low, high = bounds(source_card)
            if low > 0 or high != "*":
                inverse = BNode()
                g.add((inverse, OWL.inverseOf, p))
                restriction(g, target, inverse, O[owner], source_card)
    for child, parent in [
        (
            "ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao",
            "ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao",
        ),
        (
            "ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao",
            "ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao",
        ),
        (
            "ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao",
            "ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao",
        ),
    ]:
        g.add((O[child], RDFS.subPropertyOf, O[parent]))
    inv = BNode()
    g.add((inv, OWL.inverseOf, O["AtuacaoProfissional.integraAcompanhamento"]))
    g.add(
        (
            O["AcompanhamentoInstitucional.contaCom"],
            OWL.propertyChainAxiom,
            rdf_list(g, [inv, O["AtuacaoProfissional.envolveProfissional"]]),
        )
    )
    for d in DECL:
        if d["$type"] != "GeneralizationSet":
            continue
        terms = [O[ref(r)] for r in d["specifics"]]
        if d["disjoint"]:
            b = BNode()
            g.add((b, RDF.type, OWL.AllDisjointClasses))
            g.add((b, OWL.members, rdf_list(g, terms)))
        if d["complete"]:
            b = BNode()
            g.add((b, OWL.unionOf, rdf_list(g, terms)))
            g.add((O[ref(d["general"])], OWL.equivalentClass, b))
    b = BNode()
    g.add((b, RDF.type, OWL.AllDisjointClasses))
    g.add(
        (
            b,
            OWL.members,
            rdf_list(g, [O[c["name"]] for c in CLASSES if not c["specializes"]]),
        )
    )
    g.serialize(BASE / "01-ontologia/oris_es.ttl", format="turtle")
    g.serialize(BASE / "01-ontologia/oris_es.owl", format="xml")
    return g


def build_data():
    g = graph()

    def entity(name, cls):
        g.add((E[name], RDF.type, O[cls]))
        return E[name]

    def link(s, p, o):
        g.add((E[s], O[p], E[o]))

    def value(s, p, v):
        g.add(
            (
                E[s],
                O[p],
                Literal(v, datatype=XSD.string if p.endswith(".nome") else XSD.date),
            )
        )

    for person in ["ana", "bruno", "carla"]:
        entity(person, "PessoaEgressa")
    for s, person, date in [
        ("saida-ana", "ana", "2024-02-29"),
        ("saida-ana-2", "ana", "2025-06-01"),
        ("saida-bruno", "bruno", "2024-01-10"),
        ("saida-carla", "carla", "2024-03-01"),
    ]:
        entity(s, "SaidaSistemaPrisional")
        link(person, "Pessoa.saiuEm", s)
        value(s, "SaidaSistemaPrisional.ocorreuEm", date)
    for name, cls, label in [
        ("instituicao", "Instituicao", "Instituição Alfa fictícia"),
        ("empresa", "Empregador", "Empresa Beta fictícia"),
        ("curso", "Capacitacao", "Curso fictício de informática"),
        ("servico", "ProgramaServico", "Programa fictício de apoio"),
    ]:
        entity(name, cls)
        value(
            name,
            ("Organizacao" if cls in ["Instituicao", "Empregador"] else cls) + ".nome",
            label,
        )

    def period(name, cls, start, end=None):
        entity(name, cls)
        value(name, cls + ".dataInicio", start)
        if end:
            value(name, cls + ".dataFim", end)

    for name, person, start in [
        ("disp-ana", "ana", "2024-02-29"),
        ("disp-limite", "ana", "2025-02-28"),
        ("disp-ana-2", "ana", "2025-06-01"),
    ]:
        period(name, "DisponibilizacaoServico", start)
        link(name, "DisponibilizacaoServico.beneficia", person)
        link(name, "DisponibilizacaoServico.temInstituicaoResponsavel", "instituicao")
        link(name, "DisponibilizacaoServico.disponibiliza", "servico")
    for name, person, start, end, phase in [
        ("part-ana", "ana", "2024-03-10", "2024-06-10", "ParticipacaoConcluida"),
        ("part-bruno", "bruno", "2024-02-01", "2024-05-01", "ParticipacaoConcluida"),
        ("part-carla", "carla", "2024-03-20", None, "ParticipacaoSuspensa"),
        ("part-ana-2", "ana", "2025-06-02", None, "ParticipacaoIniciada"),
        ("part-interrompida", "bruno", "2024-07-01", None, "ParticipacaoInterrompida"),
    ]:
        entity(name, phase)
        link(person, "PessoaEgressa.realizaCapacitacao", name)
        link(name, "ParticipacaoCapacitacao.correspondeA", "curso")
        entity(name + "-inicio", "InicioCapacitacao")
        value(name + "-inicio", "EventoParticipacaoCapacitacao.ocorreuEm", start)
        link(
            name,
            "ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao",
            name + "-inicio",
        )
        link(
            name,
            "ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao",
            name + "-inicio",
        )
        if end:
            entity(name + "-fim", "ConclusaoCapacitacao")
            value(name + "-fim", "EventoParticipacaoCapacitacao.ocorreuEm", end)
            for p in [
                "ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao",
                "ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao",
                "ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao",
            ]:
                link(name, p, name + "-fim")
    for name, person, date, cls in [
        ("trab-ana", "ana", "2024-07-01", "InsercaoLaboralFormal"),
        ("trab-limite", "ana", "2025-02-28", "InsercaoLaboralFormal"),
        ("trab-bruno", "bruno", "2024-05-01", "InsercaoLaboralInformal"),
        ("trab-carla", "carla", "2024-04-01", "InsercaoLaboral"),
    ]:
        entity(name, cls)
        value(name, "InsercaoLaboral.dataInicio", date)
        for p, o in [
            ("envolveTrabalhador", person),
            ("temInstituicaoPromotora", "instituicao"),
            ("envolveEmpregador", "empresa"),
        ]:
            link(name, "InsercaoLaboral." + p, o)
    period("acomp-ana", "AcompanhamentoInstitucional", "2024-02-29")
    link("acomp-ana", "AcompanhamentoInstitucional.acompanha", "ana")
    link(
        "acomp-ana",
        "AcompanhamentoInstitucional.temInstituicaoResponsavel",
        "instituicao",
    )
    for name, cls, start, end in [
        ("psicologa", "Psicologo", "2024-02-29", "2024-08-01"),
        ("dentista", "Dentista", "2024-08-02", "2024-08-31"),
        ("advogado", "Advogado", "2025-03-01", None),
    ]:
        entity(name, cls)
        period("vinc-" + name, "VinculoProfissional", start, end)
        link("vinc-" + name, "VinculoProfissional.vinculaInstituicao", "instituicao")
        link("vinc-" + name, "VinculoProfissional.vinculaProfissional", name)
        period("atuacao-" + name, "AtuacaoProfissional", start, end)
        link(
            "atuacao-" + name, "AtuacaoProfissional.integraAcompanhamento", "acomp-ana"
        )
        link("atuacao-" + name, "AtuacaoProfissional.envolveProfissional", name)
        link("acomp-ana", "AcompanhamentoInstitucional.contaCom", name)
    (BASE / "04-implementacoes/exemplos").mkdir(exist_ok=True)
    g.serialize(BASE / "04-implementacoes/exemplos/exemplos.ttl", format="turtle")
    demonstracao = Graph() + g
    iri = URIRef("https://example.org/oris-es/demonstracao")
    demonstracao.add((iri, RDF.type, OWL.Ontology))
    demonstracao.add((iri, OWL.imports, URIRef("https://w3id.org/oris-es")))
    for pasta in ("01-ontologia", "01-ontologia/gufo"):
        demonstracao.serialize(BASE / pasta / "demonstracao.owl", format="xml")
    return g


PREFIX = "PREFIX oris: <https://w3id.org/oris-es#>\n"


def build_shapes():
    g = graph()

    def node(cls):
        n = O[cls + "Shape"]
        g.add((n, RDF.type, SH.NodeShape))
        g.add((n, SH.targetClass, O[cls]))
        return n

    def prop(shape, path, target, card, datatype=False):
        b = BNode()
        g.add((shape, SH.property, b))
        g.add((b, SH.path, path))
        g.add((b, SH.datatype if datatype else SH["class"], target))
        low, high = bounds(card)
        g.add((b, SH.minCount, Literal(low)))
        if high != "*":
            g.add((b, SH.maxCount, Literal(high)))
        return b

    def sparql(cls, message, body):
        b = BNode()
        g.add((node(cls), SH.sparql, b))
        g.add((b, SH.message, Literal(message, lang="pt-BR")))
        g.add((b, SH.select, Literal(PREFIX + "SELECT $this WHERE { " + body + " }")))

    for c in CLASSES:
        for a in c["attributes"]:
            prop(
                node(c["name"]),
                O[c["name"] + "." + a["name"]],
                XSD.string if a["name"] == "nome" else XSD.date,
                a.get("cardinality", {}),
                True,
            )
    for owner, r in relations():
        p = O[relation_name(owner, r)]
        target = ref(r["target"])
        prop(node(owner), p, O[target], r.get("targetCardinality", {}))
        inv = BNode()
        g.add((inv, SH.inversePath, p))
        prop(node(target), inv, O[owner], r.get("sourceCardinality", {}))
    for c in [
        "DisponibilizacaoServico",
        "InsercaoLaboral",
        "AcompanhamentoInstitucional",
        "VinculoProfissional",
        "AtuacaoProfissional",
    ]:
        sparql(
            c,
            "O fim deve ser igual ou posterior ao início.",
            f"$this oris:{c}.dataInicio ?i ; oris:{c}.dataFim ?f . FILTER(?f < ?i)",
        )
    phase_shapes = []
    for phase in [
        "ParticipacaoIniciada",
        "ParticipacaoConcluida",
        "ParticipacaoInterrompida",
        "ParticipacaoSuspensa",
    ]:
        b = BNode()
        g.add((b, SH["class"], O[phase]))
        phase_shapes.append(b)
        if phase != "ParticipacaoConcluida":
            b = BNode()
            g.add((node(phase), SH.property, b))
            g.add(
                (
                    b,
                    SH.path,
                    O["ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao"],
                )
            )
            g.add((b, SH.maxCount, Literal(0)))
    g.add((node("ParticipacaoCapacitacao"), SH.xone, rdf_list(g, phase_shapes)))
    sparql(
        "ParticipacaoCapacitacao",
        "A conclusão deve ocorrer após ou no dia do início.",
        "$this oris:ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao/oris:EventoParticipacaoCapacitacao.ocorreuEm ?i ; oris:ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao/oris:EventoParticipacaoCapacitacao.ocorreuEm ?f . FILTER(?f < ?i)",
    )
    sparql(
        "AtuacaoProfissional",
        "A atuação deve estar contida no acompanhamento.",
        "$this oris:AtuacaoProfissional.integraAcompanhamento ?a ; oris:AtuacaoProfissional.dataInicio ?i . ?a oris:AcompanhamentoInstitucional.dataInicio ?ai . OPTIONAL {$this oris:AtuacaoProfissional.dataFim ?f} OPTIONAL {?a oris:AcompanhamentoInstitucional.dataFim ?af} FILTER(?i < ?ai || (BOUND(?af) && (!BOUND(?f) || ?f > ?af)))",
    )
    sparql(
        "AtuacaoProfissional",
        "Um vínculo com a mesma instituição deve cobrir todo o período da atuação.",
        "$this oris:AtuacaoProfissional.integraAcompanhamento ?a ; oris:AtuacaoProfissional.envolveProfissional ?p ; oris:AtuacaoProfissional.dataInicio ?i . ?a oris:AcompanhamentoInstitucional.temInstituicaoResponsavel ?inst . OPTIONAL {$this oris:AtuacaoProfissional.dataFim ?f} FILTER NOT EXISTS {?v a oris:VinculoProfissional ; oris:VinculoProfissional.vinculaProfissional ?p ; oris:VinculoProfissional.vinculaInstituicao ?inst ; oris:VinculoProfissional.dataInicio ?vi . OPTIONAL {?v oris:VinculoProfissional.dataFim ?vf} FILTER(?vi <= ?i && (!BOUND(?vf) || (BOUND(?f) && ?vf >= ?f)))}",
    )
    # A restrição de um vínculo único cobrindo a atuação é o perfil adotado nos exemplos.
    for d in DECL:
        if d["$type"] == "GeneralizationSet" and d["disjoint"]:
            names = [ref(x) for x in d["specifics"]]
            for a in names:
                for b in names:
                    if a < b:
                        sparql(
                            a,
                            "Tipos disjuntos foram atribuídos à mesma instância.",
                            f"$this a oris:{b} .",
                        )
    sparql(
        "AcompanhamentoInstitucional",
        "Cada profissional declarado em contaCom deve ter atuação neste acompanhamento.",
        "$this oris:AcompanhamentoInstitucional.contaCom ?p . FILTER NOT EXISTS { "
        "?a oris:AtuacaoProfissional.integraAcompanhamento $this ; "
        "oris:AtuacaoProfissional.envolveProfissional ?p . }",
    )
    # Nos dois perfis, os dados submetidos a SHACL representam um único estado.
    conteudo = g.serialize(format="turtle")
    for pasta in ("01-ontologia", "01-ontologia/gufo"):
        (BASE / pasta / "restricoes.ttl").write_text(conteudo, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build_ontology()
    build_data()
    build_shapes()
    print("Ontologia direta, instâncias fictícias e SHACL gerados.")
