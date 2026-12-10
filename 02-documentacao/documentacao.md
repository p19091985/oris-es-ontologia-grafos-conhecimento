# Documentação da ORIS-ES

A ORIS-ES descreve serviços disponibilizados, capacitações, trabalho e acompanhamento no primeiro ano após uma saída identificada do sistema prisional. O modelo se destina a estudantes, pesquisadores e equipes que precisam explicitar o significado dos registros. A proposta aprovada da dupla combina o modelo conceitual Tonto e a implementação direta em OWL.

O modelo reduzido preserva 28 classes, 20 associações e quatro conjuntos de generalização. As vistas e as figuras de instâncias acompanham a [fonte do relatório](relatorio/relatorio.tex). A [documentação HTML integrada](documentacao.html) apresenta as quatro vistas conceituais, os três grafos de instâncias, as cinco consultas SPARQL e Cypher, as tabelas de resultados e o dicionário de IRIs, axiomas e anotações da implementação direta. O namespace é `https://w3id.org/oris-es#`. Os catálogos resolvem as importações localmente. A ontologia direta registra `dcterms:modified` como `2026-12-05`, do tipo `xsd:date`, e `dcterms:bibliographicCitation` em português, com autores, título, versão, instituição, ano e IRI da versão. Preservamos esses campos ao reconstruir a ontologia. As IRIs públicas da ontologia e da versão retornaram HTTP 404 na conferência de 05/12/2026. A hospedagem da entrega e o registro dos redirecionamentos são acompanhados separadamente em [publicacao.md](publicacao.md). [Verificação dos metadados e serializações](../05-validacao/testes/verificar_representacoes.py)

## Fontes e delimitação

A seção de fontes do [relatório](../07-relatorio/relatorio.pdf) relaciona os documentos de domínio aos termos do modelo. O art. 3º da Resolução CNJ 307/2019 fundamenta a descrição de pessoa egressa. A Lei de Execução Penal, o decreto que instituiu a PNAPE, o manual dos Escritórios Sociais e as publicações institucionais contextualizam assistência, acompanhamento e capacitação. As cinco questões e a janela temporal vêm da proposta. Os exemplos são fictícios. A bibliografia reúne os documentos usados e seus endereços de consulta. [Referências](referencias.bib)

## Dicionário de classes

| Classe | Estereótipo | Definição no modelo |
| --- | --- | --- |
| `Pessoa` | kind | Ser humano que mantém sua identidade ao assumir ou deixar papéis sociais. |
| `PessoaEgressa` | role | Pessoa que, após a experiência prisional, necessita de políticas públicas em decorrência dessa experiência, no recorte definido pela proposta. Ter saído da prisão, isoladamente, não afirma a necessidade de apoio. Especializa Pessoa. |
| `Profissional` | role | Pessoa no exercício de atuação profissional no acompanhamento. Especializa Pessoa. |
| `TipoProfissional` | type | Tipos de atuação profissional; as instâncias deste tipo são os papéis abaixo. A classificação admite outras atuações e mais de uma atuação por pessoa. |
| `Advogado` | role | Profissional que exerce atuação jurídica no contexto do acompanhamento. Especializa Profissional. |
| `Dentista` | role | Profissional que exerce atuação odontológica no contexto do acompanhamento. Especializa Profissional. |
| `Psicologo` | role | Profissional que exerce atuação psicológica no contexto do acompanhamento. Especializa Profissional. |
| `Organizacao` | kind | Organização identificável que pode exercer os papéis de instituição e empregador. |
| `Instituicao` | role | Organização que oferece programas/serviços ou promove o acompanhamento. Especializa Organizacao. |
| `Empregador` | role | Organização que emprega uma pessoa em uma inserção laboral. Especializa Organizacao. |
| `ProgramaServico` | kind | Programa ou serviço identificável que uma instituição pode disponibilizar à pessoa egressa. |
| `Capacitacao` | kind | Oferta formativa identificável, como um curso ou uma turma ofertada. Várias pessoas podem participar da mesma capacitação em processos distintos. Os eventos são os marcos da participação; não se confundem com a oferta. |
| `SaidaSistemaPrisional` | event | Evento de saída de uma pessoa do sistema prisional, cuja data pode delimitar a janela de consulta. |
| `DisponibilizacaoServico` | relator | Disponibilização de um programa ou serviço a uma pessoa por uma instituição. Disponibilização não implica encaminhamento, participação ou atendimento. |
| `EventoParticipacaoCapacitacao` | category of events | Marco efetivamente ocorrido na participação de uma pessoa em capacitação. Cada marco constitui um único processo individual. |
| `InicioCapacitacao` | event | Evento ocorrido que marca o início de uma participação individual em capacitação. Especializa EventoParticipacaoCapacitacao. |
| `ConclusaoCapacitacao` | event | Evento ocorrido que marca a conclusão com êxito de uma participação individual em capacitação. Especializa EventoParticipacaoCapacitacao. |
| `ParticipacaoCapacitacao` | process | Processo individual de participação em uma única oferta de capacitação. Acumula eventos já ocorridos, com um início e no máximo uma conclusão. |
| `ParticipacaoIniciada` | phase | Participação iniciada e em andamento, inclusive após uma retomada. Especializa ParticipacaoCapacitacao. |
| `ParticipacaoConcluida` | phase | Participação concluída com êxito; requer o evento de conclusão. Especializa ParticipacaoCapacitacao. |
| `ParticipacaoInterrompida` | phase | Participação encerrada sem conclusão. Especializa ParticipacaoCapacitacao. |
| `ParticipacaoSuspensa` | phase | Participação temporariamente suspensa, passível de retomada. Especializa ParticipacaoCapacitacao. |
| `InsercaoLaboral` | relator | Vínculo laboral de uma pessoa egressa, promovido por uma instituição. A instituição promotora também pode exercer o papel de empregador. |
| `InsercaoLaboralFormal` | subkind | Inserção cuja relação de emprego é formal. Especializa InsercaoLaboral. |
| `InsercaoLaboralInformal` | subkind | Inserção cuja relação de trabalho é informal. Especializa InsercaoLaboral. |
| `AcompanhamentoInstitucional` | relator | Relação de acompanhamento de uma pessoa egressa por uma instituição. |
| `VinculoProfissional` | relator | Vínculo de um profissional com uma instituição. Não se presume que todo vínculo seja empregatício: pode haver outras formas. |
| `AtuacaoProfissional` | relator | Atuação de um profissional em um acompanhamento durante determinado período. Permite distinguir quem atuou no primeiro ano de quem ingressou depois. |

## Dicionário de associações

A multiplicidade entre colchetes acompanha cada extremidade.

| Associação ou extremidade nomeada | Extremidades e significado |
| --- | --- |
| `DisponibilizacaoServico / beneficia` | DisponibilizacaoServico [0..*] → PessoaEgressa [1]. Estereótipo mediation. Identifica a pessoa egressa à qual o serviço foi disponibilizado. |
| `DisponibilizacaoServico / temInstituicaoResponsavel` | DisponibilizacaoServico [0..*] → Instituicao [1]. Estereótipo mediation. Identifica a instituição responsável por disponibilizar o programa ou serviço à pessoa egressa. |
| `DisponibilizacaoServico / disponibiliza` | DisponibilizacaoServico [0..*] → ProgramaServico [1]. Estereótipo mediation. Identifica o programa ou serviço disponibilizado nessa relação. |
| `ParticipacaoCapacitacao / eventos` | ParticipacaoCapacitacao [1] → EventoParticipacaoCapacitacao [1..*]. Estereótipo constitution. Relaciona a participação aos eventos já ocorridos que a constituem. |
| `ParticipacaoCapacitacao / inicio` | ParticipacaoCapacitacao [1] → InicioCapacitacao [1]. Estereótipo constitution. Identifica o único evento de início da participação. |
| `ParticipacaoCapacitacao / conclusao` | ParticipacaoCapacitacao [1] → ConclusaoCapacitacao [0..1]. Estereótipo constitution. Identifica o evento de conclusão com êxito, quando existente. |
| `ParticipacaoCapacitacao / correspondeA` | ParticipacaoCapacitacao [0..*] → Capacitacao [1]. Estereótipo association. Identifica a oferta de capacitação à qual a participação individual corresponde. |
| `ParticipacaoConcluida / conclusaoEfetiva` | ParticipacaoConcluida [1] → ConclusaoCapacitacao [1]. Estereótipo constitution. Identifica a conclusão exigida pela fase concluída e também pertencente ao histórico do processo. |
| `InsercaoLaboral / envolveTrabalhador` | InsercaoLaboral [0..*] → PessoaEgressa [1]. Estereótipo mediation. Identifica a pessoa egressa que participa do vínculo laboral. |
| `InsercaoLaboral / temInstituicaoPromotora` | InsercaoLaboral [0..*] → Instituicao [1]. Estereótipo mediation. Identifica a instituição que promoveu a inserção laboral. |
| `InsercaoLaboral / envolveEmpregador` | InsercaoLaboral [1..*] → Empregador [1..*]. Estereótipo mediation. Identifica uma ou mais organizações empregadoras na inserção laboral. |
| `AcompanhamentoInstitucional / acompanha` | AcompanhamentoInstitucional [0..*] → PessoaEgressa [1]. Estereótipo mediation. Identifica a pessoa egressa acompanhada pela instituição. |
| `AcompanhamentoInstitucional / temInstituicaoResponsavel` | AcompanhamentoInstitucional [0..*] → Instituicao [1]. Estereótipo mediation. Identifica a instituição responsável pelo acompanhamento institucional da pessoa egressa. |
| `VinculoProfissional / vinculaInstituicao` | VinculoProfissional [0..*] → Instituicao [1]. Estereótipo mediation. Identifica a instituição do vínculo profissional. |
| `VinculoProfissional / vinculaProfissional` | VinculoProfissional [1..*] → Profissional [1]. Estereótipo mediation. Identifica o profissional vinculado à instituição. |
| `AtuacaoProfissional / integraAcompanhamento` | AtuacaoProfissional [1..*] → AcompanhamentoInstitucional [1]. Estereótipo mediation. Identifica o acompanhamento no qual a atuação profissional ocorre. |
| `AtuacaoProfissional / envolveProfissional` | AtuacaoProfissional [1..*] → Profissional [1]. Estereótipo mediation. Identifica o profissional que exerce a atuação datada. |
| `Pessoa / saiuEm` | Pessoa [1] → SaidaSistemaPrisional [0..*]. Estereótipo participation. Associa a pessoa a cada saída prisional que integra sua história. |
| `PessoaEgressa / realizaCapacitacao` | PessoaEgressa [1] → ParticipacaoCapacitacao [0..*]. Estereótipo participation. Relaciona a pessoa egressa ao processo individual de participação na capacitação. |
| `AcompanhamentoInstitucional / contaCom` | AcompanhamentoInstitucional [1..*] → Profissional [1..*]. Estereótipo material. Relaciona acompanhamento e profissional por uma atuação profissional existente. |

## Conjuntos de generalização

AtuacoesProfissionais admite sobreposição e outros tipos de atuação. MarcosParticipacao distingue início e conclusão, com disjunção e cobertura aberta. FasesParticipacaoCapacitacao reúne as quatro fases em uma partição completa e disjunta no estado considerado. ModalidadesInsercaoLaboral divide as inserções em duas modalidades disjuntas que cobrem todo o recorte, formal e informal.

## Interpretação e avaliação

A fase registrada indica a situação atual da participação. Quando uma pessoa conclui um curso, o processo passa à fase concluída e conserva o evento de início e o de conclusão. Assim, CQ02 consegue recuperar o histórico da capacitação. No OWL/gUFO, um mesmo processo pode passar por fases distintas ao longo do tempo. Nos dois perfis, os registros submetidos às formas SHACL descrevem um único estado, em que deve haver uma fase por participação. Como os perfis compartilham a IRI da ontologia, cada demonstração deve ser aberta separadamente.

A validação com pySHACL carrega a ontologia e habilita a inferência RDFS para reconhecer as subclasses e as subpropriedades. Essa configuração é necessária, por exemplo, quando a conclusão está registrada apenas pela propriedade específica da fase concluída. As regras SHACL e as consultas comparam as datas. HermiT verifica a estrutura OWL com abstração de tipos de dados sem suporte, entre eles `xsd:date`. No servidor, as mesmas questões são executadas sobre a ontologia direta e as instâncias convertidas de CSV. A avaliação utiliza dados fictícios e fontes documentais. Os [resultados por questão](../03-consultas/questoes_competencia.md) permitem acompanhar os exemplos, e o [guia de execução](README.md) descreve como reproduzi-los.

## Projeção em Neo4j

Criamos a [implementação Neo4j](../04-implementacoes/neo4j/README.md) a partir dos dez CSVs. A projeção preserva 40 indivíduos como nós e 68 relações, incluindo superpropriedades materializadas. Relatores permanecem como nós com datas. As cinco consultas Cypher reproduzem as respostas SPARQL nos exemplos e nas variantes testadas. Na preparação dos dados, aplicamos um fechamento RDFS selecionado e validamos os CSVs em SHACL antes da carga; o Neo4j não substitui a semântica OWL nem executa essas regras SHACL dentro do banco.

## Exploração no Gephi e preservação do RDF

A implementação complementar usa a base RDF **Fuseki/TDB2**, mantida com seus scripts, consultas e evidências. O [Neo4j](../04-implementacoes/neo4j/README.md) e o [Gephi](../04-implementacoes/gephi/README.md) acrescentam duas representações dos mesmos exemplos. No Gephi, o projeto `.gephi`, os arquivos GEXF e a imagem SVG preservam 40 indivíduos e 68 arestas dirigidas. As IRIs, classes, propriedades, datas e relatores são conferidos após importação e reabertura pelo Toolkit oficial.

A disposição ForceAtlas2 e as cores são recursos visuais; o Gephi não realiza raciocínio OWL nem executa as questões de competência. As datas são texto ISO em um grafo estático. As nove verificações e as estatísticas encontram-se em [resultados/gephi](../05-validacao/resultados/gephi/). A [documentação HTML](documentacao.html#oris-gephi) reúne a visualização e os links para abrir o projeto.
