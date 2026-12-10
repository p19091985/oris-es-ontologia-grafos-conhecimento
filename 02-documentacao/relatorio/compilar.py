"""Compila o PDF CEUR em um diretório temporário e salva o resultado em 07-relatorio/."""

from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def compilar():
    fonte = Path(__file__).resolve().parent
    raiz = fonte.parents[1]
    with TemporaryDirectory(prefix="oris-relatorio-") as pasta:
        trabalho = Path(pasta)
        tex = trabalho / "02-documentacao/relatorio"
        tex.mkdir(parents=True)
        for nome in ("ceurart.cls", "cc-by.pdf", "relatorio.tex", "relatorio.xmpdata"):
            shutil.copy2(fonte / nome, tex / nome)
        shutil.copytree(fonte / "diagramas", tex / "diagramas")
        shutil.copy2(fonte.parent / "referencias.bib", tex.parent)
        consultas = trabalho / "03-consultas"
        consultas.mkdir()
        shutil.copy2(raiz / "03-consultas/consultas_sparql.rq", consultas)
        subprocess.run(
            ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "relatorio.tex"],
            cwd=tex, check=True
        )
        destino = raiz / "07-relatorio"
        destino.mkdir(exist_ok=True)
        shutil.copy2(tex / "relatorio.pdf", destino / "relatorio.pdf")


if __name__ == "__main__":
    compilar()
