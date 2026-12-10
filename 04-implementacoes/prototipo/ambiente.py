"""Localiza as ferramentas e os dados da ORIS-ES no sistema em execução."""

import os
from pathlib import Path
import shutil


def dados_usuario():
    dados = os.environ.get('XDG_DATA_HOME')
    if not dados:
        if os.name == 'nt':
            dados = os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData/Local'
        else:
            dados = Path.home() / '.local/share'
    return Path(dados).expanduser() / 'mestrado'


def executavel_java(nome='java', home=None):
    home = home or os.environ.get('JAVA_HOME')
    if home:
        sufixo = '.exe' if os.name == 'nt' else ''
        caminho = Path(home).expanduser() / 'bin' / (nome + sufixo)
        if caminho.is_file():
            return str(caminho.resolve())
    caminho = shutil.which(nome)
    if caminho:
        return caminho
    raise FileNotFoundError(f'Configure JAVA_HOME ou coloque {nome} no PATH.')
