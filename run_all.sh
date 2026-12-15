#!/usr/bin/env bash
# run_all.sh -- reproduce every result of the study from the data snapshot in data/raw/.
#
#   conda activate dropout-biblio && source .venv/bin/activate
#   bash run_all.sh                  # full run, OpenRefine included (about 5-10 minutes)
#   SKIP_OPENREFINE=1 bash run_all.sh  # reuse the committed OpenRefine output in data/clean/
#
# Every step is described in steps/*.md. The last step compares the new results with
# reference_values/key_values.json and fails if anything differs.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL="${LC_ALL:-C.UTF-8}"   # keeps accented names (Fernández, Tübingen) intact in R
step() { echo; echo "=== $1"; }

step "01 import OpenAlex JSON into bibliometrix";  Rscript scripts/01_import.R
step "02 title screening and duplicates";           Rscript scripts/02_screen.R
step "03 export fields for OpenRefine";              Rscript scripts/03_export_openrefine.R
if [ "${SKIP_OPENREFINE:-0}" = "1" ]; then
  step "04 OpenRefine cleaning: SKIPPED, using committed data/clean/"
else
  step "04 OpenRefine cleaning"
  bash scripts/start_openrefine.sh
  python scripts/04_openrefine_clean.py
fi
step "05 apply cleaning, build cited references";   Rscript scripts/05_apply_cleaning.R
step "06 descriptive analyses";                     Rscript scripts/06_descriptive.R
step "07 SYNTHESIS analyses";                       Rscript scripts/07_synthesis.R
step "08 export network data for figures";          Rscript scripts/08_export_figdata.R
step "09 redraw figures";                           python scripts/09_make_figures.py
step "10 pgfplots data for the paper";              python scripts/10_make_pgfdata.py
if Rscript -e 'quit(status = !requireNamespace("PRISMA2020", quietly = TRUE))' >/dev/null 2>&1; then
  step "12 PRISMA 2020 flow diagram";               Rscript scripts/12_prisma_flow.R
else
  step "12 PRISMA flow diagram: SKIPPED (run Rscript setup/install_r_extras.R first)"
fi
step "11 compare with reference values";            python scripts/11_check_reference_values.py
