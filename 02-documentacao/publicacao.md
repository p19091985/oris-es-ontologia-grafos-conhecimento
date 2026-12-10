# Publicação e IRIs da ORIS-ES

## Duas distribuições da mesma fonte

A documentação inicial do [GitHub Pages](https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/) é gerada pelo **pyLODE 3.6.1 a partir do próprio Turtle**, com metadados, classes, propriedades e downloads, no formato de documentação exemplificado pelo [catálogo de Allan Costa](https://allancosta.github.io/catalogo-metadados/).

| Distribuição | IRI da ontologia | Namespace | RDF |
| --- | --- | --- | --- |
| GitHub Pages | `https://p19091985.github.io/oris-es-ontologia-grafos-conhecimento/` | a mesma IRI seguida de `#` | `oris_es.ttl` e `oris_es.owl` na raiz do site |
| w3id | `https://w3id.org/oris-es` | `https://w3id.org/oris-es#` | `01-ontologia/oris_es.ttl` e `01-ontologia/oris_es.owl` |

O arquivo de trabalho é `01-ontologia/oris_es.ttl`, com as IRIs w3id. `04-implementacoes/publicacao/paginas.py` deriva a distribuição Pages: substitui as IRIs da ontologia, da versão e dos termos e atualiza a citação e o namespace VANN. A verificação reverte essa renomeação e exige grafos isomorfos, além de conferir a igualdade entre Turtle e RDF/XML. As duas distribuições têm os mesmos axiomas sob renomeação, mas usam identificadores diferentes; não devem ser misturadas como se os termos fossem IRIs idênticas. As consultas, o Protégé e as implementações existentes usam a distribuição w3id.

A IRI Pages retorna o HTML, e `#NomeDoTermo` abre a respectiva definição. Os links alternativos no HTML levam às representações RDF. GitHub Pages hospeda arquivos estáticos e não executa regras Apache de negociação de conteúdo. Clientes RDF devem usar os downloads `.ttl` ou `.owl`.

O nome do Turtle versionado deriva de `owl:versionInfo`; o documento Pages o usa como `owl:versionIRI`. Esse arquivo acompanha a versão corrente. Ao publicar uma nova versão, incremente os metadados no Turtle; o histórico Git conserva as entregas anteriores. `publicacao-pages.json` registra os hashes da fonte e do Turtle derivado, e o HTML contém o hash do Turtle que foi usado pelo pyLODE.

## Atualização e deploy

```bash
# Gera e verifica a documentação e copia a entrega para o clone irmão.
bash 04-implementacoes/publicacao/copiar-entrega.sh

# Também faz commit/push, configura GitHub Pages e acompanha o deploy.
bash 04-implementacoes/publicacao/copiar-entrega.sh --publicar
```

No Windows, use o PowerShell na raiz do projeto.

```powershell
# Gera, verifica e copia para o clone irmão.
.\04-implementacoes\publicacao\copiar-entrega.ps1

# Também faz commit, push e acompanha o deploy.
.\04-implementacoes\publicacao\copiar-entrega.ps1 -Publicar
```

Para indicar outro destino no PowerShell, use `-Destino '../outro-clone'`. No Bash, informe o caminho como argumento. Ambos usam Python 3 com `venv` e instalam as dependências no cache do usuário. Para usar um ambiente existente, defina `ORIS_PYTHON`. A publicação requer Git e GitHub CLI autenticados, acesso ao repositório público e permissão para enviar workflows. O clone de destino deve estar limpo e no branch `main`. Reconcilie com a origem as modificações externas nos arquivos gerenciados.

O script primeiro confere a base fictícia e suas evidências com `verificar_base.py`. Alterações nos dados exigem nova importação; alterações apenas no Turtle da ontologia continuam permitindo publicar a documentação, mantendo explícita a versão testada na evidência anterior. Depois executa `documentar.py`, que regenera a documentação integrada w3id e verifica seus links. Depois refaz o ZIP e prepara a raiz do site com a documentação pyLODE da distribuição Pages. `entrega.html` conserva a navegação para relatório, apresentação e evidências. O README do repositório apresenta um link destacado para a documentação; o GitHub exibe READMEs na interface do repositório, enquanto o HTML é servido no endereço `github.io`.

O template `04-implementacoes/publicacao/github-pages.yml` é copiado para `.github/workflows/publicar.yml` no destino. A cada push em `main`, ou execução manual na aba Actions, ele instala pyLODE, regenera as duas documentações, valida os RDFs e publica o artefato. A origem de publicação é **Settings → Pages → Source → GitHub Actions**, seguindo o [workflow oficial do GitHub Pages](https://docs.github.com/pt/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). O modo `--publicar` configura essa opção pela API e acompanha uma execução nova, sem confundi-la com um deploy anterior do mesmo commit.

Para atualizar o texto das definições, edite o Turtle e execute o script. Se usar o script `04-implementacoes/mapeamentos/construir.py`, altere-o antes de reconstruir o Turtle. Não edite os HTMLs gerados. Mudanças diretamente no repositório de entrega também disparam o workflow, mas precisam voltar ao projeto de trabalho antes da próxima cópia local.

Os comandos de cópia e publicação (copiar-entrega.ps1, copiar-entrega.sh, copiar_entrega.py e publicar.py) e seus testes ficam apenas no projeto Mestrado. Execute os comandos desta seção a partir desse projeto.

As oito pastas do destino continuam idênticas às do ZIP e ao manifesto SHA-256. Os arquivos da raiz do site e o workflow ficam fora do ZIP acadêmico; as fontes da documentação e o workflow estão incluídos no pacote. Os comandos de deploy local pertencem ao projeto de trabalho.

## Demonstração local da IRI e do prefixo

A entrega adota a demonstração em Apache local, conforme a decisão de 10/12/2026. O identificador local é http://127.0.0.1:8087/oris-es e o registro local do prefixo está em http://127.0.0.1:8087/prefix/oris. A negociação de conteúdo oferece HTML, Turtle e RDF/XML. Os testes locais foram registrados em 10/12/2026 no projeto de trabalho.

A ativação pública em w3id.org e o registro externo do prefixo ficam fora do escopo desta entrega local. O namespace canônico https://w3id.org/oris-es# identifica os termos RDF. Os comandos e as evidências do servidor local ficam em comandos/publicacao-local/ no Mestrado.

## Situação do registro externo

O endereço `https://w3id.org/oris-es` retornou HTTP 404 na conferência de 06/12/2026. A distribuição original é acessível pelos arquivos hospedados no Pages; a resolução da IRI w3id continua dependendo da aprovação e implantação do registro pelo serviço externo. A publicação no GitHub Pages não ativa esse registro.

As regras em `04-implementacoes/publicacao/w3id/.htaccess` agora preparam HTTP 303 para o HTML da distribuição w3id quando o acesso é por navegador ou padrão. Pedidos explícitos `Accept: text/turtle` recebem o Turtle original; `Accept: application/rdf+xml`, sem HTML, recebe o RDF/XML original. O fragmento `#` não é enviado ao servidor HTTP e é conservado pelo navegador no redirecionamento.

A versão w3id `1.1.0-direta` conserva seu redirecionamento HTTP 302 para o Turtle na revisão fixa `d0fd4f67443f22a31ef9fb4177a7d6f69dbbc856`. Para solicitar o identificador, somente `.htaccess` e `README.md` devem ser enviados para `ids/oris-es/` no repositório `perma-id/w3id.org`. Preparar esses arquivos não equivale a enviar ou aprovar o registro.

A evidência `05-validacao/evidencias/publicacao.json` descreve a auditoria anterior, de 05/12/2026, quando Pages publicava a raiz de `main` e o redirecionamento preparado apontava apenas para Turtle. Ela é histórica e não comprova os novos redirecionamentos nem este deploy. O teste atual é `05-validacao/testes/verificar_publicacao.py DESTINO`; a execução do workflow fica registrada na aba Actions.

O registro externo do prefixo continua sem execução, seguindo o escopo local adotado. LOV foi dispensado pelo enunciado. A resolução pública global permanece uma possibilidade futura. A submissão no Classroom, a apresentação no seminário e a validação com especialistas de domínio dependem de realização e confirmação próprias.
