# Output PDF and all auxiliary files into build/ (keeps project root clean).
$out_dir = 'build';

# XeLaTeX for Vietnamese (polyglossia + Arial).
$pdf_mode = 5;
$pdflatex = 'xelatex -interaction=nonstopmode -synctex=1 %O %S';

# Bibliography with natbib + out_dir.
$bibtex_use = 2;

$clean_ext = 'synctex.gz synctex.gz(busy) run.xml bbl blg';
