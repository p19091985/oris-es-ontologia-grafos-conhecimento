"""Prepara uma cópia do Protégé 5.6.9 para as funções SPARQL usadas nas CQs."""

import argparse
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from ambiente import executavel_java


def comando_protege(instalacao, ontologia, *opcoes_java):
    jre = instalacao / 'jre'
    java = executavel_java(home=os.environ.get('PROTEGE_JAVA_HOME') or (jre if jre.is_dir() else None))
    jars = ('guava.jar', 'logback-classic.jar', 'logback-core.jar', 'slf4j-api.jar',
            'glassfish-corba-orb.jar', 'org.apache.felix.main.jar', 'maven-artifact.jar', 'protege-launcher.jar')
    classpath = os.pathsep.join(str(instalacao / 'bundles' / nome) for nome in jars)
    logback = 'logback-win.xml' if os.name == 'nt' else 'logback.xml'
    graficos = ['-Dsun.java2d.d3d=false', '-Dsun.java2d.opengl=false', '-Dsun.java2d.noddraw=true'] if os.name == 'nt' else []
    return [java, '-DentityExpansionLimit=100000000', f'-Dlogback.configurationFile=conf/{logback}',
            '-Dorg.protege.plugin.dir=plugins',
            '-Dfile.encoding=UTF-8', '-XX:CompileCommand=exclude,javax/swing/text/GlyphView,getBreakSpot',
            '--add-opens=java.desktop/sun.swing=ALL-UNNAMED', *graficos, '-cp', classpath, *opcoes_java,
            'org.protege.osgi.framework.Launcher', ontologia.as_uri()]


def preparar(origem, destino):
    biblioteca = Path("plugins/rdf-library-3.0.1.jar")
    funcoes = ("datetime.Day", "datetime.Month", "datetime.Year", "string.Substring",
               "string.Concat", "rdfterm.StrDt")
    servico = "META-INF/services/org.openrdf.query.algebra.evaluation.function.Function"
    if destino.exists() or origem == destino or origem in destino.parents:
        raise ValueError("Escolha uma nova pasta fora da instalação do Protégé.")
    if not (origem / "plugins/sparql-query-plugin-3.0.0.jar").is_file():
        raise ValueError("A instalação deve conter o plugin SPARQL Query 3.0.0.")
    with TemporaryDirectory(dir=destino.parent) as temp:
        copia = Path(temp) / "Protege"
        copytree(origem, copia, symlinks=True)
        with ZipFile(origem / biblioteca) as fonte, ZipFile(copia / biblioteca, "w", ZIP_DEFLATED) as saida:
            for item in fonte.infolist():
                dados = fonte.read(item)
                if item.filename == "META-INF/MANIFEST.MF":
                    if b"DynamicImport-Package:" in dados or servico in fonte.namelist():
                        raise ValueError("Use a distribuição original do RDF Library 3.0.1.")
                    dados = dados.replace(b"\r\n\r\n", b"\r\nDynamicImport-Package: com.google.common.*\r\n\r\n", 1)
                saida.writestr(item, dados)
            saida.writestr(servico, "".join("org.openrdf.query.algebra.evaluation.function." + f + "\n"
                                            for f in funcoes))
        copia.rename(destino)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    preparar(args.origem.resolve(), args.destino.resolve())
