# Modelo e reprodução do Word

O único relatório Word entregue é `07-relatorio/relatorio.docx`. Seu conteúdo procede de `relatorio.tex`, `referencias.bib`, das seis figuras e da coleção SPARQL, com texto, referências, tabelas e consultas editáveis. As figuras mantêm as fontes editáveis distribuídas. O PDF LaTeX permanece em `07-relatorio/relatorio.pdf`; a paginação dos dois formatos é independente.

O enunciado aponta para o pacote [CEURART](https://ceur-ws.org/Vol-XXX/CEURART.zip). O pacote consultado em 06/12/2026 fornece `CEUR-Template-1col.odt`, preservado nesta pasta. Criamos o relatório Word a partir desse modelo, convertido com LibreOffice para DOCX temporário, e preservamos seus estilos e suas margens A4 em coluna simples. Não foi criado um segundo relatório Word nem uma versão no Overleaf. O modelo ODT não é o relatório final.

Para reproduzir, instale LibreOffice, Pandoc com citeproc, Poppler (`pdftoppm`), as fontes Libertinus e DejaVu Sans Mono e os pacotes Python `python-docx`, `lxml` e `Pillow`. Na raiz do projeto:

```bash
python3 02-documentacao/relatorio/gerar_word.py
```

A conversão usa o modelo local, sem baixar arquivos. `--referencia CAMINHO.docx` permite reutilizar uma conversão do mesmo ODT. O estilo de referências numéricas está em `numerico.csl`. Não altere o modelo de referência para corrigir o conteúdo do relatório: altere as fontes do projeto e regenere. O campo de página é atualizado ao abrir no Word; a renderização verificada usa LibreOffice. As figuras preservam os rótulos dos diagramas originais, e a terceira figura ocupa uma seção em paisagem como no PDF.
