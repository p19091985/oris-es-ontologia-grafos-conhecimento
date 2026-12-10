// CQ01
UNWIND [
  {pessoa: 'ana', saida: 'saida-ana'},
  {pessoa: 'ana', saida: 'saida-ana-2'},
  {pessoa: 'bruno', saida: 'saida-bruno'},
  {pessoa: 'carla', saida: 'saida-carla'}
] AS par
MATCH (p:ORIS {id: par.pessoa})-[:`Pessoa.saiuEm`]->(s:ORIS {id: par.saida})
WITH p, s, s.`SaidaSistemaPrisional.ocorreuEm` AS inicioJanela,
     s.`SaidaSistemaPrisional.ocorreuEm` + duration('P1Y') AS fimJanela
MATCH (d:ORIS)-[:`DisponibilizacaoServico.beneficia`]->(p),
      (d)-[:`DisponibilizacaoServico.disponibiliza`]->(programa:ORIS),
      (d)-[:`DisponibilizacaoServico.temInstituicaoResponsavel`]->(inst:ORIS)
WHERE d.`DisponibilizacaoServico.dataInicio` >= inicioJanela
  AND d.`DisponibilizacaoServico.dataInicio` < fimJanela
RETURN DISTINCT p.iri AS pessoa, s.iri AS saida, d.iri AS disponibilizacao,
  programa.iri AS programa, inst.iri AS instituicao,
  toString(d.`DisponibilizacaoServico.dataInicio`) AS data
ORDER BY pessoa, saida, disponibilizacao, programa, instituicao, data;

// CQ02
UNWIND [
  {pessoa: 'ana', saida: 'saida-ana'},
  {pessoa: 'ana', saida: 'saida-ana-2'},
  {pessoa: 'bruno', saida: 'saida-bruno'},
  {pessoa: 'carla', saida: 'saida-carla'}
] AS par
MATCH (p:ORIS {id: par.pessoa})-[:`Pessoa.saiuEm`]->(s:ORIS {id: par.saida})
WITH p, s, s.`SaidaSistemaPrisional.ocorreuEm` AS inicioJanela,
     s.`SaidaSistemaPrisional.ocorreuEm` + duration('P1Y') AS fimJanela
MATCH (p)-[:`PessoaEgressa.realizaCapacitacao`]->(part:ORIS),
      (part)-[:`ParticipacaoCapacitacao.correspondeA`]->(cap:ORIS),
      (part)-[r]->(evento:ORIS)
WHERE type(r) IN ['ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao',
                  'ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao']
  AND evento.`EventoParticipacaoCapacitacao.ocorreuEm` >= inicioJanela
  AND evento.`EventoParticipacaoCapacitacao.ocorreuEm` < fimJanela
RETURN DISTINCT p.iri AS pessoa, s.iri AS saida, part.iri AS participacao,
  cap.iri AS capacitacao,
  CASE type(r) WHEN 'ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao'
    THEN 'inicio' ELSE 'conclusao' END AS marco,
  toString(evento.`EventoParticipacaoCapacitacao.ocorreuEm`) AS data
ORDER BY pessoa, saida, participacao, capacitacao, marco, data;

// CQ03
UNWIND [
  {pessoa: 'ana', saida: 'saida-ana'},
  {pessoa: 'ana', saida: 'saida-ana-2'},
  {pessoa: 'bruno', saida: 'saida-bruno'},
  {pessoa: 'carla', saida: 'saida-carla'}
] AS par
MATCH (p:ORIS {id: par.pessoa})-[:`Pessoa.saiuEm`]->(s:ORIS {id: par.saida})
WITH p, s, s.`SaidaSistemaPrisional.ocorreuEm` AS inicioJanela,
     s.`SaidaSistemaPrisional.ocorreuEm` + duration('P1Y') AS fimJanela
MATCH (trab:ORIS:InsercaoLaboralFormal)-[:`InsercaoLaboral.envolveTrabalhador`]->(p),
      (trab)-[:`InsercaoLaboral.envolveEmpregador`]->(emp:ORIS)
WHERE trab.`InsercaoLaboral.dataInicio` >= inicioJanela
  AND trab.`InsercaoLaboral.dataInicio` < fimJanela
RETURN DISTINCT p.iri AS pessoa, s.iri AS saida, trab.iri AS insercao,
  emp.iri AS empregador, toString(trab.`InsercaoLaboral.dataInicio`) AS data
ORDER BY pessoa, saida, insercao, empregador, data;

// CQ04
UNWIND [
  {pessoa: 'ana', saida: 'saida-ana'},
  {pessoa: 'ana', saida: 'saida-ana-2'},
  {pessoa: 'bruno', saida: 'saida-bruno'},
  {pessoa: 'carla', saida: 'saida-carla'}
] AS par
MATCH (p:ORIS {id: par.pessoa})-[:`Pessoa.saiuEm`]->(s:ORIS {id: par.saida})
WITH p, s, s.`SaidaSistemaPrisional.ocorreuEm` AS inicioJanela,
     s.`SaidaSistemaPrisional.ocorreuEm` + duration('P1Y') AS fimJanela
MATCH (p)-[:`PessoaEgressa.realizaCapacitacao`]->(part:ORIS),
      (part)-[:`ParticipacaoCapacitacao.correspondeA`]->(cap:ORIS),
      (part)-[:`ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao`]->(evento:ORIS),
      (trab:ORIS)-[:`InsercaoLaboral.envolveTrabalhador`]->(p)
WHERE evento.`EventoParticipacaoCapacitacao.ocorreuEm` >= inicioJanela
  AND evento.`EventoParticipacaoCapacitacao.ocorreuEm` < fimJanela
  AND trab.`InsercaoLaboral.dataInicio` > evento.`EventoParticipacaoCapacitacao.ocorreuEm`
  AND trab.`InsercaoLaboral.dataInicio` < fimJanela
RETURN DISTINCT p.iri AS pessoa, s.iri AS saida, part.iri AS participacao,
  cap.iri AS capacitacao, toString(evento.`EventoParticipacaoCapacitacao.ocorreuEm`) AS conclusao,
  trab.iri AS insercao, toString(trab.`InsercaoLaboral.dataInicio`) AS inicioLaboral
ORDER BY pessoa, saida, participacao, capacitacao, conclusao, insercao, inicioLaboral;

// CQ05
UNWIND [
  {pessoa: 'ana', saida: 'saida-ana'},
  {pessoa: 'ana', saida: 'saida-ana-2'},
  {pessoa: 'bruno', saida: 'saida-bruno'},
  {pessoa: 'carla', saida: 'saida-carla'}
] AS par
MATCH (p:ORIS {id: par.pessoa})-[:`Pessoa.saiuEm`]->(s:ORIS {id: par.saida})
WITH p, s, s.`SaidaSistemaPrisional.ocorreuEm` AS inicioJanela,
     s.`SaidaSistemaPrisional.ocorreuEm` + duration('P1Y') AS fimJanela
MATCH (ac:ORIS)-[:`AcompanhamentoInstitucional.acompanha`]->(p),
      (ac)-[:`AcompanhamentoInstitucional.temInstituicaoResponsavel`]->(inst:ORIS)
WHERE ac.`AcompanhamentoInstitucional.dataInicio` < fimJanela
  AND (ac.`AcompanhamentoInstitucional.dataFim` IS NULL
       OR ac.`AcompanhamentoInstitucional.dataFim` >= inicioJanela)
OPTIONAL MATCH (at:ORIS)-[:`AtuacaoProfissional.integraAcompanhamento`]->(ac),
               (at)-[:`AtuacaoProfissional.envolveProfissional`]->(prof:ORIS)
WHERE at.`AtuacaoProfissional.dataInicio` < fimJanela
  AND (at.`AtuacaoProfissional.dataFim` IS NULL OR at.`AtuacaoProfissional.dataFim` >= inicioJanela)
  AND (ac.`AcompanhamentoInstitucional.dataFim` IS NULL
       OR at.`AtuacaoProfissional.dataInicio` <= ac.`AcompanhamentoInstitucional.dataFim`)
  AND (at.`AtuacaoProfissional.dataFim` IS NULL
       OR at.`AtuacaoProfissional.dataFim` >= ac.`AcompanhamentoInstitucional.dataInicio`)
RETURN DISTINCT p.iri AS pessoa, s.iri AS saida, ac.iri AS acompanhamento,
  inst.iri AS instituicao, prof.iri AS profissional, at.iri AS atuacao,
  toString(at.`AtuacaoProfissional.dataInicio`) AS inicioAtuacao,
  toString(at.`AtuacaoProfissional.dataFim`) AS fimAtuacao
ORDER BY pessoa, saida, acompanhamento, instituicao, profissional, atuacao, inicioAtuacao, fimAtuacao;
