"""Verifica limpeza, preservação do conteúdo e repetição do empacotamento."""

import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
import struct
import zlib
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, EncodedStreamObject, NameObject, DictionaryObject, NumberObject

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE/'04-implementacoes/publicacao'))
from normalizar_metadados import NS, PPTX, PDF, DOCX, RELATORIO_PDF, REGISTRO, NORMALIZADORES, normalizar_office, normalizar_pptx, normalizar_pdf, normalizar_entrega, normalizar_png, normalizar_jpeg, normalizador_para, pacote_sem_dados_de_origem


def pptx_com_metadados(dados):
    saida = BytesIO()
    with ZipFile(BytesIO(dados)) as entrada, ZipFile(saida, 'w') as pacote:
        for info in entrada.infolist():
            parte = entrada.read(info)
            if info.filename == 'docProps/core.xml':
                raiz = ET.fromstring(parte)
                ET.SubElement(raiz, f'{{{NS["dc"]}}}creator').text = 'Exportador de teste'
                ET.SubElement(raiz, f'{{{NS["dcterms"]}}}modified').text = '2026-12-10T00:00:00Z'
                parte = ET.tostring(raiz)
            elif info.filename == 'docProps/app.xml':
                raiz = ET.fromstring(parte)
                ET.SubElement(raiz, f'{{{NS["ap"]}}}Application').text = 'Exportador de teste'
                parte = ET.tostring(raiz)
            elif '/theme/theme' in info.filename and info.filename.endswith('.xml'):
                raiz = ET.fromstring(parte)
                for no in raiz.iter():
                    if no.tag in {f'{{{NS["a"]}}}{tipo}' for tipo in ('theme', 'clrScheme', 'fmtScheme')}:
                        no.set('name', 'Tema de teste')
                parte = ET.tostring(raiz)
            pacote.writestr(info, parte)
    return saida.getvalue()


def pdf_com_metadados(dados):
    escritor = PdfWriter(clone_from=BytesIO(dados))
    escritor.add_metadata({'/Author': 'Exportador de teste', '/Creator': 'Aplicativo de teste',
                           '/Producer': 'Produtor de teste', '/Keywords': 'palavra preservada'})
    escritor.xmp_metadata = f'''<x:xmpmeta xmlns:x="{NS['x']}">
    <rdf:RDF xmlns:rdf="{NS['rdf']}"><rdf:Description xmlns:dc="{NS['dc']}"
      xmlns:xmp="{NS['xmp']}" xmlns:pdf="{NS['pdf']}">
      <dc:title><rdf:Alt><rdf:li xml:lang="x-default">Título preservado</rdf:li></rdf:Alt></dc:title>
      <dc:creator><rdf:Seq><rdf:li>Exportador de teste</rdf:li></rdf:Seq></dc:creator>
      <xmp:CreatorTool>Aplicativo de teste</xmp:CreatorTool>
      <pdf:Producer>Produtor de teste</pdf:Producer>
    </rdf:Description></rdf:RDF></x:xmpmeta>'''.encode()
    saida = BytesIO()
    escritor.write(saida)
    return saida.getvalue()


def pacote_office_de_teste():
    """Fixture de partes OOXML para testar metadados sem distribuir o PPTX autoral."""
    def chunk(tipo,dados):
        return struct.pack('>I',len(dados))+tipo+dados+struct.pack('>I',zlib.crc32(tipo+dados))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0\xff\xff\xff'))+chunk(b'IEND',b'')
    partes={
        'docProps/core.xml':b'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"/>',
        'docProps/app.xml':f'<Properties xmlns="{NS["ap"]}"/>'.encode(),
        'ppt/theme/theme1.xml':f'<a:theme xmlns:a="{NS["a"]}" name="ORIS-ES"/>'.encode(),
        'ppt/slides/slide1.xml':b'<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld/></p:sld>',
        'ppt/notesSlides/notesSlide1.xml':b'<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld/></p:notes>',
        'ppt/slides/_rels/slide1.xml.rels':b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="https://example.org/" TargetMode="External"/></Relationships>',
        'ppt/media/fixture.png':png,
    }
    saida=BytesIO()
    with ZipFile(saida,'w') as z:
        for nome,dados in partes.items():z.writestr(nome,dados)
    return normalizar_office(saida.getvalue())


class MetadadosTest(unittest.TestCase):
    def test_jpeg_preserva_scans_progressivos_e_remove_metadados(self):
        def segmento(tipo, dados):
            return b'\xff'+bytes([tipo])+struct.pack('>H', len(dados)+2)+dados
        inicio = b'\xff\xd8'
        scan = segmento(0xda, b'\x01\x01\x00\x00\x3f\x00') + b'\x12\xff\x00\x34\xff\xd0\x56'
        estrutura = segmento(0xc0, b'\x08\x00\x01\x00\x01\x01\x01\x11\x00')
        tabela = segmento(0xc4, b'\0'*18)
        limpo = inicio + estrutura + scan + tabela + scan + b'\xff\xd9'
        sujo = inicio + segmento(0xe1, b'Exif\0\0ORIGEM_PRIVADA') + estrutura + scan + segmento(0xfe, b'Comentario privado') + tabela + scan + b'\xff\xd9rodape'
        self.assertEqual(normalizar_jpeg(sujo), limpo)
        self.assertEqual(normalizar_jpeg(limpo), limpo)

    def test_pdf_limpa_exif_da_imagem_incorporada(self):
        imagem = EncodedStreamObject()
        exif = b'Exif\0\0ORIGEM_PRIVADA!'
        original = b'\xff\xd8\xff\xe1' + struct.pack('>H', len(exif)+2) + exif + b'\xff\xd9'
        imagem._data = original
        for chave, valor in {'/Type':'/XObject', '/Subtype':'/Image', '/Filter':'/DCTDecode', '/ColorSpace':'/DeviceRGB'}.items():
            imagem[NameObject(chave)] = NameObject(valor)
        for chave in ('/Width', '/Height', '/BitsPerComponent'):
            imagem[NameObject(chave)] = NumberObject(8 if chave == '/BitsPerComponent' else 1)
        escritor = PdfWriter()
        pagina = escritor.add_blank_page(width=100, height=100)
        pagina[NameObject('/Resources')] = DictionaryObject({NameObject('/XObject'): DictionaryObject({NameObject('/Im0'): escritor._add_object(imagem)})})
        saida = BytesIO(); escritor.write(saida)
        resultado = normalizar_pdf(saida.getvalue())
        self.assertNotIn(b'ORIGEM_PRIVADA', resultado)
        atual = PdfReader(BytesIO(resultado)).pages[0]['/Resources']['/XObject']['/Im0']
        self.assertEqual(atual._data, b'\xff\xd8\xff\xd9')

    def test_png_remove_origem_sem_recomprimir_pixels_ou_transparencia(self):
        def chunk(tipo, dados):
            return struct.pack('>I', len(dados)) + tipo + dados + struct.pack('>I', zlib.crc32(tipo + dados))
        cabecalho = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
        pixels = chunk(b'tRNS', b'\x00\xff\x00\x00\x00\x00') + chunk(b'IDAT', zlib.compress(b'\x00\xff\x00\x00')) + chunk(b'IEND', b'')
        limpo = cabecalho + pixels
        sujo = cabecalho + chunk(b'tEXt', b'Software\x00Aplicativo de teste') + chunk(b'pHYs', struct.pack('>IIB', 3780, 3780, 1)) + pixels
        self.assertEqual(normalizar_png(sujo), limpo)
        self.assertEqual(normalizar_png(limpo), limpo)

    def test_pptx_limpa_imagem_incorporada_e_datas_do_pacote(self):
        saida = BytesIO()
        with ZipFile(BytesIO(self.pptx)) as original, ZipFile(saida, 'w') as pacote:
            nome_imagem = next(n for n in original.namelist() if n.startswith('ppt/media/') and n.endswith('.png'))
            imagem_limpa = normalizar_png(original.read(nome_imagem))
            texto = b'Software\x00Aplicativo de teste'
            chunk = struct.pack('>I', len(texto)) + b'tEXt' + texto + struct.pack('>I', zlib.crc32(b'tEXt' + texto))
            for info in original.infolist():
                dados = original.read(info)
                if info.filename == nome_imagem:
                    dados = imagem_limpa[:33] + chunk + imagem_limpa[33:]
                pacote.writestr(info, dados)
        with ZipFile(BytesIO(normalizar_office(saida.getvalue()))) as limpo:
            self.assertEqual(limpo.read(nome_imagem), imagem_limpa)
            self.assertTrue(pacote_sem_dados_de_origem(limpo))

    def test_pdf_remove_xmp_de_pagina_e_objeto_remanescente(self):
        escritor = PdfWriter()
        pagina = escritor.add_blank_page(width=100, height=100)
        xmp = DecodedStreamObject()
        xmp.set_data(b'<xmp>ORIGEM_PRIVADA_DO_TESTE</xmp>')
        xmp[NameObject('/Type')] = NameObject('/Metadata')
        xmp[NameObject('/Subtype')] = NameObject('/XML')
        pagina[NameObject('/Metadata')] = escritor._add_object(xmp)
        saida = BytesIO()
        escritor.write(saida)
        dados = normalizar_pdf(saida.getvalue())
        leitor = PdfReader(BytesIO(dados))
        self.assertNotIn('/Metadata', leitor.pages[0])
        self.assertNotIn(b'ORIGEM_PRIVADA_DO_TESTE', dados)
        self.assertEqual(normalizar_pdf(dados), dados)

    def test_odt_limpa_pdf_incorporado_sem_alterar_conteudo(self):
        saida = BytesIO()
        with ZipFile(saida, 'w') as pacote:
            pacote.writestr('mimetype', b'application/vnd.oasis.opendocument.text')
            pacote.writestr('content.xml', b'<document>Conteudo preservado</document>')
            pacote.writestr('Pictures/logo.pdf', self.pdf)
        normalizar = normalizador_para('modelo.odt')
        resultado = normalizar(saida.getvalue())
        with ZipFile(BytesIO(resultado)) as limpo:
            self.assertEqual(limpo.read('content.xml'), b'<document>Conteudo preservado</document>')
            pdf = limpo.read('Pictures/logo.pdf')
            self.assertFalse(PdfReader(BytesIO(pdf)).metadata)
            self.assertEqual(normalizar_pdf(pdf), pdf)
            self.assertTrue(pacote_sem_dados_de_origem(limpo))
        self.assertEqual(normalizar(resultado), resultado)

    @classmethod
    def setUpClass(cls):
        cls.pptx = pptx_com_metadados((BASE/PPTX).read_bytes() if (BASE/PPTX).exists() else pacote_office_de_teste())
        cls.pdf = pdf_com_metadados((BASE/PDF).read_bytes())
        cls.docx = pptx_com_metadados((BASE/DOCX).read_bytes())
        cls.relatorio = pdf_com_metadados((BASE/RELATORIO_PDF).read_bytes())

    def test_pptx_preserva_slides_notas_links_e_imagens(self):
        resultado = normalizar_pptx(self.pptx)
        with ZipFile(BytesIO(self.pptx)) as antes, ZipFile(BytesIO(resultado)) as depois:
            self.assertEqual(antes.namelist(), depois.namelist())
            for nome in antes.namelist():
                if nome in {'docProps/core.xml', 'docProps/app.xml'} or '/theme/theme' in nome:
                    continue
                self.assertEqual(antes.read(nome), depois.read(nome), nome)
            core = ET.fromstring(depois.read('docProps/core.xml'))
            self.assertEqual(len(core), 0)
            app = ET.fromstring(depois.read('docProps/app.xml'))
            self.assertEqual(len(app), 0)
            for nome in depois.namelist():
                if '/theme/theme' in nome and nome.endswith('.xml'):
                    for no in ET.fromstring(depois.read(nome)).iter():
                        if no.tag in {f'{{{NS["a"]}}}{tipo}' for tipo in ('theme', 'clrScheme', 'fmtScheme')}:
                            self.assertEqual(no.get('name'), 'ORIS-ES')
        self.assertEqual(normalizar_pptx(resultado), resultado)

    def test_pdf_limpa_info_e_xmp_preservando_paginas_e_links(self):
        resultado = normalizar_pdf(self.pdf)
        antes = PdfReader(BytesIO(self.pdf))
        depois = PdfReader(BytesIO(resultado))
        self.assertFalse(depois.metadata)
        self.assertNotIn('/Metadata', depois.trailer['/Root'])
        self.assertEqual(len(antes.pages), len(depois.pages))
        def links(pagina):
            return [str(a.get_object().get('/A', {}).get('/URI', '')) for a in pagina.get('/Annots', [])]
        for a, d in zip(antes.pages, depois.pages):
            self.assertEqual(a.mediabox, d.mediabox)
            self.assertEqual(a.get_contents().get_data(), d.get_contents().get_data())
            self.assertEqual(links(a), links(d))
        self.assertEqual(normalizar_pdf(resultado), resultado)

    def test_docx_limpa_propriedades_preservando_corpo_e_estilos(self):
        resultado = normalizar_office(self.docx)
        with ZipFile(BytesIO(self.docx)) as antes, ZipFile(BytesIO(resultado)) as depois:
            self.assertEqual(antes.namelist(), depois.namelist())
            for nome in antes.namelist():
                if nome in {'docProps/core.xml', 'docProps/app.xml', 'docProps/custom.xml'}:
                    self.assertEqual(len(ET.fromstring(depois.read(nome))), 0)
                else:
                    self.assertEqual(antes.read(nome), depois.read(nome), nome)
        self.assertEqual(normalizar_office(resultado), resultado)

    def test_fluxo_atualiza_hashes_sem_alterar_resultados_tecnicos(self):
        with TemporaryDirectory(prefix='oris-metadados-') as tmp:
            raiz = Path(tmp)
            registro = {'rdf': {'testes': 28}, 'arquivos_sha256': {'outro-arquivo': 'preservar'}}
            for nome, dados in ((PPTX, self.pptx), (PDF, self.pdf), (DOCX, self.docx), (RELATORIO_PDF, self.relatorio),
                                (REGISTRO, json.dumps(registro).encode())):
                (raiz/nome).parent.mkdir(parents=True, exist_ok=True)
                (raiz/nome).write_bytes(dados)
            self.assertEqual(set(normalizar_entrega(raiz)), {PPTX, PDF, DOCX, RELATORIO_PDF, REGISTRO})
            atual = json.loads((raiz/REGISTRO).read_text())
            self.assertEqual(atual['rdf'], registro['rdf'])
            self.assertEqual(atual['arquivos_sha256']['outro-arquivo'], 'preservar')
            for nome in NORMALIZADORES:
                self.assertEqual(atual['arquivos_sha256'][nome], hashlib.sha256((raiz/nome).read_bytes()).hexdigest())
            self.assertEqual(normalizar_entrega(raiz), [])
            lista = raiz/'04-implementacoes/publicacao/arquivos-entrega.txt'
            lista.parent.mkdir(parents=True)
            lista.write_text('\n'.join(NORMALIZADORES), encoding='utf-8')
            anexo = 'comandos/anexo-local.pdf'
            (raiz/anexo).parent.mkdir()
            (raiz/anexo).write_bytes(self.pdf)
            self.assertEqual(normalizar_entrega(raiz, [*NORMALIZADORES, anexo]), [anexo])
            self.assertNotIn(anexo, json.loads((raiz/REGISTRO).read_text())['arquivos_sha256'])

    def test_zip_recusa_metadados_mesmo_com_hashes_validos(self):
        import empacotar
        with TemporaryDirectory(prefix='oris-zip-metadados-') as tmp:
            pacote = Path(tmp)/'entrega.zip'
            if (BASE/'ORIS-ES-Entrega.zip').is_file():
                with ZipFile(BASE/'ORIS-ES-Entrega.zip') as fonte:
                    partes = {n: fonte.read(n) for n in fonte.namelist()}
            else:
                partes = {n:(BASE/n).read_bytes() for n in empacotar.arquivos()}
                partes[empacotar.MANIFESTO] = json.dumps({n:hashlib.sha256(b).hexdigest() for n,b in partes.items()}).encode()
            for nome in partes:
                normalizar = normalizador_para(nome)
                if normalizar:
                    partes[nome] = normalizar(partes[nome])
            for nome, contaminado in ((PDF, self.pdf), (DOCX, self.docx), (RELATORIO_PDF, self.relatorio)):
                with self.subTest(arquivo=nome):
                    originais = dict(partes)
                    partes[nome] = contaminado
                    hashes = json.loads(partes[empacotar.MANIFESTO])
                    hashes.update({n: hashlib.sha256(partes[n]).hexdigest() for n in hashes})
                    partes[empacotar.MANIFESTO] = json.dumps(hashes).encode()
                    with ZipFile(pacote, 'w') as z:
                        for caminho, dados in partes.items():
                            z.writestr(caminho, dados)
                    with self.assertRaisesRegex(ValueError, 'Metadados de exportação não normalizados: '+nome):
                        empacotar.verificar(pacote)
                    partes = originais



if __name__ == '__main__':
    unittest.main(verbosity=2)
