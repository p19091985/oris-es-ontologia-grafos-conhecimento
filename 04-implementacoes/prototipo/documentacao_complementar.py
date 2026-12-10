"""Acrescenta diagramas, consultas e resultados reais ao HTML do pyLODE."""

from pathlib import Path
from html import escape
import csv
import json
import re
from colecao import texto_consulta

BASE = Path(__file__).resolve().parents[2]

ESTILO = """
body {font-size:16px;line-height:1.55;padding:2rem 16rem 3rem 3rem}
#content {width:100%;max-width:1120px;margin:auto}
#toc {width:13rem;background:#f4f8fc;padding:1rem;font-size:.875rem;border-color:#cfdae5}
#toc h4 {margin:.8rem 0 .3rem} #pylode {display:none}
h1 {line-height:1.2} .oris-nav {display:flex;flex-wrap:wrap;gap:.5rem 1.3rem;margin:1.5rem 0}
.oris-section {margin:3rem 0;border-top:2px solid #005a9c;padding-top:1rem}
.oris-section h2 {margin-top:0} .oris-section h3 {line-height:1.4}
.oris-note {border-left:4px solid #005a9c;background:#f0f6fc;padding:1rem 1.3rem}
.oris-section figure {margin:2rem 0;padding:1rem;border:1px solid #cfdae5;border-radius:.4rem}
.oris-section img {display:block;max-width:100%;height:auto;margin:1rem auto}
.oris-section figcaption {font-size:1rem;color:#33465c}
.oris-links {display:flex;gap:1rem;flex-wrap:wrap}
.oris-table {overflow-x:auto;margin:1rem 0}
.oris-table table {border-collapse:collapse;width:100%;font-size:.875rem}
.oris-table th,.oris-table td {padding:.6rem;text-align:left;border-bottom:1px solid #d6e0e9;white-space:nowrap}
.oris-table th {background:#eaf1f8;color:#153e62}
.oris-table caption {text-align:left;font-size:1rem;font-weight:bold;padding:.5rem 0}
.oris-section pre {padding:1rem;background:#12263a;color:#f1f6fb;overflow:auto;font-size:.875rem;line-height:1.6;border-radius:.3rem}
.oris-section details {margin:1rem 0;border:1px solid #cfdae5;padding:.6rem 1rem}
.oris-section summary {cursor:pointer;font-weight:bold;color:#005a9c}
.oris-cq {padding-bottom:1.5rem;margin-bottom:2rem;border-bottom:1px solid #cfdae5}
.oris-section a:focus-visible,summary:focus-visible {outline:3px solid #2376bd;outline-offset:3px}
@media(max-width:900px){body{padding:1rem}#toc{position:static;width:auto;height:auto;max-height:24rem;margin-top:2rem}#content{width:100%}.entity{overflow:auto}.oris-section figure{padding:.5rem}}
@media print{body{padding:0}#toc,.oris-nav{display:none}.oris-section pre{white-space:pre-wrap;color:#000;background:#fff}.oris-table table{font-size:10pt}.oris-section figure{break-inside:avoid}}
"""


def figura(nome, titulo, descricao, formato):
    caminho = f"relatorio/diagramas/{nome}"
    return f'''<figure><h3>{escape(titulo)}</h3>
    <a href="{caminho}.{formato}" aria-label="Ampliar {escape(titulo, quote=True)}">
    <img src="{caminho}.{formato}" alt="{escape(descricao, quote=True)}" loading="lazy"></a>
    <figcaption>{escape(descricao)}</figcaption>
    <p class="oris-links"><a href="{caminho}.{formato}">Abrir imagem em tamanho original</a>
    <a href="{caminho}.pdf">Abrir PDF</a></p></figure>'''


def tabela(cq):
    path = BASE / f"05-validacao/resultados/direto/{cq}.csv"
    with path.open(encoding="utf-8", newline="") as f:
        linhas = list(csv.reader(f))
    def celula(v):
        curto = v.removeprefix("https://example.org/oris-es/dados/") or "—"
        return f'<td title="{escape(v, quote=True)}">{escape(curto)}</td>'
    return ('<div class="oris-table" tabindex="0" role="region" aria-label="Resultados de ' + cq + '">'
            '<table><caption>' + cq + f': {len(linhas)-1} resultado(s)</caption><thead><tr>'
            + ''.join('<th scope="col">'+escape(c)+'</th>' for c in linhas[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>'+''.join(celula(v) for v in row)+'</tr>' for row in linhas[1:])
            + '</tbody></table></div>')


def complementar(html):
    conceitos = [
        ('01-trabalho-servicos','Serviços e trabalho','Saída de referência, disponibilização de serviços e inserção laboral formal ou informal.'),
        ('02-capacitacao','Capacitação, eventos e fases','Oferta formativa, participação individual, eventos de início e conclusão e as quatro fases da participação.'),
        ('03-acompanhamento','Acompanhamento e profissionais','Distinção entre instituição, vínculo profissional e atuação datada no acompanhamento.'),
        ('modelo-completo','Modelo conceitual completo','Visão integrada das 28 classes, 20 associações e quatro conjuntos de generalização do modelo Tonto.'),
    ]
    instancias = [
        ('04-instancias-servico','Serviço disponibilizado a Ana','Exemplo fictício: a disponibilização de um serviço a Ana ocorre no dia da saída.'),
        ('05-instancias-capacitacao','Capacitação e emprego posterior','Ana conclui a capacitação em 10/06/2024 e inicia a inserção laboral em 01/07/2024.'),
        ('06-instancias-acompanhamento','Acompanhamento de Ana','A atuação da psicóloga integra o acompanhamento; contaCom é a relação material derivada desse caminho.'),
    ]
    texto = (BASE / '03-consultas/questoes_competencia.md').read_text(encoding="utf-8")
    questoes = re.findall(r'^## (CQ0[1-5]) — (.+)\n\n([^\n]+)', texto, flags=re.M)
    assert len(questoes) == 5
    cypher = re.split(r'^// (CQ0[1-5])$', (BASE / '04-implementacoes/neo4j/consultas.cypher').read_text(encoding="utf-8"), flags=re.M)
    cypher = dict(zip(cypher[1::2], cypher[2::2]))
    resultados = json.loads((BASE / '05-validacao/resultados/neo4j/verificacoes.json').read_text(encoding="utf-8"))
    secoes = '''<section class="oris-section" id="oris-diagramas"><h2>Diagramas conceituais</h2>
    <p>A proposta aprovada combina a ontologia de referência em Tonto e a implementação direta em OWL.
    As vistas abaixo preservam o modelo homologado. Clique em cada imagem para ampliá-la.</p>'''
    secoes += ''.join(figura(*f,'svg') for f in conceitos) + '</section>'
    secoes += '<section class="oris-section" id="oris-instancias"><h2>Exemplos de instanciação</h2><p>Todos os nomes e acontecimentos são fictícios. As datas são atributos dos eventos e dos vínculos.</p>'
    secoes += ''.join(figura(*f,'png') for f in instancias) + '</section>'
    secoes += '''<section class="oris-section" id="oris-consultas"><h2>Consultas e resultados</h2>
    <p class="oris-note">A janela inclui o dia da saída e exclui o aniversário seguinte. Para 29 de fevereiro,
    o limite é 28 de fevereiro do ano seguinte. CQ04 exige emprego estritamente posterior à conclusão;
    CQ05 considera períodos com fim inclusivo ou em aberto.</p>
    <p>Os resultados abaixo vêm dos CSVs de referência. O teste no Neo4j confirmou as mesmas colunas e valores
    em Cypher. As IRIs são abreviadas na tabela; os arquivos CSV conservam os valores completos.</p>'''
    for n,(cq,titulo,explicacao) in enumerate(questoes,1):
        explicacao = explicacao.split(' [Resultado')[0]
        secoes += f'<article class="oris-cq" id="oris-{cq}"><h3>{cq} · {escape(titulo)}</h3><p>{escape(explicacao)}</p>'
        secoes += tabela(cq)
        secoes += f'<details><summary>Consulta SPARQL completa · {cq}</summary><pre><code>{escape(texto_consulta(n))}</code></pre></details>'
        secoes += f'<details><summary>Consulta Cypher equivalente para estes exemplos · {cq}</summary><pre><code>{escape(cypher[cq].strip())}</code></pre></details>'
        secoes += f'<p class="oris-links"><a href="../05-validacao/resultados/direto/{cq}.csv">Resultado SPARQL em CSV</a><a href="../05-validacao/resultados/neo4j/{cq}.csv">Resultado Neo4j em CSV</a></p></article>'
    secoes += '</section>'
    secoes += '''<section class="oris-section" id="oris-fuseki"><h2>Implementação RDF em Fuseki/TDB2</h2>
    <p>A implementação complementar usa a base RDF <strong>Fuseki/TDB2</strong> e continua na entrega.
    Os dez CSVs produzem 141 triplas de instâncias; com a ontologia direta, a base contém 949 triplas.
    A recarga e o reinício preservaram o grafo e as cinco respostas SPARQL nos testes registrados.</p>
    <pre><code>bash 04-implementacoes/prototipo/executar.sh --fuseki</code></pre>
    <p class="oris-links"><a href="README.md">Instruções gerais e Fuseki</a>
    <a href="../05-validacao/resultados/fuseki/persistencia.json">Evidência de persistência RDF</a></p>
    <p>Neo4j acrescenta o property graph com consultas Cypher; Gephi acrescenta exploração visual.
    Os três recursos usam o mesmo conjunto fictício e conservam papéis distintos.</p></section>'''
    secoes += f'''<section class="oris-section" id="oris-neo4j"><h2>Implementação complementar em Neo4j</h2>
    <p>Os dez CSVs do domínio são validados em SHACL e projetados em <strong>{resultados['nos']} nós e {resultados['relacoes']} relações</strong>.
    Os indivíduos mantêm suas IRIs; os relatores permanecem como nós e as datas usam o tipo date do Neo4j.</p>
    <p>O teste executou {resultados['quantidade_testes']} verificações, incluindo as cinco questões, recarga e reinício real.
    Esta projeção materializa hierarquias RDFS selecionadas. Ela não substitui a ontologia OWL nem realiza inferência OWL completa.</p>
    <pre><code>bash 04-implementacoes/neo4j/executar.sh</code></pre>
    <p>Após iniciar a demonstração local, abra <a href="http://localhost:17474/browser/">Neo4j Browser</a>.
    Conexão: <code>bolt://localhost:17687</code>, sem autenticação, acessível somente nesta máquina.</p>
    <p class="oris-links"><a href="../04-implementacoes/neo4j/README.md">Instruções do Neo4j</a>
    <a href="../04-implementacoes/neo4j/importar.cypher">Importação Cypher</a>
    <a href="../04-implementacoes/neo4j/consultas.cypher">Cinco consultas Cypher</a>
    <a href="../05-validacao/resultados/neo4j/verificacoes.json">Evidências dos testes</a></p>
    </section>'''
    gephi = json.loads((BASE / '05-validacao/resultados/gephi/verificacoes.json').read_text(encoding="utf-8"))
    secoes += f'''<section class="oris-section" id="oris-gephi"><h2>Exploração complementar no Gephi</h2>
    <p>O projeto nativo do Gephi {gephi['gephi_toolkit']} contém <strong>{gephi['nos']} nós e {gephi['arestas']} arestas dirigidas</strong>.
    A projeção compartilha a conversão usada no Neo4j: mantém IRIs, classes, atributos e relatores como nós.
    As {gephi['quantidade_testes']} verificações incluem importação real, reabertura do projeto e reimportação do GEXF pelo Toolkit oficial.</p>
    <figure><a href="../04-implementacoes/gephi/oris-es.svg"><img src="../04-implementacoes/gephi/oris-es.svg"
    alt="Grafo dos 40 indivíduos fictícios da ORIS-ES, com 68 relações dirigidas, disposto com ForceAtlas2 no Gephi." loading="lazy"></a>
    <figcaption>Azul: pessoas; roxo: organizações; verde: ofertas; laranja: eventos; vermelho: vínculos e participações.
    O tamanho representa o grau. Clique para ampliar. Os nomes das propriedades estão nas arestas do projeto.</figcaption></figure>
    <p class="oris-links"><a href="../04-implementacoes/gephi/oris-es.gephi">Abrir projeto .gephi</a>
    <a href="../04-implementacoes/gephi/oris-es-layout.gexf">GEXF com posições e cores</a>
    <a href="../04-implementacoes/gephi/README.md">Instruções e mapeamento</a>
    <a href="../05-validacao/resultados/gephi/verificacoes.json">Verificações do Gephi</a></p>
    <p>Extraia o ZIP e abra o arquivo .gephi no aplicativo. Esta visualização é estática: datas são atributos ISO em texto.
    As consultas temporais continuam em SPARQL/Fuseki e Cypher/Neo4j. O Gephi não executa a semântica OWL.
    A imagem exportada foi inspecionada; a interface gráfica do aplicativo não foi automatizada.</p>
    <p>As definições e axiomas da ontologia direta aparecem a seguir, na documentação gerada pelo pyLODE.</p></section>'''
    links = [('oris-diagramas','Diagramas'),('oris-instancias','Instâncias'),('oris-consultas','Consultas e resultados'),('oris-fuseki','Fuseki/TDB2'),('oris-neo4j','Neo4j'),('oris-gephi','Gephi'),('classes','Dicionário OWL')]
    nav = '<nav class="oris-nav" aria-label="Conteúdo da documentação">' + ''.join(f'<a href="#{i}">{t}</a>' for i,t in links) + '</nav>'
    html = html.replace('<html>', '<html lang="pt-BR">', 1)
    html = html.replace('<head>', '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">', 1)
    html = html.replace('</head>', '<style>'+ESTILO+'</style></head>', 1)
    publicacao = '''<p>Documentação gerada com <strong>pyLODE</strong> a partir do próprio Turtle.</p>
    <nav class="oris-nav" aria-label="Publicação da ontologia">
    <a href="../01-ontologia/oris_es.ttl">Baixar Turtle</a>
    <a href="../01-ontologia/oris_es.owl">Baixar RDF/XML</a>
    <a href="../04-implementacoes/publicacao/index.html">Materiais da entrega</a>
    <a href="https://github.com/p19091985/oris-es-ontologia-grafos-conhecimento">Repositório</a></nav>'''
    html = html.replace('</h1>', '</h1>'+publicacao+nav, 1)
    marcador = '<div class="section" id="classes">'
    assert html.count(marcador) == 1
    html = html.replace(marcador, secoes+marcador, 1)
    html = html.replace('<h3>Table of Contents</h3>', '<h3>Nesta página</h3>' + nav, 1)
    return html
