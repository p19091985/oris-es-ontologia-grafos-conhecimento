"""Executa o Toolkit oficial com versão e SHA-256 fixados; cache fora da entrega."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

VERSAO = "0.11.4"
SHA256 = "2a2f8226230965120d9c6037c93a97b685d976366bc959aab33912cf47365afa"
URL = f"https://repo.maven.apache.org/maven2/org/gephi/gephi-toolkit/{VERSAO}/gephi-toolkit-{VERSAO}-all.jar"
PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent / 'prototipo'))
from ambiente import executavel_java


def legendar_svg(svg):
    """Acrescenta legenda sem alterar nós, arestas ou coordenadas do Toolkit."""
    from exportar import CORES
    ns = "http://www.w3.org/2000/svg"
    ET.register_namespace("", ns)
    doc = ET.parse(svg)
    raiz = doc.getroot()
    if raiz.find(f"{{{ns}}}g[@id='legenda']") is not None:
        return
    x, y, w, h = map(float, raiz.get("viewBox").split())
    raiz.set("viewBox", f"{x} {y} {w} {h+160}")
    raiz.set("height", str(h+160))
    grupo = ET.SubElement(raiz, f"{{{ns}}}g", id="legenda")
    for i, (nome, cor) in enumerate(CORES.items()):
        xx = x+55+(i%3)*(w-110)/3
        yy = y+h+32+(i//3)*44
        ET.SubElement(grupo, f"{{{ns}}}circle", cx=str(xx), cy=str(yy-6), r="9", fill="rgb"+str(cor))
        t = ET.SubElement(grupo, f"{{{ns}}}text", x=str(xx+20), y=str(yy), fill="#384563", **{"font-family":"sans-serif", "font-size":"24"})
        t.text = nome
    t = ET.SubElement(grupo, f"{{{ns}}}text", x=str(x+55), y=str(y+h+130), fill="#384563", **{"font-family":"sans-serif", "font-size":"22"})
    t.text = "40 indivíduos · 68 relações dirigidas · nomes das relações no projeto Gephi e no GEXF"
    doc.write(svg, encoding="utf-8", xml_declaration=True)


def executar(*argumentos):
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "mestrado-gephi"
    cache.mkdir(parents=True, exist_ok=True)
    jar = cache / f"gephi-toolkit-{VERSAO}-all.jar"
    if not jar.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            baixado = Path(tmp) / "toolkit.jar"
            with urllib.request.urlopen(URL, timeout=60) as src, baixado.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            if hashlib.sha256(baixado.read_bytes()).hexdigest() != SHA256:
                raise RuntimeError("Download do Gephi Toolkit com SHA-256 diferente do esperado")
            baixado.replace(jar)
    if hashlib.sha256(jar.read_bytes()).hexdigest() != SHA256:
        raise RuntimeError(f"Gephi Toolkit inválido: {jar}")
    with tempfile.TemporaryDirectory(prefix="oris-gephi-java-") as tmp:
        subprocess.run([executavel_java("javac"), "-encoding", "UTF-8", "--release", "17", "-cp", str(jar), "-d", tmp,
                        str(PASTA / "OrisGephi.java")], check=True)
        subprocess.run([executavel_java(), "--add-opens=java.base/java.net=ALL-UNNAMED",
                        "-Djava.awt.headless=true", "-Xmx1g", "-cp", str(jar) + os.pathsep + tmp,
                        "OrisGephi", *map(str, argumentos)], check=True, timeout=180)
    if argumentos[0] == "gerar":
        # O SVG do Toolkit limita o canvas aos nós; acrescenta espaço para os rótulos.
        svg = Path(argumentos[2]) / "oris-es.svg"
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        raiz = ET.parse(svg)
        x, y, w, h = map(float, raiz.getroot().get("viewBox").split())
        raiz.getroot().set("viewBox", f"{x-120} {y-120} {w+240} {h+240}")
        raiz.getroot().set("width", str(w+240))
        raiz.getroot().set("height", str(h+240))
        raiz.write(svg, encoding="utf-8", xml_declaration=True)
        legendar_svg(svg)


if __name__ == "__main__":
    from exportar import gerar
    gerar()
    executar("gerar", PASTA / "oris-es.gexf", PASTA, PASTA.parents[1] / "05-validacao/resultados/gephi")
    print(f"Projeto Gephi pronto: {PASTA / 'oris-es.gephi'}")
