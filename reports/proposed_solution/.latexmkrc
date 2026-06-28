# .latexmkrc — proposed_solution_slides.tex
# Bật chế độ dịch bằng XeLaTeX
$pdf_mode = 5;

# Gom tất cả file đầu ra vào thư mục "build"
$out_dir = 'build';

# (Tùy chọn) Tự động dọn dẹp các file rác không cần thiết sau khi dịch xong
$clean_ext = "pax %R-blx.bib %R.bbl %R.run.xml";
