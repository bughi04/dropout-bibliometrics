# What does research on university dropout prediction look like?

A reproducible bibliometric (science-mapping) study of **588 OpenAlex documents, 2015–2024**,
cleaned with **OpenRefine** and analysed with **bibliometrix**. It is the literature groundwork
for the project *"Can enrollment data alone predict university dropout?"*.

**Website with the findings:** https://bughi04.github.io/dropout-bibliometrics/
**Paper (IEEE conference format):** [`paper/report.pdf`](paper/report.pdf)

Bogdan Mitroi · Faculty of Computer Science, West University of Timișoara · Methodology of Research, 2026

![Graphical abstract](graphical_abstract/graphical_abstract.png)

## Highlights

1. A cleaned OpenAlex corpus of 588 papers maps research on university dropout prediction, 2015–2024.
2. Methods moved from single decision trees to random forests, boosting and explainable AI.
3. Tinto's 1975 retention theory is still the hub of the field: 24% of the papers cite it.
4. Only 2 of 588 titles mention pre-enrollment data: prediction at enrollment is under-explored.
5. A small "timing and data" research front (14 papers) has the highest local impact (3.50).

## Reproduce everything

```bash
git clone https://github.com/bughi04/dropout-bibliometrics.git
cd dropout-bibliometrics

# R 4.5.3 + bibliometrix 5.6.0 + OpenRefine 3.10.1 + Quarto (conda-forge, pinned)
conda env create -f environment.yml
conda activate dropout-biblio
Rscript setup/install_r_extras.R        # PRISMA2020 (not on conda-forge)

# Python part (OpenRefine API client, figures, optional download)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

bash run_all.sh                         # ~3 min; last line: "13 of 13 checks match ..."
```

* `SKIP_OPENREFINE=1 bash run_all.sh` skips the OpenRefine step and uses the committed
  `data/clean/`.
* `quarto render` rebuilds the website into `docs/`.
* `cd paper && python build_tex.py && pdflatex report.tex && pdflatex report.tex` rebuilds the paper.
* `python tests/test_download_mock.py` tests the OpenAlex download script offline.

**Tested** on 15 Dec 2026 (Linux x86-64): the conda environment and the Python venv were created
from scratch from these files and the full pipeline, OpenRefine included, regenerated every
result byte-for-byte (log: [`reference_values/test_run_2026-12-15.log`](reference_values/test_run_2026-12-15.log)).

## The pipeline

Every step has a Markdown file in [`steps/`](steps/) with its inputs, outputs, what it does,
why, and its reference values.

| Step | Script | What it does | Details |
|---|---|---|---|
| 00 | `scripts/00_download_openalex.py` | *optional* fresh download from the OpenAlex API | [00_data_retrieval.md](steps/00_data_retrieval.md) |
| 01 | `scripts/01_import.R` | OpenAlex JSON → bibliometrix data frame (`convert2df`) | [01_import.md](steps/01_import.md) |
| 02 | `scripts/02_screen.R` | title screening, duplicates, PRISMA counts | [02_screening.md](steps/02_screening.md) |
| 03–04 | `scripts/03_export_openrefine.R`, `scripts/04_openrefine_clean.py` | OpenRefine clustering, decisions, thesaurus, operation history | [03_04_openrefine.md](steps/03_04_openrefine.md) |
| 05 | `scripts/05_apply_cleaning.R` | cleaned fields back into bibliometrix, reference strings | [05_apply_cleaning.md](steps/05_apply_cleaning.md) |
| 06 | `scripts/06_descriptive.R` | Overview, Sources, Authors, Documents | [06_descriptive.md](steps/06_descriptive.md) |
| 07 | `scripts/07_synthesis.R` | SYNTHESIS: conceptual, intellectual, social structure, coupling | [07_synthesis.md](steps/07_synthesis.md) |
| 08–10 | `scripts/08_export_figdata.R`, `09_make_figures.py`, `10_make_pgfdata.py` | redrawn figures, pgfplots data | [08_10_figures.md](steps/08_10_figures.md) |
| 11 | `scripts/11_check_reference_values.py` | compare with the published reference values | [11_reference_values.md](steps/11_reference_values.md) |
| 12 | `scripts/12_prisma_flow.R` | PRISMA 2020 flow diagram (PRISMA2020 package) | [02_screening.md](steps/02_screening.md) |

## Data and reference values

| | |
|---|---|
| Database | OpenAlex (CC0 licence: the raw data can be shared and is in `data/raw/`) |
| Retrieved | 2 December 2026, 09:35 UTC, through the OpenAlex API |
| Query | outcome (dropout, attrition, retention …) AND method (machine learning, prediction …) AND population (university, higher education …), 2015–2024, English; full text in [steps/00](steps/00_data_retrieval.md) |
| Records | 618 identified → 7 duplicates → 611 screened → 23 excluded → **588 included** |
| Cited works | 13,264 (to build reference strings for co-citation) |

The same query returns different numbers on other days (588 on 10 Nov 2026), because OpenAlex is
updated continuously. The analysis is therefore reproduced from the frozen snapshot, and
`reference_values/` records what it gave: `retrieval_by_year.csv`, `prisma_counts.csv` and
`key_values.json` (checked automatically by step 11).

## Repository structure

```text
data/raw/            OpenAlex snapshot (JSON.gz)            data/clean/    OpenRefine output
scripts/             pipeline steps 00–12                    steps/         one .md per step
openrefine/          thesaurus, decisions, histories         output/        tables and figures
reference_values/    published values + test log             paper/         LaTeX paper + PDF
graphical_abstract/  TikZ graphical abstract + highlights   tests/         download test
index.qmd, site/     Quarto website source                   docs/          rendered website
environment.yml      conda environment                       requirements.txt  Python venv
```

## Licence

Code: MIT (see `LICENSE`). Data in `data/`: OpenAlex, CC0. Text and figures: CC BY 4.0.
