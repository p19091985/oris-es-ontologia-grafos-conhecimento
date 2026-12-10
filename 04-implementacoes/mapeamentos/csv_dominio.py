"""Mapeia tabelas de domínio para as instâncias ORIS-ES, sem URIs nas células."""
from pathlib import Path
import csv, re
from rdflib import Graph, Namespace, RDF, Literal, XSD

BASE = Path(__file__).resolve().parents[2]
O = Namespace("https://w3id.org/oris-es#")
E = Namespace("https://example.org/oris-es/dados/")


def converter(folder=None):
    folder = folder or BASE / "04-implementacoes/exemplos/csv"
    g = Graph()
    g.bind("oris", O)
    g.bind("ex", E)

    def rows(name):
        with (folder / (name + ".csv")).open(encoding="utf-8", newline="") as f:
            yield from csv.DictReader(f)

    def iri(value):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            raise ValueError(f"Identificador local inválido: {value}")
        return E[value]

    def entity(id, cls):
        g.add((iri(id), RDF.type, O[cls]))

    def link(id, prop, target):
        g.add((iri(id), O[prop], iri(target)))

    def value(id, prop, val):
        if val:
            g.add((iri(id), O[prop], Literal(val, datatype=XSD.string if prop.endswith('.nome') else XSD.date)))

    def period(row, cls):
        entity(row['id'], cls)
        for col in ('dataInicio', 'dataFim'):
            value(row['id'], cls+'.'+col, row[col])

    for r in rows('pessoas'):
        entity(r['id'], 'PessoaEgressa')
    for r in rows('saidas'):
        entity(r['id'], 'SaidaSistemaPrisional')
        link(r['pessoa'], 'Pessoa.saiuEm', r['id'])
        value(r['id'], 'SaidaSistemaPrisional.ocorreuEm', r['data'])
    for r in rows('ofertas_e_organizacoes'):
        if r['tipo'] not in ('Instituicao','Empregador','Capacitacao','ProgramaServico'):
            raise ValueError('Tipo inválido de oferta/organização')
        entity(r['id'], r['tipo'])
        value(r['id'], ('Organizacao' if r['tipo'] in ('Instituicao','Empregador') else r['tipo'])+'.nome', r['nome'])
    for table, cls, links in [
        ('disponibilizacoes', 'DisponibilizacaoServico', {'pessoa':'beneficia', 'instituicao':'temInstituicaoResponsavel', 'servico':'disponibiliza'}),
        ('acompanhamentos', 'AcompanhamentoInstitucional', {'pessoa':'acompanha', 'instituicao':'temInstituicaoResponsavel'}),
        ('vinculos', 'VinculoProfissional', {'instituicao':'vinculaInstituicao', 'profissional':'vinculaProfissional'}),
        ('atuacoes', 'AtuacaoProfissional', {'acompanhamento':'integraAcompanhamento', 'profissional':'envolveProfissional'}),
    ]:
        for r in rows(table):
            period(r, cls)
            for col, prop in links.items():
                link(r['id'], cls+'.'+prop, r[col])
            if table == 'atuacoes':
                link(r['acompanhamento'], 'AcompanhamentoInstitucional.contaCom', r['profissional'])
    for r in rows('profissionais'):
        if r['tipo'] not in ('Psicologo','Advogado','Dentista'):
            raise ValueError('Tipo profissional inválido')
        entity(r['id'], r['tipo'])
    for r in rows('insercoes'):
        cls = {'formal':'InsercaoLaboralFormal','informal':'InsercaoLaboralInformal','nao_informada':'InsercaoLaboral'}[r['modalidade']]
        entity(r['id'], cls)
        for col in ('dataInicio','dataFim'):
            value(r['id'], 'InsercaoLaboral.'+col, r[col])
        for col, prop in {'pessoa':'envolveTrabalhador','instituicao':'temInstituicaoPromotora'}.items():
            link(r['id'], 'InsercaoLaboral.'+prop, r[col])
        for employer in r['empregadores'].split('|'):
            link(r['id'], 'InsercaoLaboral.envolveEmpregador', employer)
    for r in rows('participacoes'):
        phase = {'iniciada':'ParticipacaoIniciada','concluida':'ParticipacaoConcluida','interrompida':'ParticipacaoInterrompida','suspensa':'ParticipacaoSuspensa'}[r['fase']]
        entity(r['id'], phase)
        link(r['pessoa'], 'PessoaEgressa.realizaCapacitacao', r['id'])
        link(r['id'], 'ParticipacaoCapacitacao.correspondeA', r['capacitacao'])
        for col, suffix, cls in [('inicio','inicio','InicioCapacitacao'),('conclusao','fim','ConclusaoCapacitacao')]:
            if not r[col]:
                continue
            event = r['id']+'-'+suffix
            entity(event, cls)
            value(event, 'EventoParticipacaoCapacitacao.ocorreuEm', r[col])
            link(r['id'], 'ParticipacaoCapacitacao.isConstitutedBy'+cls, event)
            link(r['id'], 'ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao', event)
            if cls == 'ConclusaoCapacitacao':
                link(r['id'], 'ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao', event)
    return g


if __name__ == '__main__':
    result = converter()
    result.serialize(BASE/'05-validacao/resultados/fuseki/csv-mapeado.ttl', format='turtle')
    print(f'{len(result)} triplas geradas a partir das tabelas de domínio.')
