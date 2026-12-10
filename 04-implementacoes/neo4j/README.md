# ORIS-ES no Neo4j

Esta implementação complementar projeta os exemplos da ORIS-ES em um property graph no **Neo4j Community 5.26.34**. Os mesmos dez CSVs usados pelo Fuseki produzem 141 triplas RDF e, após a projeção, **40 nós e 68 relações**. As cinco consultas Cypher retornam as mesmas colunas e valores dos resultados SPARQL: 2, 7, 1, 1 e 3 linhas.

A estratégia aprovada continua sendo Tonto e OWL direto. Neo4j acrescenta uma implementação executável e uma forma de explorar as instâncias. Gephi e Stardog não são necessários para reproduzir este complemento.

## Iniciar a demonstração

Requisitos: Docker Engine ou Docker Desktop em execução, Python 3 com `venv` e as bibliotecas do [protótipo](../prototipo/requirements.txt). O Docker fornece o Java compatível com o Neo4j. A primeira execução precisa de rede para baixar a imagem e instalar dependências; a base e as consultas funcionam localmente depois disso.

Em Linux ou WSL, execute na raiz extraída do ZIP:

```bash
bash 04-implementacoes/neo4j/executar.sh
```

O comando valida os CSVs com SHACL, inicia a instância dedicada, importa os exemplos e executa CQ04. Ele deixa a demonstração disponível em [Neo4j Browser](http://localhost:17474/browser/). Na conexão, use `bolt://localhost:17687` e escolha **No authentication**. As portas são vinculadas apenas a `127.0.0.1`; essa configuração destina-se aos exemplos fictícios nesta máquina.

No Windows com PowerShell, use o ambiente descrito no README geral. O script usa o Docker no PATH ou o Docker instalado no Ubuntu/WSL; `ORIS_DOCKER_WSL_DISTRO` permite selecionar outra distribuição:

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py 04-implementacoes/neo4j/servidor.py iniciar
& $py 04-implementacoes/neo4j/cliente.py importar
& $py 04-implementacoes/neo4j/cliente.py CQ04
```

O contêiner chama-se `oris-es-neo4j`, e o volume persistente é `oris-es-neo4j-dados`. O script verifica os rótulos de identificação antes de reutilizá-los. Não há configuração para iniciar automaticamente com o computador.

## Explorar o grafo

No Neo4j Browser, execute:

```cypher
MATCH (a:ORIS)-[r]->(b:ORIS)
RETURN a, r, b;
```

Para acompanhar o exemplo de Ana:

```cypher
MATCH caminho = (ana:ORIS {id: 'ana'})-[*1..2]-(n:ORIS)
RETURN caminho;
```

Execute separadamente os blocos CQ01 a CQ05 de [consultas.cypher](consultas.cypher), que já incluem os quatro pares de pessoa e saída de referência. [A documentação HTML](../../02-documentacao/documentacao.html#oris-consultas) também apresenta os códigos e os resultados. O cliente permite executar uma questão pelo terminal:

```bash
PY="${ORIS_VENV:-$HOME/.cache/mestrado-venv}/bin/python"
"$PY" 04-implementacoes/neo4j/cliente.py CQ05
```

## Mapeamento e limites

| RDF de origem | Representação no Neo4j |
| --- | --- |
| Indivíduo nomeado | Nó `ORIS`, com IRI completa em `iri`, identificador local em `id` e marcador `dataset`. |
| Classe da instância | Rótulo do nó. Também materializamos as superclasses ORIS-ES, os domínios e as imagens declarados em RDFS. |
| Propriedade entre indivíduos | Relação dirigida com o identificador qualificado da propriedade, preservando a classe de origem no nome. |
| Subpropriedade | Relações correspondentes às superpropriedades são materializadas; `inferida` distingue relações derivadas das explícitas. |
| Texto e data | Propriedade do nó; datas são valores `date` nativos. Textos multivalorados são listas. Datas multivaloradas são rejeitadas nesta projeção. |
| Relator, como atuação ou inserção laboral | Nó próprio, preservando suas datas e as ligações com todos os participantes. |

Criamos a projeção a partir dos dez CSVs, usando o mapeamento de domínio já empregado no Fuseki. O [grafo.json](grafo.json) permite inspecionar a projeção, e [importar.cypher](importar.cypher) contém uma carga legível que pode ser executada com `cypher-shell` em uma base dedicada. A importação substitui somente o conjunto marcado `ORIS {dataset: 'oris-es-exemplos'}`. Na execução Python, essa substituição e a carga formam uma única transação.

O Neo4j não executa os axiomas OWL nem as regras SHACL por si só nesta implementação. A validação SHACL ocorre antes da carga regular; calculamos o fechamento RDFS selecionado durante a preparação dos dados. A equivalência observada das respostas nos exemplos não demonstra equivalência lógica entre OWL e property graph. A modelagem Tonto e a ontologia OWL permanecem como referências.

## Reproduzir os testes

```bash
PY="${ORIS_VENV:-$HOME/.cache/mestrado-venv}/bin/python"
"$PY" 05-validacao/testes/testar_neo4j.py
```

O teste usa um contêiner exclusivo com porta aleatória local e o remove ao terminar. As 30 verificações abrangem a correspondência CSV/RDF, as cinco respostas completas, a recarga sem duplicação, o reinício real, o aniversário de uma saída em 29/02 e três variantes: conclusão somente pela subpropriedade específica, emprego formal por subclasse e acompanhamento sem atuação profissional. As variantes comparam Cypher com SPARQL calculado sobre o mesmo grafo alterado. Elas não substituem os exemplos da entrega.

Consulte [verificacoes.json](../../05-validacao/resultados/neo4j/verificacoes.json) para os resultados, a versão, o digest da imagem Docker e os hashes das entradas. Os [CSVs](../../05-validacao/resultados/neo4j/) conservam as respostas da execução de referência.

Para interromper ou reiniciar a demonstração, preservando o volume:

```bash
python3 04-implementacoes/neo4j/servidor.py parar
python3 04-implementacoes/neo4j/servidor.py iniciar
python3 04-implementacoes/neo4j/servidor.py status
```

A execução utiliza a [imagem Docker oficial do Neo4j](https://neo4j.com/docs/operations-manual/current/docker/introduction/), fixada por versão e digest. Essa distribuição isola o Java do banco das outras versões instaladas no computador.
