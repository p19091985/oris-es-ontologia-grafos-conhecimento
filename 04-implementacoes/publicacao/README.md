# ORIS-ES

**Ontologia e grafo de conhecimento sobre o primeiro ano após a saída do sistema prisional**

Fabio da Silva Salvador e Patrik Lima Pereira · Ontologias e Grafos de Conhecimento · PPGI/Ufes · 2026/2

[Documentação online](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/) · [Relatório PDF](../../07-relatorio/relatorio.pdf) · [Relatório Word](../../07-relatorio/relatorio.docx) · [Slides PDF](../../06-apresentacao/Apresentacao-ORIS-ES.pdf) · [Entrega completa em ZIP](../../ORIS-ES-Entrega.zip)

## O que o projeto modela

A ORIS-ES descreve os programas e serviços disponibilizados a pessoas egressas, as capacitações iniciadas ou concluídas, as inserções laborais e o acompanhamento por instituições e profissionais. O modelo foi desenvolvido como trabalho acadêmico para explicitar o significado desses registros e permitir consultas sobre o primeiro ano após cada saída. [Proposta de 06/11](../../02-documentacao/proposta-06-11.pdf) · [Definições e fontes do domínio](../../02-documentacao/documentacao.md)

Cada saída abre uma janela própria de acompanhamento. As consultas incluem a data da saída e consideram como limite exclusivo o aniversário no ano seguinte. Para uma saída em 29 de fevereiro, o limite é 28 de fevereiro do ano seguinte. Assim, uma pessoa com duas saídas pode ter respostas diferentes para a mesma pergunta. [Critérios das questões de competência](../../03-consultas/questoes_competencia.md)

## Um exemplo do grafo

No cenário fictício, Ana concluiu um curso de informática em **10 de junho de 2024** e iniciou um trabalho em **1º de julho de 2024**. A consulta CQ04 encontra esse par de acontecimentos porque ambos pertencem ao primeiro ano da mesma saída e o trabalho começou depois da conclusão do curso. O resultado descreve a ordem dos registros. [Consulta da demonstração](../../06-apresentacao/cq04-demonstracao.rq) · [Resposta em CSV](../../05-validacao/resultados/direto/CQ04.csv)

<p align="center">
  <a href="../../02-documentacao/relatorio/diagramas/05-instancias-capacitacao.png"><img src="../../02-documentacao/relatorio/diagramas/05-instancias-capacitacao.png" width="780" alt="Grafo com a participação de Ana, os eventos de início e conclusão do curso e o vínculo de trabalho"></a>
</p>

## Questões de competência

Os cinco blocos SPARQL usam a ontologia e os dados de exemplo. Os CSVs abaixo registram as respostas do perfil OWL direto. [Coleção SPARQL](../../03-consultas/consultas_sparql.rq) · [Enunciados e critérios](../../03-consultas/questoes_competencia.md)

| Questão | Pergunta sobre o primeiro ano após a saída | Resultado |
| --- | --- | --- |
| CQ01 | Quais programas e serviços foram disponibilizados e por quais instituições? | [Serviços e instituições](../../05-validacao/resultados/direto/CQ01.csv) |
| CQ02 | Quais capacitações a pessoa iniciou ou concluiu? | [Inícios e conclusões](../../05-validacao/resultados/direto/CQ02.csv) |
| CQ03 | Quais pessoas obtiveram emprego formal? | [Inserções formais](../../05-validacao/resultados/direto/CQ03.csv) |
| CQ04 | Quais pessoas concluíram uma capacitação e depois começaram a trabalhar? | [Sequências de eventos](../../05-validacao/resultados/direto/CQ04.csv) |
| CQ05 | Quais instituições e profissionais participaram do acompanhamento? | [Atuações registradas](../../05-validacao/resultados/direto/CQ05.csv) |

## Como o projeto foi construído

| Componente | Papel no projeto | Arquivos |
| --- | --- | --- |
| Modelo conceitual em Tonto | Define as classes, associações e multiplicidades do domínio. | [Fonte Tonto](../../01-ontologia/oris_es.tonto) · [Vistas editáveis](../../01-ontologia/views/) · [Diagrama completo](../../02-documentacao/relatorio/diagramas/modelo-completo.pdf) |
| Implementação direta em OWL | Formaliza o modelo em RDF e permite consultar as instâncias com SPARQL. | [Turtle](../../01-ontologia/oris_es.ttl) · [RDF/XML](../../01-ontologia/oris_es.owl) · [Demonstração no Protégé](../../01-ontologia/demonstracao.owl) |
| Perfil gUFO | Oferece uma representação alternativa para comparação semântica e execução das mesmas questões. | [Perfil gUFO](../../01-ontologia/gufo/) · [Limites da exportação](../../02-documentacao/perda_de_semantica.md) |
| SHACL e HermiT | As formas SHACL verificam os dados de cada perfil. HermiT verifica a consistência estrutural das ontologias. | [Formas do perfil direto](../../01-ontologia/restricoes.ttl) · [Formas gUFO](../../01-ontologia/gufo/restricoes.ttl) · [Evidências](../../05-validacao/evidencias/README.md) |
| Fuseki com TDB2 | Armazena o grafo RDF e permite consultar o dataset por SPARQL. | [Protótipo](../../04-implementacoes/prototipo/) · [Resultados do servidor](../../05-validacao/resultados/fuseki/) |
| Neo4j e Gephi | O Neo4j oferece consultas Cypher sobre uma projeção dos exemplos. O Gephi permite explorar visualmente os nós e as relações. | [Guia Neo4j](../../04-implementacoes/neo4j/README.md) · [Guia Gephi](../../04-implementacoes/gephi/README.md) · [Visualização SVG](../../04-implementacoes/gephi/oris-es.svg) |

## Reproduzir uma consulta

Execute os comandos na raiz do repositório ou da entrega extraída. Para a consulta local, use Python 3 com `venv`. A instalação inicial das dependências requer acesso ao índice de pacotes.

### Windows com PowerShell

```powershell
py -3.12 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r 04-implementacoes/prototipo/requirements.txt
& $py -X utf8 04-implementacoes/prototipo/consultar.py CQ04 --pessoa ana --saida saida-ana
```

### Linux ou WSL com Bash

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r 04-implementacoes/prototipo/requirements.txt
.venv/bin/python 04-implementacoes/prototipo/consultar.py CQ04 --pessoa ana --saida saida-ana
```

A saída JSON deve conter uma linha com `conclusao` igual a `2024-06-10` e `inicioLaboral` igual a `2024-07-01`. Use `--perfil gufo` para repetir a consulta no outro perfil. Para copiar um SELECT completo com seus prefixos, execute o mesmo script com `CQ04 --texto`. Esse modo usa os pares pessoa/saída padrão da coleção.

### Executar a validação

Com Bash e Java 21 ou superior, o comando a seguir compara as representações RDF, executa as cinco consultas, aplica SHACL e verifica a consistência estrutural dos dois perfis. Os arquivos de saída são atualizados em `05-validacao/resultados/`.

```bash
bash 04-implementacoes/prototipo/executar.sh
```

O guia de reprodução inclui os comandos equivalentes em PowerShell e os pré-requisitos de Fuseki, Neo4j, Gephi e Protégé. [Guia de reprodução](../../02-documentacao/README.md) · [Testes e resultados](../../05-validacao/)

## Dados de exemplo e base SQLite

A demonstração usa um conjunto pequeno de cenários fictícios, disponível em dez tabelas CSV e em Turtle. A base SQLite amplia esses cenários para **21 pessoas egressas fictícias, 21 profissionais fictícios e 231 registros** em dez tabelas. Os primeiros nomes da base vêm de um vocabulário coletado parcialmente de uma fonte pública. Os personagens e os acontecimentos são fictícios. [Exemplos em CSV](../../04-implementacoes/exemplos/csv/) · [Exemplos em Turtle](../../04-implementacoes/exemplos/exemplos.ttl) · [Base SQLite e procedência](../../08-base/README.md)

Ao importar a base SQLite, criamos **1.029 triplas de instâncias**. A evidência registra validação SHACL, duas cargas equivalentes e a conferência das cinco respostas após o reinício do Fuseki/TDB2. [Banco SQLite](../../08-base/oris-es.sqlite) · [RDF de instâncias](../../08-base/dados.ttl) · [Evidência da importação](../../08-base/importacao.json) · [Respostas da base](../../08-base/resultados/)

## Estrutura do repositório

| Pasta | Conteúdo |
| --- | --- |
| [01-ontologia](../../01-ontologia/) | Modelo Tonto, arquivos OWL, perfis, catálogos do Protégé e formas SHACL. |
| [02-documentacao](../../02-documentacao/) | Guia técnico, dicionário da ontologia, proposta, bibliografia, diagramas e fonte LaTeX. |
| [03-consultas](../../03-consultas/) | Questões de competência e coleção SPARQL. |
| [04-implementacoes](../../04-implementacoes/) | Dados de exemplo, mapeamentos, protótipos e geração da documentação. |
| [05-validacao](../../05-validacao/) | Testes executáveis, respostas e evidências das verificações. |
| [06-apresentacao](../../06-apresentacao/) | [Slides em PDF](../../06-apresentacao/Apresentacao-ORIS-ES.pdf) e consultas da demonstração. O PowerPoint editável permanece no projeto de trabalho. |
| [07-relatorio](../../07-relatorio/) | Relatório acadêmico no modelo CEUR, em PDF e Word. |
| [08-base](../../08-base/) | Base SQLite, vocabulário, scripts de importação e resultados SPARQL. |

## Publicação e identificadores

Criamos a documentação online com pyLODE a partir do Turtle. Para executar as consultas e abrir a demonstração deste repositório, use os arquivos originais, com o namespace `https://w3id.org/oris-es#`. A distribuição do GitHub Pages usa IRIs próprias, mantendo os axiomas sob essa troca de identificadores. A resolução pública do endereço w3id depende da ativação do registro externo. [Detalhes da publicação e das IRIs](../../02-documentacao/publicacao.md)

| Distribuição | Acesso |
| --- | --- |
| Original, com IRIs w3id | [Turtle original](../../01-ontologia/oris_es.ttl) · [RDF/XML original](../../01-ontologia/oris_es.owl) · [Documentação integrada](../../02-documentacao/documentacao.html) |
| GitHub Pages | [Documentação pyLODE](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/) · [Turtle](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/oris_es.ttl) · [RDF/XML](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/oris_es.owl) · [Materiais da entrega](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/entrega.html) |

O workflow **Publicar ontologia** gera a documentação, verifica os artefatos e publica no GitHub Pages quando a `main` recebe um push ou quando o workflow é executado manualmente. As instruções para atualizar o conteúdo a partir do projeto de trabalho estão no guia de publicação. [Workflow do GitHub Actions](../../.github/workflows/publicar.yml) · [Guia de publicação](../../02-documentacao/publicacao.md#atualização-e-deploy)

## Autoria, citação e licença

> Salvador, Fabio da Silva e Pereira, Patrik Lima. *ORIS-ES: ontologia de referência em Tonto e implementação direta em OWL*. Universidade Federal do Espírito Santo, 2026. Versão da ontologia `1.1.0-direta`.

A ontologia e a documentação são distribuídas sob a licença **CC BY 4.0**. O template CEURART e o gUFO conservam suas respectivas licenças e atribuições. [Licença](../../02-documentacao/LICENSE) · [Referências bibliográficas](../../02-documentacao/referencias.bib)
