"""Gera o único DOCX do relatório usando o modelo CEUR ODT e a fonte LaTeX."""
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import argparse, hashlib, json, re, shutil, subprocess
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_SECTION_START, WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

FONTE = Path(__file__).resolve().parent
RAIZ = FONTE.parents[1]

def executar(referencia=None):
 with TemporaryDirectory(prefix='oris-word-') as temporaria:
  tmp = Path(temporaria)
  if referencia is None:
   office = shutil.which('libreoffice') or shutil.which('soffice')
   if not office:raise FileNotFoundError('Coloque libreoffice ou soffice no PATH, ou forneça --referencia.')
   subprocess.run([office, f'-env:UserInstallation={(tmp / "perfil").as_uri()}', '--headless', '--convert-to', 'docx', '--outdir', str(tmp), str(FONTE/'word/CEUR-Template-1col.odt')], check=True, capture_output=True)
   referencia = tmp/'CEUR-Template-1col.docx'
  doc = Document(referencia)
  # O corpo demonstrativo é substituído; estilos e dimensões vêm do template.
  for element in list(doc._element.body):
   if element.tag != qn('w:sectPr'): doc._element.body.remove(element)
  template_section = deepcopy(doc.sections[0]._sectPr)
  sections = [0, 0]
  text = (FONTE/'relatorio.tex').read_text(encoding='utf-8')
  text = re.sub(r'\\path\{([^}]+)\}', lambda m: r'\texttt{' + m[1].replace('_', r'\_') + '}', text)
  text = re.sub(r'\[email=[^\]]+\]', '', text)
  text = re.sub(r'\\begin\{tabularx\}[^\n]+', lambda m: r'\begin{tabular}{' + 'l'*m[0].count('>') + '}', text)
  text = text.replace(r'\end{tabularx}', r'\end{tabular}')
  refs = {}
  for kind in ('figure','table'):
   matches = list(re.finditer(r'\\captionof\{'+kind+r'\}\{([^{}]+)\}\\label\{([^{}]+)\}', text))
   for n, m in enumerate(matches, 1):
    refs[m[2]] = str(n)
    text = text.replace(m[0], '\\par '+('Figura' if kind=='figure' else 'Tabela')+f' {n}. '+m[1]+'\\par')
  refs['sec:consultas'] = 'A'
  text = re.sub(r'\\ref\{([^}]+)\}', lambda m: refs[m[1]], text)
  text = re.sub(r'\\Needspace\{[^}]+\}', '', text)
  text = re.sub(r'\\bibliography\{[^}]+\}', '', text)
  # Bibliografia é inserida antes do apêndice após o citeproc.
  ast = json.loads(subprocess.run(['pandoc','-f','latex','-t','json','--citeproc','--bibliography',str(FONTE.parent/'referencias.bib'),'--csl',str(FONTE/'word/numerico.csl')], input=text, encoding='utf-8', capture_output=True, check=True, cwd=FONTE).stdout)
  bibliography = [b for b in ast['blocks'] if b['t']=='Div' and b['c'][0][0]=='refs']
  ast['blocks'] = [b for b in ast['blocks'] if b not in bibliography]
  def plain(nodes):
   out=''
   for node in nodes:
    t,c=node['t'],node.get('c')
    if t=='Str': out+=c
    elif t in ('Space','SoftBreak'):out+=' '
    elif t=='LineBreak':out+='\n'
    elif t=='Code':out+=c[1]
    elif t in ('Emph','Strong','SmallCaps','Superscript','Subscript'):out+=plain(c)
    elif t in ('Span','Cite','Link'):out+=plain(c[1])
    elif t=='Math':out+=c[1].replace(r'\rightarrow','→')
   return out
  def inline(p,nodes,bold=False,italic=False):
   for node in nodes:
    t,c=node['t'],node.get('c')
    if t in ('Strong','Emph'):inline(p,c,bold or t=='Strong',italic or t=='Emph');continue
    if t in ('Span','Cite'):inline(p,c[1],bold,italic);continue
    if t=='Link':
     hyperlink=OxmlElement('w:hyperlink');hyperlink.set(qn('r:id'),doc.part.relate_to(c[2][0], 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True))
     rr=OxmlElement('w:r');tt=OxmlElement('w:t');tt.text=plain(c[1]);rr.append(tt);hyperlink.append(rr);p._p.append(hyperlink);continue
    if t=='Str':s=c
    elif t in ('Space','SoftBreak'):s=' '
    elif t=='LineBreak':s='\n'
    elif t=='Code':s=c[1]
    elif t=='Math':s='[S, aniversário(S))' if 'anivers' in c[1] else c[1].replace(r'\rightarrow','→')
    elif t in ('Superscript','Subscript'):
     r=p.add_run(plain(c));r.font.superscript=t=='Superscript';r.font.subscript=t=='Subscript';continue
    elif t=='RawInline':
     if c[1].strip():raise ValueError(f'LaTeX sem conversão: {c}')
     continue
    else:raise ValueError(f'Inline não suportado: {node}')
    r=p.add_run(s);r.bold=True if bold else None;r.italic=True if italic else None
    if t=='Code':r.font.name='Libertinus Mono';r.font.size=Pt(9)
  def para(nodes,style='Normal'):
   p=doc.add_paragraph(style=style);inline(p,nodes)
   p.paragraph_format.widow_control=True
   return p
  para(ast['meta']['title']['c'],'Title')
  title=doc.paragraphs[-1]
  p=doc.add_paragraph('Fabio da Silva Salvador e Patrik Lima Pereira',style='Author First Name')
  doc.add_paragraph('Universidade Federal do Espírito Santo, Vitória, Brasil',style='University')
  r=title.add_run();ref=OxmlElement('w:footnoteReference');ref.set(qn('w:id'),'2');r._r.append(ref)
  doc.add_paragraph('Resumo',style='Abstract Title')
  for b in ast['meta']['abstract']['c']:para(b['c'],'Abstract Text')
  doc.add_paragraph('Palavras-chave',style='Keywords title')
  doc.add_paragraph('OntoUML, Tonto, OWL, SPARQL, ORIS-ES',style='Keywords words')
  def landscape(enabled):
   s=doc.add_section(WD_SECTION_START.NEW_PAGE)
   s.orientation=WD_ORIENT.LANDSCAPE if enabled else WD_ORIENT.PORTRAIT
   s.page_width=Inches(11.69305556 if enabled else 8.26805556)
   s.page_height=Inches(8.26805556 if enabled else 11.69305556)
  def blocks(items,reference=False):
   for b in items:
    t,c=b['t'],b.get('c')
    if t=='Div':
     if 'keywords' in c[0][1]:continue
     if c[0][0]=='refs':
      p=doc.add_paragraph('Referências',style='Heading 1');p.paragraph_format.keep_with_next=True
      num=OxmlElement('w:numPr');nid=OxmlElement('w:numId');nid.set(qn('w:val'),'0');num.append(nid);p._p.get_or_add_pPr().append(num)
     blocks(c[1],reference or c[0][0]=='refs');continue
    if t=='Header':
     if c[1][0]=='sec:consultas':
      for bb in bibliography:blocks([bb],True)
      doc.add_page_break();heading='Apêndice A. '+plain(c[2])
     else:
      level=c[0];sections[level-1]+=1
      if level==1:sections[1]=0
      heading='.'.join(str(n) for n in sections[:level])+'. '+plain(c[2])
     p=doc.add_paragraph(heading,style=f'Heading {c[0]}')
     # A numeração é explícita e estável; evita a lista de exemplo do template.
     props=p._p.get_or_add_pPr();num=OxmlElement('w:numPr');nid=OxmlElement('w:numId');nid.set(qn('w:val'),'0');num.append(nid);props.append(num)
     p.paragraph_format.keep_with_next=True;continue
    if t in ('Para','Plain'):
     images=[n for n in c if n['t']=='Image']
     if images:
      assert len(c)==1
      path=FONTE/images[0]['c'][2][0]
      wide=path.stem=='03-acompanhamento'
      if wide:landscape(True)
      png=tmp/(path.stem+'.png')
      subprocess.run(['pdftoppm','-scale-to','2600','-singlefile','-png',str(path),str(png.with_suffix(''))],check=True,capture_output=True)
      p=doc.add_paragraph(style='Figure');p.paragraph_format.page_break_before=path.stem.startswith(('01-', '02-'));p.alignment=WD_ALIGN_PARAGRAPH.CENTER
      from PIL import Image
      w,h=Image.open(png).size
      maxw,maxh=(9.60,5.65) if wide else (6.22,7.40)
      width=min(maxw,maxh*w/h)
      p.add_run().add_picture(str(png),width=Inches(width))
      p.paragraph_format.keep_with_next=True;continue
     s=plain(c)
     if not s.strip():continue
     style='reference' if reference else 'Figure caption' if s.startswith('Figura ') and re.match(r'Figura \d+\.',s) else 'Table caption' if s.startswith('Tabela ') and re.match(r'Tabela \d+\.',s) else 'Normal'
     p=para(c,style)
     if style=='reference':
      p.paragraph_format.space_after=Pt(5)
      num=OxmlElement('w:numPr');nid=OxmlElement('w:numId');nid.set(qn('w:val'),'0');num.append(nid);p._p.get_or_add_pPr().append(num)
     if style=='Table caption':p.paragraph_format.keep_with_next=True
     if s.startswith('Figura 3.'):landscape(False)
     # Cabeçalhos curtos dos verbetes ficam junto à definição.
     if all(n['t'] in ('Strong','Space','SoftBreak') for n in c):p.paragraph_format.keep_with_next=True
     continue
    if t in ('BulletList','OrderedList'):
     for n,item in enumerate(c if t=='BulletList' else c[1],1):
      for i,bb in enumerate(item):
       p=doc.add_paragraph(style='Normal');p.paragraph_format.left_indent=Inches(.15)
       p.add_run(('• ' if t=='BulletList' else f'{n}. ') if i==0 else '')
       inline(p,bb['c'])
     continue
    if t=='Table':
     rows=c[3][1]+[r for body in c[4] for r in body[2]+body[3]]+c[5][1]
     table=doc.add_table(rows=len(rows),cols=len(c[2]));table.autofit=False
     for row_i,row in enumerate(rows):
      for cell_i,cell in enumerate(row[1]):
       dest=table.rows[row_i].cells[cell_i];dest.width=Inches(([1.18,1.52,1.12,1.28,1.12] if len(c[2])==5 else [1.5,1.72,1.5,1.5])[cell_i]);p=dest.paragraphs[0]
       p.paragraph_format.first_line_indent=Pt(0);p.alignment=WD_ALIGN_PARAGRAPH.LEFT
       p.paragraph_format.space_after=Pt(5);p.paragraph_format.space_before=Pt(5)
       for block in cell[4]:inline(p,block['c'],row_i==0)
       for run in p.runs:run.font.size=Pt(9)
       tcPr=dest._tc.get_or_add_tcPr();borders=OxmlElement('w:tcBorders')
       for edge in ('top','bottom','left','right'):
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
       tcPr.append(borders)
      rowpr=table.rows[row_i]._tr.get_or_add_trPr();rowpr.append(OxmlElement('w:cantSplit'))
      if row_i==0:rowpr.append(OxmlElement('w:tblHeader'))
     continue
    if t=='CodeBlock':
     queries=re.split(r'(?=^# CQ0[1-5])',c[1],flags=re.M)
     for i,query in enumerate(q for q in queries if q.strip()):
      if i:doc.add_page_break()
      for line in query.splitlines():
       p=doc.add_paragraph();p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=1
       r=p.add_run(line);r.font.name='DejaVu Sans Mono';r.font.size=Pt(7.5)
     continue
    if t=='RawBlock':continue
    raise ValueError(f'Bloco não suportado: {t}')
  blocks(ast['blocks'])
  # Elimina notas demonstrativas, mantendo os separadores e os estilos CEUR.
  footnotes=next(p for p in doc.part.package.parts if str(p.partname)=='/word/footnotes.xml')
  root=etree.fromstring(footnotes.blob)
  for f in list(root):
   if int(f.get(qn('w:id')))>=2:root.remove(f)
  foot=OxmlElement('w:footnote');foot.set(qn('w:id'),'2')
  for s in ['Ontologias e Grafos de Conhecimento, Ufes, 2026.','fabio.s.salvador@edu.ufes.br; patrik.pereira@edu.ufes.br','© 2026 Fabio da Silva Salvador e Patrik Lima Pereira. CC BY 4.0.']:
   p=OxmlElement('w:p');pr=OxmlElement('w:pPr');sty=OxmlElement('w:pStyle');sty.set(qn('w:val'),'FootnoteText');pr.append(sty);p.append(pr);r=OxmlElement('w:r');tx=OxmlElement('w:t');tx.text=s;r.append(tx);p.append(r);foot.append(p)
  root.append(foot);footnotes._blob=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
  doc.core_properties.title=plain(ast['meta']['title']['c']);doc.core_properties.author='Fabio da Silva Salvador; Patrik Lima Pereira';doc.core_properties.subject='Relatório ORIS-ES';doc.core_properties.comments=''
  doc.core_properties.last_modified_by = ''
  doc.core_properties.language = 'pt-BR'
  gerado_em = datetime.now(timezone.utc)
  doc.core_properties.created = gerado_em
  doc.core_properties.modified = gerado_em
  setting=OxmlElement('w:updateFields');setting.set(qn('w:val'),'true');doc.settings.element.append(setting)
  # O template não fornece cabeçalho; paginação discreta no rodapé.
  for index,s in enumerate(doc.sections):
   if index:continue
   s.footer.is_linked_to_previous=False
   p=s.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
   field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
  destino=RAIZ/'07-relatorio/relatorio.docx';destino.parent.mkdir(exist_ok=True)
  doc.save(destino)
  print(destino)

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--referencia',type=Path)
 executar(parser.parse_args().referencia)
