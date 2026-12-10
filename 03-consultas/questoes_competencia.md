# Questões de competência

Cada consulta recebe a pessoa e a saída de referência. A janela começa na data da saída e termina antes do aniversário. Para uma saída em 29/02, o limite no ano seguinte é 28/02. Períodos de acompanhamento e atuação têm fim inclusivo e admitem fim em aberto. Em CQ04, a ordem dos eventos descreve uma sequência temporal. A avaliação usa dados fictícios.

## CQ01 — Quais programas e serviços foram disponibilizados a uma pessoa egressa no primeiro ano após a saída do sistema prisional e por quais instituições?

A instituição disponibilizou o mesmo serviço a Ana em duas ocasiões. Como os registros pertencem a saídas distintas, selecionar somente a primeira saída recupera apenas a disponibilização de 29/02/2024. [Resultado completo em CSV](../05-validacao/resultados/direto/CQ01.csv)

## CQ02 — Quais capacitações uma pessoa egressa iniciou ou concluiu no primeiro ano após a saída do sistema prisional?

Os sete marcos incluem cinco inícios e duas conclusões. Na primeira saída de Ana, a consulta preserva os dois eventos da participação, com início em 10/03/2024 e a conclusão em 10/06/2024. [Resultado completo em CSV](../05-validacao/resultados/direto/CQ02.csv)

## CQ03 — Quais pessoas egressas obtiveram emprego formal no primeiro ano após a saída do sistema prisional?

A consulta identifica a inserção formal de Ana em 01/07/2024. Bruno possui um registro informal e a modalidade de Carla permanece desconhecida, de modo que nenhum deles integra a resposta. [Resultado completo em CSV](../05-validacao/resultados/direto/CQ03.csv)

## CQ04 — Quais pessoas egressas, no primeiro ano após a saída do sistema prisional, concluíram capacitações e, posteriormente, tiveram inserção laboral?

A consulta identifica uma sequência para Ana porque a conclusão em 10/06/2024 antecedeu o início laboral em 01/07/2024. O caso de Bruno ocorre no mesmo dia e fica fora da resposta. [Resultado completo em CSV](../05-validacao/resultados/direto/CQ04.csv)

## CQ05 — Quais instituições e profissionais participaram do acompanhamento de uma pessoa egressa no primeiro ano após a saída do sistema prisional?

A distribuição das três atuações muda conforme a saída consultada. Na mesma instituição, a psicóloga e a dentista atuaram no primeiro ano da primeira saída de Ana. O advogado atuou no primeiro ano da segunda saída. [Resultado completo em CSV](../05-validacao/resultados/direto/CQ05.csv)

CQ02 e CQ04 reconhecem as relações de conclusão por meio da hierarquia de subpropriedades. Os testes retiram apenas a declaração genérica de Ana e conferem todas as respostas correspondentes. Os cinco blocos independentes estão na [coleção SPARQL](consultas_sparql.rq). O [guia de execução](../02-documentacao/README.md) mostra como executar ou extrair um bloco.
