# Steps 08–10 — Figures for the paper and the website

| | |
|---|---|
| **Scripts** | `scripts/08_export_figdata.R`, `scripts/09_make_figures.py`, `scripts/10_make_pgfdata.py` |
| **Input** | `data/work/*.rds`, `output/tables/*.csv` |
| **Output** | `output/figdata/*.csv` (nodes, edges, clusters), `output/figures/fig_*.pdf` and `fig_*.png`, `output/figdata/pgf_*.tex` |
| **Run** | `Rscript scripts/08_export_figdata.R && python scripts/09_make_figures.py && python scripts/10_make_pgfdata.py` |

## Why the figures are redrawn

The plots bibliometrix draws (kept in `output/figures/bib_*.png`) have overlapping labels and
small text at paper size. They are redrawn, **without recomputing anything**:

* **Step 08** exports the data behind each bibliometrix plot: the nodes, links and the clusters
  exactly as `networkPlot()` returned them (co-occurrence, co-citation, countries), and the
  20 documents and citation links of the historiograph. Reference labels are shortened with a
  regular expression (`TINTO V, 1975, REV EDUC RES…` → `Tinto 1975`).
* **Step 09** draws the networks, the thematic map, the factorial map, the historiograph and
  the thematic evolution (Sankey diagram) with matplotlib, networkx and adjustText. The
  Okabe–Ito colour-blind-safe palette is used, and every cluster is also labelled in text.
  Each figure is written as PDF (paper) and PNG (website).
* **Step 10** writes the coordinates of the simple charts (annual production, Bradford, Lotka,
  affiliations, countries, trend topics, RPYS) as pgfplots snippets, which `paper/build_tex.py`
  inlines into the LaTeX paper.

## Building the paper

```bash
cd paper
python build_tex.py          # inlines output/figdata/pgf_*.tex into report.tex
pdflatex report.tex && pdflatex report.tex
```

Needs a LaTeX distribution with IEEEtran, TikZ and pgfplots (TeX Live: `texlive-publishers`,
`texlive-pictures`, `texlive-latex-extra`; or TinyTeX).
