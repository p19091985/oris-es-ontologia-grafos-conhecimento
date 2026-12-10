"""Inicia o Fuseki/TDB2 local pelo Java, no Windows ou no Linux."""

import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

from ambiente import dados_usuario, executavel_java


def iniciar(base, runtime, porta, log=None, *, area_fuseki=None):
    home = Path(os.environ.get('FUSEKI_HOME') or dados_usuario() / 'apache-jena-fuseki-6.3.0').expanduser().resolve()
    jar = home / 'fuseki-server.jar'
    if not jar.is_file():
        raise FileNotFoundError(f'Fuseki não encontrado em {home}. Defina FUSEKI_HOME com o diretório do fuseki-server.jar.')
    base = Path(base).expanduser().resolve()
    runtime = Path(runtime).expanduser().resolve()
    area_fuseki = Path(area_fuseki or runtime / 'run').expanduser().resolve()
    base.mkdir(parents=True, exist_ok=True)
    runtime.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, FUSEKI_HOME=str(home), FUSEKI_BASE=str(area_fuseki))
    classpath = os.pathsep.join(map(str, [jar, area_fuseki / 'extra' / '*']))
    log4j = home / 'log4j2.properties'
    opcoes_java = [f'-Dlog4j.configurationFile={log4j}'] if log4j.is_file() else []
    return subprocess.Popen(
        [os.environ.get('JAVA') or executavel_java(), '-Xmx4g', *opcoes_java,
         '-cp', classpath, 'org.apache.jena.fuseki.main.cmds.FusekiServerUICmd',
         '--localhost', '--tdb2', f'--loc={base}', '--update', f'--port={porta}', '/oris'],
        cwd=runtime, env=env, stdout=log, stderr=subprocess.STDOUT if log is not None else None,
    )


def iniciar_e_aguardar(base, runtime, porta, caminho_log):
    with caminho_log.open('ab') as log:
        processo = iniciar(base, runtime, porta, log)
    try:
        limite = time.monotonic() + 30
        while time.monotonic() < limite:
            if processo.poll() is not None:
                raise RuntimeError(f'Fuseki encerrou. Consulte {caminho_log}.')
            try:
                with urllib.request.urlopen(f'http://localhost:{porta}/oris/query?query=ASK%7B%7D', timeout=1):
                    return processo
            except OSError:
                time.sleep(.2)
        raise TimeoutError(f'Fuseki não iniciou em 30 segundos. Consulte {caminho_log}.')
    except BaseException:
        parar(processo)
        raise


def parar(processo):
    if processo.poll() is None:
        processo.terminate()
        try:
            processo.wait(timeout=30)
        except subprocess.TimeoutExpired:
            processo.kill()
            processo.wait()
            raise


if __name__ == '__main__':
    processo = iniciar(
        os.environ.get('ORIS_BASE') or dados_usuario() / 'base-oris-es',
        os.environ.get('ORIS_RUNTIME') or dados_usuario() / 'fuseki-runtime',
        int(os.environ.get('ORIS_PORT', '3340')),
        area_fuseki=os.environ.get('FUSEKI_BASE'),
    )
    try:
        sys.exit(processo.wait())
    except KeyboardInterrupt:
        parar(processo)
