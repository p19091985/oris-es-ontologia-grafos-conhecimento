"""Regenera PDFs nativos sem alterar os SVGs e as vistas Tonto homologadas.

Requer Inkscape e Graphviz. O PDF recebe fundos explícitos nos rótulos,
pois nem todos os conversores preservam o paint-order dos SVGs nativos.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import xml.etree.ElementTree as ET

PASTA = Path(__file__).resolve().parent / "diagramas"
SVG = "http://www.w3.org/2000/svg"


def converter_svg(origem):
    arvore = ET.parse(origem)
    raiz = arvore.getroot()
    x0, y0, largura, altura = map(float, raiz.attrib["viewBox"].split())
    sx = largura / float(raiz.attrib["width"])
    sy = altura / float(raiz.attrib["height"])
    rotulos = []
    for pai in raiz.iter():
        for elemento in list(pai):
            if elemento.tag == f"{{{SVG}}}text" and elemento.get("paint-order") == "stroke":
                elemento.set("id", f"oris-rotulo-{len(rotulos)}")
                rotulos.append((pai, elemento))
    ET.register_namespace("", SVG)
    with TemporaryDirectory(prefix="oris-diagrama-") as pasta:
        temporario = Path(pasta) / origem.name
        arvore.write(temporario, encoding="utf-8", xml_declaration=True)
        consulta = subprocess.check_output(
            ["inkscape", str(temporario), "--query-all"], text=True
        )
        caixas = {}
        for linha in consulta.splitlines():
            identificador, *valores = linha.split(",")
            if identificador.startswith("oris-rotulo-"):
                caixas[identificador] = list(map(float, valores))
        for pai, texto in rotulos:
            x, y, w, h = caixas[texto.attrib["id"]]
            margem = 2
            fundo = ET.Element(f"{{{SVG}}}rect", {
                "x": str(x0 + x * sx - margem), "y": str(y0 + y * sy - margem),
                "width": str(w * sx + 2 * margem), "height": str(h * sy + 2 * margem),
                "style": "fill:#f7f6f2;stroke:none",
            })
            pai.insert(list(pai).index(texto), fundo)
            texto.set("style", "stroke:none")
            texto.attrib.pop("paint-order")
        arvore.write(temporario, encoding="utf-8", xml_declaration=True)
        subprocess.run([
            "inkscape", str(temporario), "--export-type=pdf",
            f"--export-filename={origem.with_suffix('.pdf')}",
        ], check=True)


if __name__ == "__main__":
    for origem in sorted(PASTA.glob("*.svg")):
        converter_svg(origem)
    for origem in sorted(PASTA.glob("*.dot")):
        for formato in ("pdf", "png"):
            subprocess.run([
                "dot", f"-T{formato}", str(origem),
                "-o", str(origem.with_suffix(f".{formato}")),
            ], check=True)
