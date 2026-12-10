"""Limpa metadados internos de documentos, imagens e arquivos de intercâmbio."""

import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NullObject

DATA_ZIP = (1980, 1, 1, 0, 0, 0)


def entrada_zip(nome, compressao=8):
    """Campos estruturais constantes, sem datas ou atributos do computador de origem."""
    info = ZipInfo(nome, DATA_ZIP)
    info.compress_type = compressao
    info.create_system = 0
    info.external_attr = 0x10 if nome.endswith('/') else 0x20
    return info


def normalizar_png(dados):
    """Remove chunks auxiliares sem recomprimir pixels, transparência ou animação."""
    if not dados.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Assinatura PNG inválida.')
    saida = bytearray(dados[:8])
    pos = 8
    manter = {b'IHDR', b'PLTE', b'IDAT', b'IEND', b'tRNS', b'acTL', b'fcTL', b'fdAT'}
    terminou = False
    while pos < len(dados):
        if pos + 12 > len(dados):
            raise ValueError('Chunk PNG incompleto.')
        tamanho = struct.unpack('>I', dados[pos:pos+4])[0]
        fim = pos + tamanho + 12
        tipo = dados[pos+4:pos+8]
        if fim > len(dados):
            raise ValueError('Comprimento PNG inválido.')
        if tipo in manter or not (tipo[0] & 32):
            saida.extend(dados[pos:fim])
        pos = fim
        if tipo == b'IEND':
            terminou = True
            break
    if not terminou:
        raise ValueError('PNG sem IEND.')
    return bytes(saida)


def normalizar_jpeg(dados):
    """Retira EXIF, XMP, comentários e perfis sem recomprimir os segmentos da imagem."""
    if not dados.startswith(b'\xff\xd8'):
        raise ValueError('Assinatura JPEG inválida.')
    saida = bytearray(dados[:2])
    pos = 2
    while pos < len(dados):
        inicio = pos
        if dados[pos] != 0xff:
            raise ValueError('Marcador JPEG inválido.')
        while pos < len(dados) and dados[pos] == 0xff:
            pos += 1
        if pos == len(dados):
            raise ValueError('Marcador JPEG incompleto.')
        tipo = dados[pos]
        pos += 1
        if tipo == 0xd9:
            saida.extend(dados[inicio:pos])
            return bytes(saida)
        if tipo == 0x01 or 0xd0 <= tipo <= 0xd8:
            saida.extend(dados[inicio:pos])
            continue
        if pos + 2 > len(dados):
            raise ValueError('Segmento JPEG incompleto.')
        tamanho = struct.unpack('>H', dados[pos:pos+2])[0]
        fim = pos + tamanho
        if tamanho < 2 or fim > len(dados):
            raise ValueError('Comprimento JPEG inválido.')
        conteudo = dados[pos+2:fim]
        if tipo == 0xe0 and conteudo.startswith(b'JFIF\0') and len(conteudo) >= 14:
            # JFIF identifica a interpretação de cor. A densidade fica sem unidade;
            # a miniatura e a resolução de origem não são necessárias à imagem.
            cabecalho = b'JFIF\0' + conteudo[5:7] + b'\0\0\1\0\1\0\0'
            saida.extend(b'\xff\xe0' + struct.pack('>H', len(cabecalho)+2) + cabecalho)
        elif tipo == 0xee and conteudo.startswith(b'Adobe'):
            saida.extend(dados[inicio:fim])  # Transformação de cor necessária ao decodificador.
        elif not (0xe0 <= tipo <= 0xef or tipo == 0xfe):
            saida.extend(dados[inicio:fim])
        pos = fim
        if tipo == 0xda:
            # Conserva a codificação, inclusive JPEG progressivo e restart markers.
            inicio_scan = pos
            while True:
                marcador = dados.find(b'\xff', pos)
                if marcador < 0:
                    raise ValueError('JPEG sem marcador final.')
                seguinte = marcador + 1
                while seguinte < len(dados) and dados[seguinte] == 0xff:
                    seguinte += 1
                if seguinte == len(dados):
                    raise ValueError('Scan JPEG incompleto.')
                if dados[seguinte] == 0 or 0xd0 <= dados[seguinte] <= 0xd7:
                    pos = seguinte + 1
                    continue
                saida.extend(dados[inicio_scan:marcador])
                pos = marcador
                break
    raise ValueError('JPEG sem EOI.')


def normalizar_xml_metadados(dados, tipo):
    raiz = ET.fromstring(dados)
    if tipo == '.gexf':
        # Preserva a formatação e os prefixos do grafo ao retirar o bloco descritivo.
        sem_meta, quantidade = re.subn(rb'<meta\b[^>]*>.*?</meta>\s*', b'', dados, flags=re.DOTALL)
        if quantidade:
            ET.fromstring(sem_meta)
            return sem_meta
    mudou = b'<!--' in dados
    for pai in raiz.iter():
        for filho in list(pai):
            nome = filho.tag.rsplit('}', 1)[-1]
            if nome in ({'meta'} if tipo == '.gexf' else {'metadata', 'lastModifiedDate'}):
                pai.remove(filho)
                mudou = True
    return ET.tostring(raiz, encoding='UTF-8', xml_declaration=True) if mudou else dados

PPTX = '06-apresentacao/Apresentacao-ORIS-ES.pptx'
PDF = '06-apresentacao/Apresentacao-ORIS-ES.pdf'
RELATORIO_PDF = '07-relatorio/relatorio.pdf'
DOCX = '07-relatorio/relatorio.docx'
REGISTRO = '05-validacao/evidencias/validacao-entrega.json'
NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'cp': 'http://schemas.openxmlformats.org/package/2006/metadata/core-properties',
    'ap': 'http://schemas.openxmlformats.org/officeDocument/2006/extended-properties',
    'dc': 'http://purl.org/dc/elements/1.1/',
    'dcterms': 'http://purl.org/dc/terms/',
    'xsi': 'http://www.w3.org/2001/XMLSchema-instance',
    'x': 'adobe:ns:meta/',
    'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
    'xmp': 'http://ns.adobe.com/xap/1.0/',
    'pdf': 'http://ns.adobe.com/pdf/1.3/',
}
for prefixo, namespace in NS.items():
    ET.register_namespace(prefixo, namespace)


def normalizar_office(dados):
    with ZipFile(BytesIO(dados)) as entrada:
        partes = {info.filename: entrada.read(info) for info in entrada.infolist()}
        if len(partes) != len(entrada.infolist()):
            raise ValueError('Partes duplicadas no documento Office.')
        alteradas = {}
        for nome, original in partes.items():
            if nome.lower().endswith(('.png', '.svg', '.pdf', '.jpg', '.jpeg')):
                novo = normalizador_para(nome)(original)
                if novo != original:
                    alteradas[nome] = novo
                continue
            if nome not in {'docProps/core.xml', 'docProps/app.xml', 'docProps/custom.xml'} and not re.fullmatch(
                r'ppt/(?:slideMasters/|notesMasters/)?theme/theme\d+\.xml', nome
            ):
                continue
            raiz = ET.fromstring(original)
            mudou = False
            if nome.startswith('docProps/'):
                mudou = bool(len(raiz) or raiz.attrib or (raiz.text or '').strip())
                for filho in list(raiz):
                    raiz.remove(filho)
                raiz.attrib.clear()
                raiz.text = None
            else:
                for no in raiz.iter():
                    if no.tag in {f'{{{NS["a"]}}}{tipo}' for tipo in ('theme', 'clrScheme', 'fmtScheme')}:
                        if no.get('name') != 'ORIS-ES':
                            no.set('name', 'ORIS-ES')
                            mudou = True
            if mudou:
                alteradas[nome] = ET.tostring(raiz, encoding='UTF-8', xml_declaration=True)
        if not alteradas and pacote_sem_dados_de_origem(entrada):
            return dados
        saida = BytesIO()
        with ZipFile(saida, 'w') as pacote:
            pacote.comment = b""
            for info in entrada.infolist():
                pacote.writestr(entrada_zip(info.filename, info.compress_type), alteradas.get(info.filename, partes[info.filename]))
        return saida.getvalue()


# Compatibilidade com os chamadores existentes da rotina de slides.
normalizar_pptx = normalizar_office


def normalizar_pdf(dados):
    leitor = PdfReader(BytesIO(dados))
    if leitor.is_encrypted:
        raise ValueError('O PDF não pode estar criptografado.')
    escritor = PdfWriter(clone_from=BytesIO(dados))
    mudou = '/Info' in leitor.trailer or '/ID' in leitor.trailer
    escritor.metadata = None
    escritor._ID = None
    for i, objeto in enumerate(escritor._objects):
        if isinstance(objeto, DictionaryObject) and objeto.get('/Type') == '/Metadata':
            escritor._objects[i] = NullObject()
            mudou = True
            continue
        if isinstance(objeto, DictionaryObject) and objeto.get('/Subtype') == '/Image':
            filtros = objeto.get('/Filter')
            if filtros == '/DCTDecode' or filtros == ['/DCTDecode']:
                original = objeto._data
                novo = normalizar_jpeg(original)
                if novo != original:
                    objeto._data = novo
                    mudou = True
        pilha = [objeto]
        while pilha:
            atual = pilha.pop()
            if isinstance(atual, DictionaryObject):
                for chave in ('/Metadata', '/PieceInfo', '/LastModified'):
                    if chave in atual:
                        del atual[chave]
                        mudou = True
                if atual.get('/Type') == '/Annot':
                    for chave in ('/M', '/CreationDate'):
                        if chave in atual:
                            del atual[chave]
                            mudou = True
                pilha.extend(v for v in atual.values() if isinstance(v, (DictionaryObject, ArrayObject)))
            elif isinstance(atual, ArrayObject):
                pilha.extend(v for v in atual if isinstance(v, (DictionaryObject, ArrayObject)))
    if not mudou:
        return dados
    # Elimina também os objetos XMP/Info que ficaram sem referências.
    escritor.compress_identical_objects(remove_identicals=False, remove_orphans=True)
    saida = BytesIO()
    escritor.write(saida)
    return saida.getvalue()


def pacote_sem_dados_de_origem(pacote):
    return not pacote.comment and all(
        i.date_time == DATA_ZIP and not i.extra and not i.comment and i.create_system == 0
        and i.external_attr == (0x10 if i.is_dir() else 0x20)
        for i in pacote.infolist()
    )


def normalizar_odt_gephi(dados, tipo):
    saida = BytesIO()
    with ZipFile(BytesIO(dados)) as entrada, ZipFile(saida, 'w') as pacote:
        mudou = not pacote_sem_dados_de_origem(entrada)
        for info in entrada.infolist():
            original = novo = entrada.read(info)
            nome = info.filename
            if nome.lower().endswith(('.png', '.svg', '.pdf', '.jpg', '.jpeg')):
                novo = normalizador_para(nome)(original)
            elif tipo == '.odt' and nome == 'meta.xml':
                raiz = ET.fromstring(original)
                for no in raiz.iter():
                    if no.tag.rsplit('}', 1)[-1] == 'meta':
                        if len(no) or no.attrib or (no.text or '').strip():
                            no.clear()
                            novo = ET.tostring(raiz, encoding='UTF-8', xml_declaration=True)
            elif tipo == '.gephi' and nome.endswith('_xml'):
                novo = normalizar_xml_metadados(original, '.gephi')
            mudou |= novo != original
            pacote.writestr(entrada_zip(nome, info.compress_type), novo)
    return saida.getvalue() if mudou else dados


def normalizador_para(nome):
    extensao = Path(nome).suffix.lower()
    if extensao == '.pdf':
        return normalizar_pdf
    if extensao in {'.docx', '.pptx'}:
        return normalizar_office
    if extensao == '.png':
        return normalizar_png
    if extensao in {'.jpg', '.jpeg'}:
        return normalizar_jpeg
    if extensao in {'.svg', '.gexf'}:
        return lambda dados: normalizar_xml_metadados(dados, extensao)
    if extensao in {'.odt', '.gephi'}:
        return lambda dados: normalizar_odt_gephi(dados, extensao)
    if extensao == '.xmpdata':
        return lambda dados: b''
    return None


NORMALIZADORES = {
    PPTX: normalizar_office,
    PDF: normalizar_pdf,
    RELATORIO_PDF: normalizar_pdf,
    DOCX: normalizar_office,
}


def gravar_se_diferente(arquivo, dados):
    existe = arquivo.exists()
    if existe and arquivo.read_bytes() == dados:
        return False
    with NamedTemporaryFile(dir=arquivo.parent, prefix='.oris-metadados-', delete=False) as tmp:
        temporario = Path(tmp.name)
        tmp.write(dados)
    try:
        if existe:
            temporario.chmod(arquivo.stat().st_mode & 0o777)
        os.replace(temporario, arquivo)
    finally:
        temporario.unlink(missing_ok=True)
    return True


def normalizar_entrega(raiz, nomes=None):
    # Calcula todas as saídas antes de substituir qualquer arquivo.
    selecionados = {nome:normalizar for nome,normalizar in NORMALIZADORES.items() if (raiz/nome).is_file()} if nomes is None else {
        nome: normalizador_para(nome) for nome in nomes if normalizador_para(nome)
    }
    documentos = {nome: normalizar((raiz/nome).read_bytes())
                  for nome, normalizar in selecionados.items()}
    registro_original = (raiz/REGISTRO).read_bytes()
    registro = json.loads(registro_original)
    hashes = registro.setdefault('arquivos_sha256', {})
    lista = raiz/'04-implementacoes/publicacao/arquivos-entrega.txt'
    publicos = {n.strip() for n in lista.read_text(encoding='utf-8').splitlines()
                if n.strip() and not n.lstrip().startswith('#')} if lista.exists() else set(documentos)
    # A limpeza ampla também alcança anexos locais; seus nomes não entram na evidência pública.
    atuais = {nome: hashlib.sha256(dados).hexdigest() for nome, dados in documentos.items()
              if nome in publicos}
    registro_bytes = registro_original
    if any(hashes.get(nome) != valor for nome, valor in atuais.items()):
        hashes.update(atuais)
        registro_bytes = (json.dumps(registro, ensure_ascii=False, indent=2)+'\n').encode()
    documentos[REGISTRO] = registro_bytes
    return [nome for nome, dados in documentos.items() if gravar_se_diferente(raiz/nome, dados)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raiz', nargs='?', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--todos', action='store_true', help='limpa os formatos suportados de todos os arquivos não ignorados do repositório')
    args = parser.parse_args()
    raiz = args.raiz.resolve()
    nomes = None
    if args.todos:
        saida = subprocess.check_output(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=raiz)
        nomes = sorted(set(n for n in saida.decode('utf-8').split('\0') if n and (raiz/n).is_file()))
    alterados = normalizar_entrega(raiz, nomes)
    print(f'Metadados normalizados; {len(alterados)} arquivos atualizados.')
