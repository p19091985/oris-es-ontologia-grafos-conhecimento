# Tabelas fictícias de domínio

O mapeamento executável está em `04-implementacoes/mapeamentos/csv_dominio.py`. Identificadores locais formam IRIs no namespace `https://example.org/oris-es/dados/`; as células não precisam conter URIs.

| Tabela | Conteúdo e mapeamento |
| --- | --- |
| pessoas | Identifica indivíduos PessoaEgressa. |
| saidas | Pessoa, saída e data geram Pessoa.saiuEm e SaidaSistemaPrisional.ocorreuEm. |
| ofertas_e_organizacoes | Tipo e nome identificam instituição, empregador, programa ou capacitação. |
| disponibilizacoes | Liga pessoa, instituição e serviço; informa início e fim. |
| participacoes | Fase atual, pessoa e oferta; início/conclusão geram eventos distintos. |
| insercoes | Pessoa, instituição promotora, empregadores e período; modalidade formal, informal ou nao_informada. |
| acompanhamentos | Liga pessoa e instituição com um período. |
| profissionais | Identifica psicóloga, dentista e advogado com o tipo correspondente. |
| vinculos | Liga profissional e instituição com um período. |
| atuacoes | Liga profissional e acompanhamento; também deriva contaCom. |

Datas usam AAAA-MM-DD. Fim vazio mantém um período aberto. Conclusão vazia não cria evento de conclusão. Empregadores múltiplos são separados por `|`. A fase é um estado atual, e não um histórico cumulativo de tipos.

O RDF em `04-implementacoes/exemplos/exemplos.ttl` é a referência independente dos casos de regressão. A conversão escreve `05-validacao/resultados/fuseki/csv-mapeado.ttl`; o teste exige equivalência à referência antes de testar o servidor. Ao adaptar o cenário, atualize explicitamente os casos esperados. Todos os dados são sintéticos.
