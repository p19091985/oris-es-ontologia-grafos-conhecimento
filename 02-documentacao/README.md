# ORIS-ES — entrega da dupla

Fabio da Silva Salvador e Patrik Lima Pereira · Ontologias e Grafos de Conhecimento · Ufes, 2026/2.

O [relatório em Word](../07-relatorio/relatorio.docx) e o [relatório em PDF](../07-relatorio/relatorio.pdf) apresentam o modelo Tonto e a implementação direta em OWL aprovados na proposta. Para examinar um exemplo, abra a [demonstração no Protégé](../01-ontologia/demonstracao.owl) ou execute CQ04 para Ana conforme o comando abaixo. A consulta retorna a capacitação concluída em 10/06/2024 e a inserção laboral iniciada em 01/07/2024.

A implementação complementar usa a base RDF **Fuseki/TDB2**. Ela permanece na entrega, acompanhada do **Neo4j** para consultas em property graph e do **Gephi** para exploração visual dos mesmos exemplos.

A [proposta de 06/11](proposta-06-11.pdf) registra o escopo inicial, os usos e usuários previstos, as questões de competência e as fontes em potencial. As [regras w3id e suas verificações](publicacao.md) também acompanham o ZIP.

## Conteúdo

| Local | O que consultar |
| --- | --- |
| [Ontologia](../01-ontologia/) | Fonte Tonto, quatro vistas, Turtle e RDF/XML da ontologia direta, SHACL, demonstração e catálogo para o Protégé. A [exportação gUFO](../01-ontologia/gufo/) tem demonstração e catálogo próprios. |
| [Documentação](documentacao.md) | Dicionários das 28 classes e 20 associações, [documentação HTML com diagramas, consultas e resultados](documentacao.html), [perdas semânticas da exportação](perda_de_semantica.md), [bibliografia](referencias.bib), [fonte CEUR](relatorio/relatorio.tex) e [diagramas](relatorio/diagramas/). |
| [Questões de competência](../03-consultas/questoes_competencia.md) | Enunciados, critérios, respostas e [coleção SPARQL](../03-consultas/consultas_sparql.rq) compartilhada pelos perfis e pelo servidor. |
| [Implementações](../04-implementacoes/) | Protótipo local e Fuseki, [mapeamentos](../04-implementacoes/mapeamentos/) e [exemplos fictícios em RDF e CSV](../04-implementacoes/exemplos/). |
| [Neo4j](../04-implementacoes/neo4j/README.md) | Property graph complementar: 40 nós, 68 relações, importação dos dez CSVs e cinco consultas Cypher verificadas. |
| [Gephi](../04-implementacoes/gephi/README.md) | Projeto nativo .gephi, GEXF e visualização SVG dos 40 nós e 68 arestas, com importação e reabertura verificadas. |
| [Apresentação](../06-apresentacao/) | [PDF dos slides](../06-apresentacao/Apresentacao-ORIS-ES.pdf). O PowerPoint editável permanece no projeto de trabalho e não integra a entrega. A realização do seminário ainda depende de comprovação. |
| [Relatório](../07-relatorio/) | PDF CEUR e única versão Word editável. |
| [Validação](../05-validacao/) | [Testes executáveis](../05-validacao/testes/), [resultados dos perfis e do servidor](../05-validacao/resultados/) e [evidências da entrega](../05-validacao/evidencias/). |

## Reproduzir os resultados

Extraia o ZIP e abra um terminal na raiz extraída, onde estão as pastas `01-ontologia/` a `08-base/`. Os exemplos usam Bash em Linux ou WSL, Python 3 com `venv` e Java 21. O primeiro comando prepara o ambiente em `~/.cache/mestrado-venv` se ele estiver ausente. A instalação inicial precisa de acesso ao índice de pacotes. As versões de RDFLib, pySHACL, Owlready2 e pyLODE constam em [requirements.txt](../04-implementacoes/prototipo/requirements.txt). A variável `ORIS_VENV` permite escolher outro ambiente. Uma `.venv` criada no Windows não é reutilizada no Linux; os scripts Bash usam o ambiente Linux indicado acima.

```bash
bash 04-implementacoes/prototipo/executar.sh
PY="${ORIS_VENV:-$HOME/.cache/mestrado-venv}/bin/python"
"$PY" 04-implementacoes/prototipo/consultar.py CQ04 --pessoa ana --saida saida-ana
"$PY" 04-implementacoes/prototipo/consultar.py CQ02 --perfil gufo --texto
```

A primeira execução verifica SHACL, as cinco consultas e a consistência estrutural com HermiT nos dois perfis. Cada perfil passa por 28 verificações de dados e respostas. Os resultados padrão de CQ01 a CQ05 têm 2, 7, 1, 1 e 3 linhas. O script que recebe `--texto` imprime um SELECT completo, incluindo os prefixos, para colar em um editor SPARQL. As consultas usam o grafo formado por ontologia e instâncias.

### Fuseki e TDB2

Instale Apache Jena Fuseki 6.3.0 e defina `FUSEKI_HOME` com o diretório que contém `fuseki-server`. O padrão usado no teste é `~/.local/share/mestrado/apache-jena-fuseki-6.3.0`. Para testar o servidor, execute o comando abaixo.

```bash
bash 04-implementacoes/prototipo/executar.sh --fuseki
```

O teste abre um servidor local em porta livre e usa um TDB2 temporário. Ele compara o mapeamento das dez tabelas CSV com as 141 triplas do exemplo Turtle, carrega a ontologia e os dados duas vezes e reinicia o servidor. O grafo completo conserva 949 triplas. A variante que retira a declaração genérica de conclusão de Ana conserva 948 e produz as mesmas cinco respostas.

Para explorar o protótipo interativamente, inicie `bash 04-implementacoes/prototipo/servidor.sh` em outro terminal. O endpoint padrão é `http://localhost:3340/oris`. O comando `"$PY" 04-implementacoes/prototipo/importar.py` substitui o grafo padrão desse dataset dedicado com os dados do exemplo. `ORIS_PORT`, `ORIS_BASE` e `ORIS_RUNTIME` configuram a porta e os diretórios do servidor.

### Neo4j

A implementação adicional em Neo4j Community 5.26.34 usa Docker e as dependências Python já declaradas. Para iniciar a base dedicada e carregar os exemplos, execute `bash 04-implementacoes/neo4j/executar.sh`. Abra `http://localhost:17474/browser/` e conecte a `bolt://localhost:17687`, sem autenticação. As portas estão limitadas à própria máquina.

No Windows, os scripts Python usam o Docker disponível no PATH. Se ele estiver instalado somente no Ubuntu/WSL, chamam esse cliente por `wsl.exe`; `ORIS_DOCKER_WSL_DISTRO` seleciona outra distribuição. Nesse caso, mantenha o Docker ativo no WSL. O teste também pode ser executado pelo PowerShell com `& $py 05-validacao/testes/testar_neo4j.py`.

Os [30 testes](../05-validacao/resultados/neo4j/verificacoes.json) verificam as cinco respostas contra SPARQL, a recarga, o reinício e casos de subclasse, subpropriedade e acompanhamento sem atuação. O [guia específico](../04-implementacoes/neo4j/README.md) descreve a projeção, as consultas, os limites semânticos e como interromper o servidor.

### Gephi

Abra [oris-es.gephi](../04-implementacoes/gephi/oris-es.gephi) no Gephi 0.11.4. O projeto já contém posições ForceAtlas2, cores e estatísticas. A [imagem SVG](../04-implementacoes/gephi/oris-es.svg) pode ser vista sem instalar o aplicativo. O [guia Gephi](../04-implementacoes/gephi/README.md) explica as colunas, os limites e a importação alternativa por GEXF.

Para regenerar, execute `"$PY" 04-implementacoes/gephi/toolkit.py` com JDK 17 ou superior disponível. O Toolkit oficial é baixado para o cache, com versão e hash fixados; a geração funciona sem janela gráfica. Execute `"$PY" 05-validacao/testes/testar_gephi.py` para reproduzir as nove verificações de importação, persistência e exportação. O grafo Gephi é estático, e as datas ficam como texto ISO; as consultas temporais continuam em SPARQL e Cypher.

## Modelo e arquivos editáveis

- **Protégé.** Abra `01-ontologia/demonstracao.owl` para o perfil direto ou `01-ontologia/gufo/demonstracao.owl` para o perfil exportado. Cada catálogo resolve as importações offline. Os perfis usam a mesma IRI de ontologia e devem ser abertos separadamente. `oris_es.ttl` e `oris_es.owl` no diretório principal são duas serializações do mesmo grafo.
- **Tonto.** Abra [oris-es.code-workspace](../01-ontologia/oris-es.code-workspace) no VS Code com as extensões Tonto e Tonto Visualizer. A extensão apresenta os diagnósticos do modelo no editor. Para exportar, use o comando **Tonto: Export to gUFO...** e mantenha o perfil exportado separado da ontologia direta, em `01-ontologia/gufo/`. O inventário conceitual e o registro da exportação acompanham a entrega.
- **OWL e exemplos.** `"$PY" 04-implementacoes/mapeamentos/construir.py` reconstrói a ontologia direta, os exemplos e as restrições a partir do inventário e das decisões de implementação documentadas no código. `"$PY" 04-implementacoes/prototipo/documentar.py` atualiza a documentação HTML e integra automaticamente quatro diagramas conceituais, três grafos de instâncias, as cinco consultas SPARQL/Cypher, suas tabelas de resultados e a visualização adicional do Gephi. As seções complementares são geradas de arquivos do projeto, preservando o dicionário pyLODE.
- **Relatório.** Com TeX Live, latexmk, BibTeX, os pacotes de idioma português e as dependências da classe CEURART, execute `python3 02-documentacao/relatorio/compilar.py`. O script lê o BibTeX, as figuras e a coleção SPARQL e grava `07-relatorio/relatorio.pdf`. Para regenerar as figuras, use `python3 02-documentacao/relatorio/gerar_diagramas.py` com Inkscape e Graphviz, incluindo o plugin de layout Neato (pacote `libgvplugin-neato-layout8` no Ubuntu utilizado). Na conversão, preservamos os SVGs e as posições das vistas e aplicamos fundos aos rótulos apenas nos PDFs derivados.
- **Pacote.** `python3 05-validacao/testes/empacotar.py` gera `ORIS-ES-Entrega.zip` na raiz. Para conferir um pacote recebido, execute `python3 05-validacao/testes/empacotar.py --verificar ORIS-ES-Entrega.zip` indicando o caminho do ZIP. O manifesto contém um SHA-256 por arquivo entregue, exceto o próprio manifesto.

## Alcance da avaliação

O e-mail de aprovação documenta a combinação das alternativas 1 e 2. Em 02/12/2026, os autores confirmaram que o professor examinou e homologou o desenho reduzido. O relatório identifica os documentos institucionais efetivamente utilizados e as escolhas do modelo. A avaliação utiliza dados sintéticos. O material para submissão é o ZIP único com as oito pastas da entrega. A revisão de 05/12/2026 completou os metadados da ontologia direta com `dcterms:modified` e `dcterms:bibliographicCitation`. A entrega pública está no GitHub Pages da conta p19091985; o estado verificado e as pendências de IRIs estão em [publicacao.md](publicacao.md). A conferência dos metadados e das serializações pode ser reproduzida com [verificar_representacoes.py](../05-validacao/testes/verificar_representacoes.py).

## Reprodução em Windows e versões utilizadas

No PowerShell, na raiz extraída do projeto, prepare o ambiente com Python 3.12. A pasta do projeto pode estar em qualquer unidade e conter espaços. Os scripts Python localizam a entrega a partir dos próprios arquivos. Use um ambiente virtual criado no sistema em que o Python será executado.

```powershell
py -3.12 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r 04-implementacoes/prototipo/requirements.txt
& $py -m pip check
& $py 05-validacao/testes/verificar_representacoes.py
foreach ($perfil in 'direto', 'gufo') {
    & $py 05-validacao/testes/testar_consultas.py --perfil $perfil
    & $py 05-validacao/testes/raciocinar.py --perfil $perfil
}
& $py 04-implementacoes/prototipo/consultar.py CQ04 --pessoa ana --saida saida-ana
```

Para apenas imprimir uma consulta, basta Python com sua biblioteca padrão. No Windows, use `py -3.12 04-implementacoes/prototipo/consultar.py CQ02 --texto`. Para consultar o RDF, instale RDFLib. Os testes SHACL também requerem pySHACL e inferência RDFS habilitada. Todas as validações SHACL dos dois perfis consideram as participações em um único estado de referência.

Os comandos Python abaixo funcionam nos dois sistemas. No PowerShell, use `& $py` no lugar de `python3` para chamar o ambiente virtual do exemplo anterior. O Fuseki usa o JDK 21 ou superior e `FUSEKI_HOME` aponta para a pasta que contém `fuseki-server.jar`. Para o Protégé, `PROTEGE_HOME` aponta para a distribuição extraída de cada sistema.

O inicializador de integração do Protégé desativa a aceleração Java2D no Windows, evitando a falha observada no driver NVIDIA deste computador. Essa configuração não altera a ontologia nem os resultados. Para iniciar uma cópia preparada pela linha de comando Python, use `comando_protege` de `04-implementacoes/prototipo/preparar_protege.py`; `PROTEGE_JAVA_HOME` permite selecionar outro Java.

```text
python3 05-validacao/testes/testar_fuseki.py
python3 08-base/importar.py
python3 05-validacao/testes/testar_gephi.py
python3 05-validacao/testes/testar_protege.py
```

Para iniciar o Fuseki interativamente no PowerShell, execute `& $py 04-implementacoes/prototipo/fuseki.py`. O `FUSEKI_HOME`, o `JAVA_HOME` e o `PROTEGE_HOME` devem usar caminhos visíveis ao sistema que executa o comando. No Windows, programas rodando no WSL usam os caminhos do Ubuntu. [Publicação no PowerShell e no Bash](publicacao.md)

| Etapa | Ambiente verificado |
| --- | --- |
| Consultas e SHACL | Python 3.14.4 no Ubuntu 26.04.1 LTS. Versões das bibliotecas em [requirements.txt](../04-implementacoes/prototipo/requirements.txt). |
| OWL e persistência | HermiT 1.3.8.1099 incluído no Owlready2 0.51. OpenJDK Temurin 26.0.1 e Fuseki 6.3.0. |
| Edição, visualização e demonstração | Node.js 22.22.1 e extensão Tonto 0.9.4 no Linux. Protégé 5.6.9 com o plugin SPARQL 3.0.0 e a biblioteca RDF 3.0.1 da instalação local testada. |
| Property graph | Neo4j Community 5.26.34 em imagem Docker oficial fixada por digest, com Java fornecido pela imagem. |
| Exploração de grafos | Gephi Toolkit 0.11.4 oficial, Temurin JDK 26.0.1; importação, layout, exportação e reabertura sem interface gráfica. |
| Relatório | TeX Live 2025 (Debian), pdfTeX 1.40.28 e latexmk 4.87 no Linux. |
| Diagramas | Tonto Visualizer 0.3.6 para as quatro vistas homologadas. Os grafos de instâncias preservam os exemplos; a figura de acompanhamento recebeu fundos nos rótulos para melhorar a leitura. |

O [registro atual do Protégé](../05-validacao/evidencias/protege-consultas.json) contém uma nova execução em 06/12/2026 sobre os arquivos finais, incluindo o SHA-256 atual do Turtle direto. Duas sessões independentes carregaram as demonstrações e executaram as dez consultas pela API OSGi do plugin SPARQL, com comparação de todas as linhas e colunas com os CSVs. O teste reproduzível está em `05-validacao/testes/testar_protege.py`; requer a instalação original, um JDK e uma sessão gráfica disponível. Trata-se de integração com o aplicativo real, sem inspeção visual ou automação de cliques. A distribuição Linux testada precisou expor o pacote Guava ao RDF Library e registrar as funções SPARQL de data e texto que ele já contém. O comando a seguir prepara uma cópia da instalação para reproduzir o teste na interface. Escolha uma pasta de destino nova.

```bash
python3 04-implementacoes/prototipo/preparar_protege.py \
  ~/.local/share/mestrado/Protege-5.6.9 ~/.local/share/mestrado/Protege-ORIS
~/.local/share/mestrado/Protege-ORIS/run.sh "$PWD/01-ontologia/demonstracao.owl"
```

Para o segundo perfil, encerre a primeira sessão e abra `01-ontologia/gufo/demonstracao.owl` com a mesma cópia do aplicativo. Os dois perfis usam a mesma IRI e possuem catálogos próprios.


## Entrega pública e evidências atuais

A revisão final reúne os resultados em [validacao-entrega.json](../05-validacao/evidencias/validacao-entrega.json). O [índice de evidências](../05-validacao/evidencias/README.md) descreve os registros de validação entregues. O Neo4j usa Docker como ambiente oficial da demonstração; a versão instalada do Desktop não é dependência. A GUI do Gephi continua sem inspeção visual; sua importação e reabertura foram verificadas pelo Toolkit. A documentação Pages foi aberta em Chromium headless, com navegação até um termo, e os quatro checklists internos passaram por testes de filtros, busca/limpeza disponíveis e impressão, sem erros JavaScript.

A publicação é feita na conta `p19091985`, no repositório `oris-es-ontologia-grafos-conhecimento`. O [script Bash](../04-implementacoes/publicacao/copiar-entrega.sh) monta uma cópia enxuta a partir do ZIP validado. O relatório permanece em `07-relatorio/`; os slides em `06-apresentacao/`.

O repositório contém as oito pastas **extraídas**, com o mesmo conteúdo do ZIP, e o próprio `ORIS-ES-Entrega.zip`. Para gerar outro pacote a partir dessas pastas, execute `python3 05-validacao/testes/empacotar.py`. A seleção de arquivos é definida em `04-implementacoes/publicacao/arquivos-entrega.txt`.

## Publicar a documentação

Execute `bash 04-implementacoes/publicacao/copiar-entrega.sh --publicar` na raiz do projeto para gerar pyLODE e publicar as distribuições GitHub Pages e w3id. O modo sem `--publicar` prepara apenas a cópia local. A resolução da IRI w3id depende de registro externo. Consulte [publicação e IRIs](publicacao.md) para os requisitos, os dois endereços e o fluxo de atualização.


## Base fictícia e versão Word

A pasta [08-base](../08-base/README.md) contém o SQLite fictício e a importação verificada em Fuseki/TDB2: 21 pessoas egressas fictícias, 231 registros, 1.029 triplas de instâncias e 1.837 triplas no total. Execute `bash 08-base/executar.sh` para reproduzir a carga, SHACL, consultas, recarga e reinício real. O vocabulário reúne 19 primeiros nomes extraídos de 20 linhas da primeira página de servidores da Câmara de Anchieta (2024, Ativo); a coleta é parcial devido ao bloqueio HTTP 403 das demais consultas. Os nomes são atribuídos a personagens independentes; nenhuma trajetória representa servidor real. A [origem e cobertura](../08-base/primeiros-nomes.json) estão documentadas. Isso comprova C03; O05 permanece dispensado.

O único Word é [07-relatorio/relatorio.docx](../07-relatorio/relatorio.docx), baseado no modelo CEUR de uma coluna e no conteúdo completo do relatório. [Instruções de reprodução](relatorio/word/README.md). O03 está atendido pela versão Word. O PDF foi movido para `07-relatorio/relatorio.pdf`. As oito pastas, inclusive a base e o Word, entram no ZIP e são copiadas pelo script de entrega.
