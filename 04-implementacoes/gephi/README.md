# ORIS-ES no Gephi

A implementação complementar usa a base RDF **Fuseki/TDB2**. A entrega também oferece **Neo4j** para consultas Cypher e **Gephi 0.11.4** para explorar visualmente as instâncias. Os três recursos são mantidos; a estratégia aprovada continua sendo Tonto e OWL direto.

O Gephi recebe os mesmos dez CSVs, pela conversão CSV → RDF já usada no projeto e pela projeção compartilhada com o Neo4j. São **40 indivíduos e 68 arestas dirigidas**, incluindo relações de superpropriedades materializadas. Os relatores permanecem como nós. Os exemplos são fictícios.

## Abrir o projeto pronto

1. Extraia o ZIP de entrega.
2. No Gephi 0.11.4, use **File → Open** e selecione [oris-es.gephi](oris-es.gephi).
3. Em **Overview**, explore os nós e suas conexões. Em **Data Laboratory**, examine IRIs, classes, datas e propriedades das arestas. Em **Preview**, atualize a visualização se necessário.

O projeto já contém a disposição ForceAtlas2, cores e estatísticas. [oris-es.svg](oris-es.svg) permite ver o grafo no navegador sem instalar o Gephi. Os rótulos curtos são identificadores dos exemplos; a IRI completa continua em cada nó. Amplie a imagem para ler os identificadores.

As cores representam grupos visuais: azul = pessoas; roxo = organizações; verde = ofertas; laranja = eventos; vermelho = vínculos e participações. Esses grupos servem à apresentação e não acrescentam classes à ontologia. O tamanho representa o grau do nó. As propriedades das arestas estão nos dados, com rótulos ocultos na imagem para permitir a leitura.

Para importar novamente, abra [oris-es-layout.gexf](oris-es-layout.gexf) como grafo **dirigido**, em um novo workspace, mantendo arestas paralelas. Esse arquivo inclui posições e cores. [oris-es.gexf](oris-es.gexf) é a entrada reproduzível antes do layout. O campo `kind` diferencia propriedades distintas que ligam os mesmos indivíduos; não una essas arestas.

## Regenerar automaticamente

Requisitos: Python e bibliotecas de [requirements.txt](../prototipo/requirements.txt), além de **JDK 17 ou superior**, com `java` e `javac` no PATH ou em `JAVA_HOME`. A execução foi verificada com Temurin 26.0.1 em Linux. Não requer Docker nem janela gráfica. A primeira execução baixa o [Gephi Toolkit oficial](https://gephi.org/toolkit/) 0.11.4 do Maven Central (aproximadamente 84 MiB) e verifica seu SHA-256. O cache fica fora da entrega, em `~/.cache/mestrado-gephi` ou `XDG_CACHE_HOME/mestrado-gephi`.

Na raiz do projeto, com o ambiente Python preparado conforme o README geral:

```bash
PY="${ORIS_VENV:-$HOME/.cache/mestrado-venv}/bin/python"
"$PY" 04-implementacoes/gephi/toolkit.py
"$PY" 05-validacao/testes/testar_gephi.py
```

No PowerShell, após preparar `.venv`:

```powershell
& .\.venv\Scripts\python.exe 04-implementacoes/gephi/toolkit.py
& .\.venv\Scripts\python.exe 05-validacao/testes/testar_gephi.py
```

`exportar.py` valida os CSVs por SHACL e gera o GEXF. `OrisGephi.java` importa o arquivo, calcula graus e componentes, executa 1.500 passos de ForceAtlas2 com uma thread e semente 42, exporta SVG/GEXF e salva o projeto nativo. `toolkit.py` fixa a versão e o hash do Toolkit e compila o Java em diretório temporário. A opção `--add-opens` é limitada ao processo Java do Toolkit para compatibilidade com os serviços NetBeans; não altera o Java do sistema.

## Verificações e limites

As [nove verificações](../../05-validacao/resultados/gephi/verificacoes.json) comparam a projeção original com a importação real, a reabertura de projetos e a reimportação de GEXF, em processos Java separados. Incluem o arquivo entregue e uma regeneração temporária. Conferem todos os indivíduos, propriedades, datas, classes, relações dirigidas e paralelas, marcador `inferida`, graus e preservação de cores/posições do projeto. A imagem SVG contém os 40 rótulos, 68 setas e uma legenda de cores. Os nomes das propriedades ficam no projeto/GEXF, para evitar sobreposição na visão geral. O Gephi encontrou um componente fracamente conexo com 40 nós; isso descreve somente o conjunto fictício.

| Elemento de origem | Representação no Gephi |
| --- | --- |
| IRI do indivíduo | ID completo do nó e atributo `iri`; `id_local` e Label facilitam a leitura. |
| Classes ORIS-ES | Lista JSON no atributo `classes`, incluindo superclasses selecionadas. |
| Propriedade entre indivíduos | Aresta dirigida com `kind`, `propriedade` e `iri_propriedade`. |
| Relação materializada | Booleano `inferida`; declarações explícitas prevalecem. |
| Texto, datas e listas | Atributos; datas ISO como texto e listas como JSON. Títulos preservam os nomes qualificados, embora o Gephi normalize IDs internos das colunas. |
| Relator | Nó próprio, conservando seus participantes e atributos. |

O grafo do Gephi é **estático**: datas são atributos textuais e não uma linha do tempo dinâmica. Não executa SPARQL, Cypher, axiomas OWL ou SHACL dentro do Gephi. As consultas temporais continuam em RDF/Fuseki e Neo4j. Os graus contam também relações materializadas e propriedades paralelas; não medem relevância social ou efetividade das políticas.

A importação, o layout, a exportação e a reabertura foram executados pelo Toolkit 0.11.4, que usa os módulos do Gephi. A imagem exportada foi inspecionada visualmente. A interface gráfica do aplicativo não foi automatizada nesta sessão.
