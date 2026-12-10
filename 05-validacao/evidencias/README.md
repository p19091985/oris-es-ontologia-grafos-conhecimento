# Evidências da entrega

A [auditoria geral de Windows e Ubuntu/WSL](auditoria-geral-2026-12-10.json) registra 17 etapas por ambiente, incluindo SHACL/SPARQL, HermiT, Fuseki, base SQLite, Protégé, Neo4j, Gephi e publicação. Também registra a compilação do relatório, a renderização do Word, os QR codes e a conferência de 90 artefatos sem metadados internos de origem. A apresentação é distribuída apenas em PDF; o PPTX editável permanece no projeto de trabalho. Os limites das verificações estão no próprio registro.

Para conferir os arquivos recebidos, use **manifesto-sha256.json** ou execute `python3 05-validacao/testes/empacotar.py --verificar ORIS-ES-Entrega.zip`. O manifesto identifica cada arquivo da versão entregue.

- `validacao-entrega.json`: consolidação dos testes e limites.
- `publicacao.json`: respostas HTTP públicas, hashes dos destinos da ontologia, checker w3id e redirecionamentos testados em Apache local. Não comprova ativação w3id nem registro de prefixo.
- `protege-consultas.json`: dez consultas executadas dentro do Protégé 5.6.9, nos dois perfis, com hashes das entradas.
- `validacao-tonto.json` e `exportacao-tonto.json`: validação e exportação do modelo homologado.
- `visualizacao-tonto.json`: verificação das quatro vistas e SHA-256 do modelo de referência.

Os testes do Protégé acionam a API do plugin SPARQL no processo real do aplicativo. Os testes Gephi usam o Toolkit oficial e reabrem o projeto em outro processo. Esses procedimentos não equivalem à inspeção visual da interface. A documentação HTML foi conferida por estrutura, conteúdo e links; PDFs e SVG foram renderizados e inspecionados.


## Base fictícia e Word — 06/12/2026

[verificacao-word.json](verificacao-word.json) registra a conferência do DOCX CEUR (23 páginas, seis figuras, cinco tabelas comparadas com a fonte e cinco consultas idênticas). O PDF foi apenas movido de `06-relatorio/` para `07-relatorio/`, sem mudança de bytes; registros anteriores preservam o caminho da execução. A [importação da nova base](../../08-base/importacao.json) comprova SHACL, duas cargas, reinício real e cinco consultas. O05 continua dispensado: os dados são fictícios.


## Revisão geral — 06/12/2026

A consolidação em [validacao-entrega.json](validacao-entrega.json) registra a reexecução de Tonto, dos dois perfis RDF/SHACL e HermiT, Fuseki, Neo4j, Gephi, Protégé e da base fictícia. Inclui a conferência de Word/PDF/slides e os testes de publicação. A consolidação anterior foi preservada em [histórico](historico/validacao-entrega-pre-revisao-geral-2026-12-06.json).

[Reprodução da entrega](../resultados/publicacao/copia-entrega.json) comprova a geração em outra pasta, propagação do Turtle e preservação de edições externas. [Redirecionamentos](../resultados/publicacao/redirecionamentos.json) registra cinco pedidos testados no Apache local; isso não ativa w3id. A base sintética usa primeiros nomes como vocabulário; os personagens e suas trajetórias são fictícios.

## Auditoria de 10/12/2026

O campo `auditoria_2026_12_10` em [validacao-entrega.json](validacao-entrega.json) registra os testes reexecutados em cópia separada, as verificações do PDF, do Word e da apresentação de 24 slides e a comparação com a revisão que já estava pública. O manifesto SHA-256 confere os bytes da entrega local.

## Limpeza dos metadados internos — 10/12/2026

O campo `limpeza_metadados_ampla` registra a limpeza de PDFs, imagens, arquivos Office, modelo ODT e arquivos Gephi/GEXF, inclusive componentes incorporados. As anotações da ontologia, as licenças no conteúdo e os resultados técnicos foram preservados. Os registros datados anteriores identificam as versões verificadas naquelas execuções; o manifesto contém os hashes atuais.

Na execução dessa limpeza, o relatório tinha 17 páginas em PDF e 20 na renderização do Word; a apresentação tinha 23 slides. A limpeza preservou os textos, links, pixels das páginas e imagens, além dos nós, arestas, atributos e posições do projeto Gephi. O empacotamento verifica os metadados dos formatos suportados e usa campos estruturais constantes nas entradas ZIP, sem as datas de origem.

Para repetir a limpeza de todos os arquivos não ignorados do projeto, execute `python 04-implementacoes/publicacao/normalizar_metadados.py --todos .`. Para conferir as regressões, execute `python 05-validacao/testes/testar_metadados.py`. Esses comandos usam as dependências de `04-implementacoes/publicacao/requirements.txt`.

## Identificadores das saídas — 10/12/2026

As 28 saídas da base SQLite usam códigos neutros de `saida-0001` a `saida-0028`. A importação foi repetida com validação SHACL, duas cargas e reinício do Fuseki/TDB2. As cinco consultas mantiveram as mesmas respostas sob a troca dos identificadores. O campo `saidas_identificadores_neutros` de `validacao-entrega.json` registra essa verificação; `08-base/importacao.json` e o manifesto identificam os arquivos atuais.

## Demais identificadores da base ampliada — 10/12/2026

Disponibilizações, participações, inserções e acompanhamentos passaram a usar códigos numéricos independentes dos nomes dos exemplos. A conferência das dez tabelas confirmou que os demais valores e vínculos foram preservados. O RDF, incluindo os eventos de início e conclusão das participações, e as cinco respostas permanecem equivalentes sob a renomeação. Repetimos a validação SHACL, as cargas e o reinício do Fuseki/TDB2. O campo `demais_identificadores_neutros` registra essas verificações. Os identificadores corrigidos não aparecem na apresentação atual; o PowerPoint e o PDF foram preservados integralmente.
