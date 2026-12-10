# Base fictícia e importação ORIS-ES

Esta pasta contém uma base SQLite de **personagens e trajetórias fictícios**, importada e verificada em Apache Jena Fuseki/TDB2. Apenas o vocabulário de primeiros nomes vem de uma fonte pública. Os personagens não representam servidores da Câmara nem pessoas egressas reais. A importação comprova C03; O05 (importar uma base real de pessoas egressas) permanece dispensado.

## Origem e cobertura dos nomes

Foram extraídos **19 primeiros nomes distintos de 20 linhas da primeira página**, referente a 2024, situação Ativo, no [portal da Câmara Municipal de Anchieta](https://www.camaraanchieta.es.gov.br/transparencia/rh/servidores), em 06/12/2026. **A coleta é parcial**: o seletor mostra 2023 e 2024, mas as demais páginas, filtros e exportações retornaram HTTP 403 com proteção Cloudflare. Não se comprovou cobertura de todos os registros de 2024 nem de todos os servidores que já passaram pela Câmara.

[primeiros-nomes.json](primeiros-nomes.json) registra a fonte, data, alcance e o vocabulário deduplicado. Foram conservados apenas o primeiro token de cada nome, com normalização Unicode e capitalização; acentos existentes são preservados. Não foram incluídos sobrenomes, matrículas, cargos, remunerações ou frequências dos nomes. Os arquivos originais do portal não integram a entrega.

Atribuímos os nomes em uma ordem sintética reproduzível, independente da ordem dos registros de origem. Todos os 19 nomes são usados; dois se repetem para completar os grupos de teste. Não há tabela de correspondência entre personagens e servidores. Os primeiros nomes servem apenas como vocabulário para personagens em locais e contexto próprios do cenário inventado. Compartilhar um primeiro nome não estabelece correspondência com um servidor. Os eventos de saída, emprego e acompanhamento foram inventados; não se deve inferir qualquer trajetória de uma pessoa real a partir deles.

## Conteúdo

A base `oris-es.sqlite` possui **21 pessoas egressas fictícias, 21 profissionais fictícios e 231 registros** em dez tabelas. São sete cópias dos cenários de `04-implementacoes/exemplos/csv/`, preservando as datas e os casos de fronteira. Não se trata de amostra estatística de servidores ou egressos. As pessoas usam IDs `pessoa-ficticia-0001` a `pessoa-ficticia-0021`; as saídas usam códigos neutros de `saida-0001` a `saida-0028`. Disponibilizações, participações, inserções e acompanhamentos também usam o tipo seguido de um número, como `participacao-0001` e `insercao-0001`. Esses códigos não contêm nomes de personagens. Os demais IDs identificam instituições, ofertas e funções profissionais com os prefixos de grupo `g01-` a `g07-`, como `g01-empresa` e `g01-advogado`.

Por exemplo, as duas saídas de `pessoa-ficticia-0001`, cujo primeiro nome é Erenilson, são `saida-0001` (29/02/2024) e `saida-0002` (01/06/2025). O vínculo entre cada saída e a pessoa é definido pela coluna `saidas.pessoa` e pela relação `Pessoa.saiuEm` no RDF.

| Tabela | Registros | Conteúdo |
| --- | ---: | --- |
| pessoas | 21 | IDs sintéticos e primeiros nomes |
| ofertas_e_organizacoes | 28 | Instituições, empregadores, serviços e capacitações fictícios |
| profissionais | 21 | Profissionais fictícios dos acompanhamentos |
| saidas | 28 | Saídas que delimitam as janelas de consulta |
| disponibilizacoes | 21 | Serviços disponibilizados |
| participacoes | 35 | Participações, início, conclusão e fase |
| insercoes | 28 | Relações de trabalho |
| acompanhamentos | 7 | Acompanhamentos institucionais |
| vinculos | 21 | Vínculos dos profissionais |
| atuacoes | 21 | Atuações datadas nos acompanhamentos |

As tabelas mantêm os campos dos CSVs originais, com a coluna adicional `pessoas.primeiro_nome`. IDs são chaves primárias e referências são chaves estrangeiras; os valores são textuais, inclusive datas ISO. O cenário usa um empregador por inserção. O mapeamento conceitual permanece em `04-implementacoes/mapeamentos/csv_dominio.py`. Na importação, acrescentamos `rdfs:label` com o primeiro nome e a identificação de personagem fictício, além de `rdfs:comment` esclarecendo sua natureza. A ontologia conceitual permanece inalterada.

## Reproduzir e atualizar

Na raiz extraída da entrega, com Bash, Python 3, Java 21 e Fuseki instalado conforme as [instruções do protótipo](../02-documentacao/README.md):

```bash
python3 08-base/gerar.py
bash 08-base/executar.sh
```

O SQLite distribuído já está pronto; o primeiro comando o recria usando o vocabulário incluído, sem acessar o portal. O segundo prepara as dependências Python se necessário; `ORIS_VENV` seleciona o ambiente. `FUSEKI_HOME` seleciona a instalação Fuseki. `gerar.py --grupos N` permite aumentar a base, com três personagens por grupo; recusa quantidades insuficientes para usar todos os nomes.

No PowerShell, use `& $py 08-base/importar.py` com o ambiente Python do [guia de reprodução](../02-documentacao/README.md#reprodução-em-windows-e-versões-utilizadas). Use `& $py 08-base/gerar.py` caso precise recriar o SQLite.

Para ampliar a cobertura, exporte os CSVs do portal com os anos e situações desejados e mantenha-os fora do repositório. Também são aceitas páginas HTML salvas. Extraia novamente o vocabulário, descrevendo precisamente a cobertura efetivamente obtida:

```bash
python3 08-base/extrair_nomes.py /caminho/fora-do-repositorio/servidores.csv --cobertura 'Descrever aqui os anos, situações e páginas exportados, incluindo lacunas'
python3 08-base/gerar.py
bash 08-base/executar.sh
```

É possível passar vários arquivos ao extrator; ele combina os nomes distintos e substitui o vocabulário anterior. Para preservar a cobertura anterior, inclua também suas exportações na nova execução. O extrator exige a coluna `NOME`, não copia os arquivos originais e não declara automaticamente um histórico completo. Atualize os números e a cobertura desta documentação e dos checklists com os novos resultados antes de publicar.

Na importação, verificamos o SQLite, exportamos as dez tabelas para CSV temporário, convertemos os registros em RDF, validamos os dados com SHACL e gravamos `dados.ttl`. As cinco consultas em `consultas.rq` abrangem todos os 28 pares pessoa/saída. Carregamos a ontologia e os dados duas vezes, comparamos grafos e respostas com RDFLib, encerramos e reiniciamos o servidor no mesmo TDB2 e repetimos as comparações.

O TDB2 fica em `mestrado/base-ficticia-oris-es/<assinatura>` dentro da área de dados do usuário. O padrão é `~/.local/share` no Linux e `%LOCALAPPDATA%` no Windows. Quando configurada, `XDG_DATA_HOME` seleciona outra área. A assinatura deriva do conteúdo SQLite e da ontologia, de modo que uma base modificada usa outra pasta. O servidor usa uma porta local livre e é encerrado ao terminar. Não inclua os arquivos internos TDB2 no ZIP.

Para atualizar o pacote, o repositório de entrega e o GitHub Pages após a importação:

```bash
bash 04-implementacoes/publicacao/copiar-entrega.sh --publicar
```

O script confere os hashes do SQLite, do Turtle de instâncias e do vocabulário contra a importação registrada, além do inventário e dos resultados. Se os dados mudaram, exige nova importação antes de publicar. Alterar apenas a ontologia continua permitindo regenerar e publicar a documentação; a evidência da importação conserva o hash da versão que foi testada. Para exigir também uma importação da ontologia atual, execute `python3 05-validacao/testes/verificar_base.py --exigir-ontologia-atual`. Inclui o SQLite, o vocabulário, os códigos e as evidências na seleção de entrega. A publicação não acessa o portal de servidores.

## Resultado verificado

- 1.029 triplas de instâncias; 1.837 triplas com a ontologia.
- SHACL conforme; duas cargas equivalentes, sem duplicação.
- Reinício real preservou o grafo e as cinco respostas.
- CQ01: 14 linhas; CQ02: 49; CQ03: 7; CQ04: 7; CQ05: 21.

[inventario.json](inventario.json) registra as tabelas; [importacao.json](importacao.json) registra execução, hashes e verificações. [resultados/](resultados/) contém CSVs e JSON das consultas. [validacao-shacl.txt](validacao-shacl.txt) registra a conformidade. Literais simples e `xsd:string` são normalizados apenas na comparação de grafos, conforme a equivalência RDF 1.1.
