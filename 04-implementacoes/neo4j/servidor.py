"""Administra somente contêineres ORIS-ES identificados por rótulo Docker."""

import argparse
import json
import os
import shutil
import subprocess
import time
from cliente import consultar

IMAGEM = "neo4j:5.26.34-community@sha256:0bf0ec1c55ca60ea3841fe33615921909b3dd355cd77c1f37ef121fb7192cc88"
NOME = "oris-es-neo4j"
MARCA = "org.oris-es.projeto"


def comando_docker():
    executavel = shutil.which('docker')
    if executavel:
        return [executavel]
    if os.name == 'nt' and shutil.which('wsl.exe'):
        return ['wsl.exe', '-d', os.environ.get('ORIS_DOCKER_WSL_DISTRO', 'Ubuntu'), '--', 'docker']
    raise FileNotFoundError('Docker não encontrado. Instale Docker ou, no Windows, configure o Docker no Ubuntu/WSL.')


def docker(*args):
    return subprocess.check_output([*comando_docker(), *args], text=True, encoding='utf-8').strip()


def examinar(nome):
    p = subprocess.run([*comando_docker(), "container", "inspect", nome], text=True, encoding='utf-8', capture_output=True)
    if p.returncode:
        if "No such" in p.stderr:
            return None
        raise RuntimeError(p.stderr)
    obj = json.loads(p.stdout)[0]
    if obj["Config"]["Labels"].get(MARCA) != "neo4j-demo":
        raise ValueError(f"O contêiner {nome} não pertence a esta demonstração.")
    return obj


def criar(nome=NOME, temporario=False):
    obj = examinar(nome)
    if obj is None:
        args = ["create", "--name", nome, "--label", MARCA + "=neo4j-demo",
                "--memory", "2g", "--env", "NEO4J_AUTH=none",
                "--env", "NEO4J_server_memory_heap_initial__size=256m",
                "--env", "NEO4J_server_memory_heap_max__size=512m",
                "--env", "NEO4J_server_memory_pagecache_size=128m"]
        if temporario:
            args += ["--publish", "127.0.0.1::7474"]
        else:
            volume = nome + "-dados"
            volumes = docker("volume", "ls", "--format", "{{.Name}}").splitlines()
            if volume in volumes:
                meta = json.loads(docker("volume", "inspect", volume))[0]
                if (meta.get("Labels") or {}).get(MARCA) != "neo4j-demo":
                    raise ValueError("Volume existente não pertence à demonstração.")
            else:
                docker("volume", "create", "--label", MARCA + "=neo4j-demo", volume)
            args += ["--publish", "127.0.0.1:17474:7474", "--publish", "127.0.0.1:17687:7687",
                     "--volume", volume + ":/data",
                     "--env", "NEO4J_server_bolt_advertised__address=localhost:17687"]
        docker(*args, IMAGEM)
    docker("start", nome)
    return aguardar(nome)


def aguardar(nome):
    obj = examinar(nome)
    porta = obj["NetworkSettings"]["Ports"]["7474/tcp"][0]["HostPort"]
    url = "http://127.0.0.1:" + porta
    limite = time.monotonic() + 120
    while time.monotonic() < limite:
        try:
            consultar("RETURN 1 AS pronto", url)
            return url
        except Exception:
            if not examinar(nome)["State"]["Running"]:
                raise RuntimeError("Neo4j encerrou: " + docker("logs", "--tail", "20", nome))
            time.sleep(1)
    raise TimeoutError("Neo4j não ficou pronto em 120 segundos.")


def reiniciar(nome=NOME):
    examinar(nome)
    docker("restart", nome)
    return aguardar(nome)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("iniciar", "parar", "reiniciar", "status"))
    args = parser.parse_args()
    if args.acao == "iniciar":
        print(criar())
    elif args.acao == "reiniciar":
        print(reiniciar())
    elif args.acao == "parar":
        if examinar(NOME):
            print(docker("stop", NOME))
    else:
        obj = examinar(NOME)
        print("Ausente" if obj is None else obj["State"]["Status"])
