"""Inline the pgfplots data (output/figdata/pgf_*.tex, from scripts/10_make_pgfdata.py) into report.tex.
Usage (from paper/):  python build_tex.py && pdflatex report.tex && pdflatex report.tex"""
import re, pathlib
here = pathlib.Path(__file__).parent
src = (here / "report_src.tex").read_text(encoding="utf-8")
out = re.sub(r"\\input\{(\.\./output/figdata/pgf_[a-z_]+\.tex)\}",
             lambda m: (here / m.group(1)).read_text(encoding="utf-8").strip(), src)
(here / "report.tex").write_text(out, encoding="utf-8")
print("inlined", len(re.findall(r"\\input\{\.\./output/figdata/pgf_", src)), "data files")
