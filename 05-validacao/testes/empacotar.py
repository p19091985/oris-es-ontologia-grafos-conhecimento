"""Monta a entrega a partir da raiz ou verifica os arquivos de um ZIP existente."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED


RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / '04-implementacoes/publicacao'))
from normalizar_metadados import normalizar_entrega, normalizador_para, entrada_zip
PASTAS = (
    "01-ontologia", "02-documentacao", "03-consultas", "04-implementacoes",
    "05-validacao", "06-apresentacao", "07-relatorio", "08-base",
)
MANIFESTO = "05-validacao/evidencias/manifesto-sha256.json"
PACOTE = RAIZ / "ORIS-ES-Entrega.zip"
LISTA = RAIZ / "04-implementacoes/publicacao/arquivos-entrega.txt"
SOMENTE_LOCAIS = {
    "06-apresentacao/Apresentacao-ORIS-ES.pptx",
    "04-implementacoes/publicacao/copiar-entrega.ps1",
    "04-implementacoes/publicacao/copiar-entrega.sh",
    "04-implementacoes/publicacao/copiar_entrega.py",
    "04-implementacoes/publicacao/publicar.py",
    "05-validacao/testes/testar_copia_entrega.py",
    "05-validacao/testes/testar_fluxo_publicacao.py",

    "02-documentacao/checklist-entrega.html",
    "05-validacao/evidencias/verificacao-pdf.json",
    "05-validacao/evidencias/historico/verificacao-pdf-antes-renomeacao.json",
    "05-validacao/evidencias/historico/verificacao-pdf-pre-apresentacao.json",
    "06-apresentacao/Guia-de-apresentacao-ORIS-ES.pdf",
    "06-apresentacao/README.md",
    "06-apresentacao/notas-apresentacao.md",
    "06-apresentacao/roteiro.md",
}
OBRIGATORIOS = {
    "07-relatorio/relatorio.docx", "08-base/oris-es.sqlite", "08-base/importacao.json",
    "08-base/gerar.py", "08-base/importar.py", "08-base/executar.sh",
    "08-base/primeiros-nomes.json", "08-base/extrair_nomes.py",
    "05-validacao/testes/verificar_base.py",
    "04-implementacoes/publicacao/github-pages.yml", "04-implementacoes/publicacao/paginas.py",
    "04-implementacoes/publicacao/renderizar.py", "04-implementacoes/publicacao/requirements.txt",
    "05-validacao/testes/verificar_publicacao.py",
    "04-implementacoes/publicacao/normalizar_metadados.py",
    "01-ontologia/gufo/oris_es.ttl", "01-ontologia/gufo/demonstracao.owl",
    "02-documentacao/documentacao.html", "02-documentacao/publicacao.md",
    "02-documentacao/proposta-06-11.pdf",
    "04-implementacoes/publicacao/w3id/.htaccess",
    "04-implementacoes/publicacao/w3id/README.md",
    "05-validacao/evidencias/publicacao.json",

    "04-implementacoes/publicacao/arquivos-entrega.txt",
    "04-implementacoes/prototipo/ambiente.py", "04-implementacoes/prototipo/fuseki.py",
    "06-apresentacao/Apresentacao-ORIS-ES.pdf",
    "04-implementacoes/prototipo/servidor.sh", "05-validacao/resultados/fuseki/persistencia.json",
    "04-implementacoes/neo4j/consultas.cypher", "05-validacao/resultados/neo4j/verificacoes.json",
    "04-implementacoes/gephi/oris-es.gephi", "04-implementacoes/gephi/oris-es.gexf",
    "04-implementacoes/gephi/oris-es-layout.gexf", "04-implementacoes/gephi/oris-es.svg",
    "04-implementacoes/gephi/toolkit.py", "04-implementacoes/gephi/OrisGephi.java",
    "05-validacao/resultados/gephi/verificacoes.json",
    "04-implementacoes/prototipo/avaliar.py", "04-implementacoes/prototipo/colecao.py",
    "04-implementacoes/prototipo/consultar.py", "04-implementacoes/prototipo/requirements.txt",
    "07-relatorio/relatorio.pdf", "01-ontologia/oris_es.tonto", "01-ontologia/oris_es.ttl",
    "01-ontologia/oris_es.owl", "02-documentacao/README.md",
    "02-documentacao/documentacao.md", "02-documentacao/referencias.bib",
    "03-consultas/consultas_sparql.rq", "03-consultas/questoes_competencia.md",
    "04-implementacoes/prototipo/executar.sh", "04-implementacoes/mapeamentos/construir.py",
    "04-implementacoes/exemplos/exemplos.ttl", "05-validacao/testes/testar_consultas.py",
    "05-validacao/resultados/direto/verificacoes.json", "05-validacao/evidencias/validacao-tonto.json",
}


def sha256(conteudo):
    return hashlib.sha256(conteudo).hexdigest()


def arquivos():
    """A entrega inclui apenas caminhos expressamente selecionados."""
    nomes = [n.strip() for n in LISTA.read_text(encoding="utf-8").splitlines()
             if n.strip() and not n.lstrip().startswith("#")]
    if len(nomes) != len(set(nomes)):
        raise ValueError("Caminhos repetidos na lista de entrega.")
    locais = (SOMENTE_LOCAIS & set(nomes)) | {n for n in nomes if Path(n).suffix.lower()=='.pptx'}
    if locais:
        raise ValueError("Arquivos de apoio somente locais na lista de entrega: " + ", ".join(sorted(locais)))
    for nome in nomes:
        partes = nome.split("/")
        if partes[0] not in PASTAS or any(p in ("", ".", "..") for p in partes) or "\\" in nome:
            raise ValueError(f"Caminho inválido na lista de entrega: {nome}")
        if nome == MANIFESTO:
            continue
        arquivo = RAIZ / nome
        if not arquivo.is_file() or any(p.is_symlink() for p in [arquivo, *arquivo.parents] if p != RAIZ):
            raise ValueError(f"Arquivo ausente ou link simbólico: {nome}")
    return sorted(set(nomes) - {MANIFESTO})


def verificar(pacote):
    with ZipFile(pacote) as zipfile:
        entradas = zipfile.infolist()
        nomes = {entrada.filename for entrada in entradas if not entrada.is_dir()}
        caminhos = {entrada.filename for entrada in entradas}
        locais = (SOMENTE_LOCAIS & nomes) | {n for n in nomes if Path(n).suffix.lower()=='.pptx'}
        if locais:
            raise ValueError("Arquivos de apoio somente locais no ZIP: " + ", ".join(sorted(locais)))
        faltam = OBRIGATORIOS - nomes
        if faltam:
            raise ValueError("Arquivos obrigatórios ausentes: " + ", ".join(sorted(faltam)))
        for nome in sorted(nomes):
            normalizador = normalizador_para(nome)
            if normalizador is None:
                continue
            dados = zipfile.read(nome)
            if normalizador(dados) != dados:
                raise ValueError(f'Metadados de exportação não normalizados: {nome}')
        if len(caminhos) != len(entradas):
            raise ValueError("Estrutura incompleta ou nomes de arquivos repetidos.")
        pastas_presentes = {nome.split("/")[0] for nome in caminhos}
        pastas_ausentes = set(PASTAS) - pastas_presentes
        if pastas_ausentes:
            raise ValueError("Pastas obrigatórias ausentes: " + ", ".join(sorted(pastas_ausentes)))
        for entrada in entradas:
            nome = entrada.filename
            caminho = nome[:-1] if entrada.is_dir() else nome
            partes = caminho.split("/")
            if partes[0] not in PASTAS or any(
                p in ("", ".", "..") for p in partes
            ) or "\\" in nome:
                raise ValueError(f"Caminho inválido no pacote: {nome}")
        hashes = json.loads(zipfile.read(MANIFESTO))
        if set(hashes) != nomes - {MANIFESTO}:
            raise ValueError("A lista de arquivos diverge do manifesto.")
        lista_no_zip = "04-implementacoes/publicacao/arquivos-entrega.txt"
        if lista_no_zip in nomes:
            selecionados = {n.strip() for n in zipfile.read(lista_no_zip).decode("utf-8").splitlines()
                            if n.strip() and not n.lstrip().startswith("#")}
            if selecionados != nomes:
                raise ValueError("O ZIP diverge da seleção aprovada de arquivos.")
        for nome, esperado in hashes.items():
            if sha256(zipfile.read(nome)) != esperado:
                raise ValueError(f"SHA-256 divergente: {nome}")
        return len(nomes)


def empacotar():
    nomes = arquivos()
    faltam = OBRIGATORIOS - set(nomes)
    if faltam:
        raise ValueError("Arquivos obrigatórios ausentes: " + ", ".join(sorted(faltam)))
    normalizar_entrega(RAIZ, nomes)
    hashes = {nome: sha256((RAIZ / nome).read_bytes()) for nome in nomes}
    manifesto = json.dumps(hashes, ensure_ascii=False, indent=2) + "\n"
    (RAIZ / MANIFESTO).write_text(manifesto, encoding="utf-8", newline="\n")
    with NamedTemporaryFile(dir=RAIZ, prefix=".oris-", suffix=".tmp", delete=False) as saida:
        temporario = Path(saida.name)
    try:
        with ZipFile(temporario, "w", compression=ZIP_DEFLATED) as zipfile:
            # Entradas explícitas preservam as pastas mesmo quando estão vazias.
            for pasta in PASTAS:
                zipfile.writestr(entrada_zip(pasta + "/", ZIP_DEFLATED), b"")
            for nome in sorted([*nomes, MANIFESTO]):
                zipfile.writestr(entrada_zip(nome, ZIP_DEFLATED), (RAIZ / nome).read_bytes())
        total = verificar(temporario)
        os.replace(temporario, PACOTE)
        return total
    finally:
        temporario.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", type=Path, metavar="ZIP")
    args = parser.parse_args()
    total = verificar(args.verificar) if args.verificar else empacotar()
    print(f"{total} arquivos no ZIP. Estrutura e manifesto SHA-256 conferidos.")
