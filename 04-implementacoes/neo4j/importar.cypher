// Gerado dos dez CSVs; substitui somente os nós ORIS do dataset oris-es-exemplos.

CREATE CONSTRAINT oris_iri IF NOT EXISTS FOR (n:ORIS) REQUIRE n.iri IS UNIQUE;

MATCH (n:ORIS {dataset: "oris-es-exemplos"}) DETACH DELETE n;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}) SET n += {`id`: "acomp-ana", `dataset`: "oris-es-exemplos"} SET n:`AcompanhamentoInstitucional` SET n.`AcompanhamentoInstitucional.dataInicio` = date("2024-02-29");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/advogado"}) SET n += {`id`: "advogado", `dataset`: "oris-es-exemplos"} SET n:`Advogado`:`Pessoa`:`Profissional`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/ana"}) SET n += {`id`: "ana", `dataset`: "oris-es-exemplos"} SET n:`Pessoa`:`PessoaEgressa`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/atuacao-advogado"}) SET n += {`id`: "atuacao-advogado", `dataset`: "oris-es-exemplos"} SET n:`AtuacaoProfissional` SET n.`AtuacaoProfissional.dataInicio` = date("2025-03-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/atuacao-dentista"}) SET n += {`id`: "atuacao-dentista", `dataset`: "oris-es-exemplos"} SET n:`AtuacaoProfissional` SET n.`AtuacaoProfissional.dataFim` = date("2024-08-31") SET n.`AtuacaoProfissional.dataInicio` = date("2024-08-02");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/atuacao-psicologa"}) SET n += {`id`: "atuacao-psicologa", `dataset`: "oris-es-exemplos"} SET n:`AtuacaoProfissional` SET n.`AtuacaoProfissional.dataFim` = date("2024-08-01") SET n.`AtuacaoProfissional.dataInicio` = date("2024-02-29");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/bruno"}) SET n += {`id`: "bruno", `dataset`: "oris-es-exemplos"} SET n:`Pessoa`:`PessoaEgressa`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/carla"}) SET n += {`id`: "carla", `dataset`: "oris-es-exemplos"} SET n:`Pessoa`:`PessoaEgressa`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/curso"}) SET n += {`id`: "curso", `dataset`: "oris-es-exemplos", `Capacitacao.nome`: "Curso fictício de informática"} SET n:`Capacitacao`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/dentista"}) SET n += {`id`: "dentista", `dataset`: "oris-es-exemplos"} SET n:`Dentista`:`Pessoa`:`Profissional`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/disp-ana"}) SET n += {`id`: "disp-ana", `dataset`: "oris-es-exemplos"} SET n:`DisponibilizacaoServico` SET n.`DisponibilizacaoServico.dataInicio` = date("2024-02-29");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/disp-ana-2"}) SET n += {`id`: "disp-ana-2", `dataset`: "oris-es-exemplos"} SET n:`DisponibilizacaoServico` SET n.`DisponibilizacaoServico.dataInicio` = date("2025-06-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/disp-limite"}) SET n += {`id`: "disp-limite", `dataset`: "oris-es-exemplos"} SET n:`DisponibilizacaoServico` SET n.`DisponibilizacaoServico.dataInicio` = date("2025-02-28");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/empresa"}) SET n += {`id`: "empresa", `dataset`: "oris-es-exemplos", `Organizacao.nome`: "Empresa Beta fictícia"} SET n:`Empregador`:`Organizacao`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) SET n += {`id`: "instituicao", `dataset`: "oris-es-exemplos", `Organizacao.nome`: "Instituição Alfa fictícia"} SET n:`Instituicao`:`Organizacao`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}) SET n += {`id`: "part-ana", `dataset`: "oris-es-exemplos"} SET n:`ParticipacaoCapacitacao`:`ParticipacaoConcluida`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2"}) SET n += {`id`: "part-ana-2", `dataset`: "oris-es-exemplos"} SET n:`ParticipacaoCapacitacao`:`ParticipacaoIniciada`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2-inicio"}) SET n += {`id`: "part-ana-2-inicio", `dataset`: "oris-es-exemplos"} SET n:`EventoParticipacaoCapacitacao`:`InicioCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2025-06-02");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-ana-fim"}) SET n += {`id`: "part-ana-fim", `dataset`: "oris-es-exemplos"} SET n:`ConclusaoCapacitacao`:`EventoParticipacaoCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-06-10");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-ana-inicio"}) SET n += {`id`: "part-ana-inicio", `dataset`: "oris-es-exemplos"} SET n:`EventoParticipacaoCapacitacao`:`InicioCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-03-10");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}) SET n += {`id`: "part-bruno", `dataset`: "oris-es-exemplos"} SET n:`ParticipacaoCapacitacao`:`ParticipacaoConcluida`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-fim"}) SET n += {`id`: "part-bruno-fim", `dataset`: "oris-es-exemplos"} SET n:`ConclusaoCapacitacao`:`EventoParticipacaoCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-05-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-inicio"}) SET n += {`id`: "part-bruno-inicio", `dataset`: "oris-es-exemplos"} SET n:`EventoParticipacaoCapacitacao`:`InicioCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-02-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-carla"}) SET n += {`id`: "part-carla", `dataset`: "oris-es-exemplos"} SET n:`ParticipacaoCapacitacao`:`ParticipacaoSuspensa`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-carla-inicio"}) SET n += {`id`: "part-carla-inicio", `dataset`: "oris-es-exemplos"} SET n:`EventoParticipacaoCapacitacao`:`InicioCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-03-20");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida"}) SET n += {`id`: "part-interrompida", `dataset`: "oris-es-exemplos"} SET n:`ParticipacaoCapacitacao`:`ParticipacaoInterrompida`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida-inicio"}) SET n += {`id`: "part-interrompida-inicio", `dataset`: "oris-es-exemplos"} SET n:`EventoParticipacaoCapacitacao`:`InicioCapacitacao` SET n.`EventoParticipacaoCapacitacao.ocorreuEm` = date("2024-07-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/psicologa"}) SET n += {`id`: "psicologa", `dataset`: "oris-es-exemplos"} SET n:`Pessoa`:`Profissional`:`Psicologo`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/saida-ana"}) SET n += {`id`: "saida-ana", `dataset`: "oris-es-exemplos"} SET n:`SaidaSistemaPrisional` SET n.`SaidaSistemaPrisional.ocorreuEm` = date("2024-02-29");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/saida-ana-2"}) SET n += {`id`: "saida-ana-2", `dataset`: "oris-es-exemplos"} SET n:`SaidaSistemaPrisional` SET n.`SaidaSistemaPrisional.ocorreuEm` = date("2025-06-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/saida-bruno"}) SET n += {`id`: "saida-bruno", `dataset`: "oris-es-exemplos"} SET n:`SaidaSistemaPrisional` SET n.`SaidaSistemaPrisional.ocorreuEm` = date("2024-01-10");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/saida-carla"}) SET n += {`id`: "saida-carla", `dataset`: "oris-es-exemplos"} SET n:`SaidaSistemaPrisional` SET n.`SaidaSistemaPrisional.ocorreuEm` = date("2024-03-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/servico"}) SET n += {`id`: "servico", `dataset`: "oris-es-exemplos", `ProgramaServico.nome`: "Programa fictício de apoio"} SET n:`ProgramaServico`;

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/trab-ana"}) SET n += {`id`: "trab-ana", `dataset`: "oris-es-exemplos"} SET n:`InsercaoLaboral`:`InsercaoLaboralFormal` SET n.`InsercaoLaboral.dataInicio` = date("2024-07-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/trab-bruno"}) SET n += {`id`: "trab-bruno", `dataset`: "oris-es-exemplos"} SET n:`InsercaoLaboral`:`InsercaoLaboralInformal` SET n.`InsercaoLaboral.dataInicio` = date("2024-05-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/trab-carla"}) SET n += {`id`: "trab-carla", `dataset`: "oris-es-exemplos"} SET n:`InsercaoLaboral` SET n.`InsercaoLaboral.dataInicio` = date("2024-04-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/trab-limite"}) SET n += {`id`: "trab-limite", `dataset`: "oris-es-exemplos"} SET n:`InsercaoLaboral`:`InsercaoLaboralFormal` SET n.`InsercaoLaboral.dataInicio` = date("2025-02-28");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/vinc-advogado"}) SET n += {`id`: "vinc-advogado", `dataset`: "oris-es-exemplos"} SET n:`VinculoProfissional` SET n.`VinculoProfissional.dataInicio` = date("2025-03-01");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/vinc-dentista"}) SET n += {`id`: "vinc-dentista", `dataset`: "oris-es-exemplos"} SET n:`VinculoProfissional` SET n.`VinculoProfissional.dataFim` = date("2024-08-31") SET n.`VinculoProfissional.dataInicio` = date("2024-08-02");

MERGE (n:ORIS {iri: "https://example.org/oris-es/dados/vinc-psicologa"}) SET n += {`id`: "vinc-psicologa", `dataset`: "oris-es-exemplos"} SET n:`VinculoProfissional` SET n.`VinculoProfissional.dataFim` = date("2024-08-01") SET n.`VinculoProfissional.dataInicio` = date("2024-02-29");

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`AcompanhamentoInstitucional.acompanha`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/advogado"}) MERGE (a)-[r:`AcompanhamentoInstitucional.contaCom`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/dentista"}) MERGE (a)-[r:`AcompanhamentoInstitucional.contaCom`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/psicologa"}) MERGE (a)-[r:`AcompanhamentoInstitucional.contaCom`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`AcompanhamentoInstitucional.temInstituicaoResponsavel`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/saida-ana"}) MERGE (a)-[r:`Pessoa.saiuEm`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/saida-ana-2"}) MERGE (a)-[r:`Pessoa.saiuEm`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}) MERGE (a)-[r:`PessoaEgressa.realizaCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2"}) MERGE (a)-[r:`PessoaEgressa.realizaCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-advogado"}), (b:ORIS {iri: "https://example.org/oris-es/dados/advogado"}) MERGE (a)-[r:`AtuacaoProfissional.envolveProfissional`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-advogado"}), (b:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}) MERGE (a)-[r:`AtuacaoProfissional.integraAcompanhamento`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-dentista"}), (b:ORIS {iri: "https://example.org/oris-es/dados/dentista"}) MERGE (a)-[r:`AtuacaoProfissional.envolveProfissional`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-dentista"}), (b:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}) MERGE (a)-[r:`AtuacaoProfissional.integraAcompanhamento`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-psicologa"}), (b:ORIS {iri: "https://example.org/oris-es/dados/psicologa"}) MERGE (a)-[r:`AtuacaoProfissional.envolveProfissional`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/atuacao-psicologa"}), (b:ORIS {iri: "https://example.org/oris-es/dados/acomp-ana"}) MERGE (a)-[r:`AtuacaoProfissional.integraAcompanhamento`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/saida-bruno"}) MERGE (a)-[r:`Pessoa.saiuEm`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}) MERGE (a)-[r:`PessoaEgressa.realizaCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida"}) MERGE (a)-[r:`PessoaEgressa.realizaCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/saida-carla"}) MERGE (a)-[r:`Pessoa.saiuEm`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-carla"}) MERGE (a)-[r:`PessoaEgressa.realizaCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`DisponibilizacaoServico.beneficia`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/servico"}) MERGE (a)-[r:`DisponibilizacaoServico.disponibiliza`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`DisponibilizacaoServico.temInstituicaoResponsavel`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`DisponibilizacaoServico.beneficia`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/servico"}) MERGE (a)-[r:`DisponibilizacaoServico.disponibiliza`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`DisponibilizacaoServico.temInstituicaoResponsavel`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`DisponibilizacaoServico.beneficia`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/servico"}) MERGE (a)-[r:`DisponibilizacaoServico.disponibiliza`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/disp-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`DisponibilizacaoServico.temInstituicaoResponsavel`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/curso"}) MERGE (a)-[r:`ParticipacaoCapacitacao.correspondeA`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-fim"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-fim"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-fim"}) MERGE (a)-[r:`ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/curso"}) MERGE (a)-[r:`ParticipacaoCapacitacao.correspondeA`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-ana-2-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/curso"}) MERGE (a)-[r:`ParticipacaoCapacitacao.correspondeA`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-fim"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByConclusaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-fim"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-bruno-fim"}) MERGE (a)-[r:`ParticipacaoConcluida.isConstitutedByConclusaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/curso"}) MERGE (a)-[r:`ParticipacaoCapacitacao.correspondeA`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-carla-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-carla-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida"}), (b:ORIS {iri: "https://example.org/oris-es/dados/curso"}) MERGE (a)-[r:`ParticipacaoCapacitacao.correspondeA`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByEventoParticipacaoCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida"}), (b:ORIS {iri: "https://example.org/oris-es/dados/part-interrompida-inicio"}) MERGE (a)-[r:`ParticipacaoCapacitacao.isConstitutedByInicioCapacitacao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/empresa"}) MERGE (a)-[r:`InsercaoLaboral.envolveEmpregador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`InsercaoLaboral.envolveTrabalhador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-ana"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`InsercaoLaboral.temInstituicaoPromotora`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/empresa"}) MERGE (a)-[r:`InsercaoLaboral.envolveEmpregador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/bruno"}) MERGE (a)-[r:`InsercaoLaboral.envolveTrabalhador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-bruno"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`InsercaoLaboral.temInstituicaoPromotora`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/empresa"}) MERGE (a)-[r:`InsercaoLaboral.envolveEmpregador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/carla"}) MERGE (a)-[r:`InsercaoLaboral.envolveTrabalhador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-carla"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`InsercaoLaboral.temInstituicaoPromotora`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/empresa"}) MERGE (a)-[r:`InsercaoLaboral.envolveEmpregador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/ana"}) MERGE (a)-[r:`InsercaoLaboral.envolveTrabalhador`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/trab-limite"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`InsercaoLaboral.temInstituicaoPromotora`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-advogado"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`VinculoProfissional.vinculaInstituicao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-advogado"}), (b:ORIS {iri: "https://example.org/oris-es/dados/advogado"}) MERGE (a)-[r:`VinculoProfissional.vinculaProfissional`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-dentista"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`VinculoProfissional.vinculaInstituicao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-dentista"}), (b:ORIS {iri: "https://example.org/oris-es/dados/dentista"}) MERGE (a)-[r:`VinculoProfissional.vinculaProfissional`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-psicologa"}), (b:ORIS {iri: "https://example.org/oris-es/dados/instituicao"}) MERGE (a)-[r:`VinculoProfissional.vinculaInstituicao`]->(b) SET r.inferida = false;

MATCH (a:ORIS {iri: "https://example.org/oris-es/dados/vinc-psicologa"}), (b:ORIS {iri: "https://example.org/oris-es/dados/psicologa"}) MERGE (a)-[r:`VinculoProfissional.vinculaProfissional`]->(b) SET r.inferida = false;
