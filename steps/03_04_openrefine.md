# Steps 03–04 — Data cleaning with OpenRefine

| | |
|---|---|
| **Scripts** | `scripts/03_export_openrefine.R`, `scripts/start_openrefine.sh`, `scripts/04_openrefine_clean.py` (uses `scripts/orefine.py`) |
| **Input** | `data/work/M_screened.rds`, `openrefine/thesaurus_keywords.csv` (hand-made) |
| **Output** | `data/clean/{keywords,authors,affiliations,sources}_clean.csv`, `openrefine/history/*_operations.json`, `openrefine/cluster_decisions.csv`, `openrefine/cleaning_summary.csv`, `openrefine/bibliometrix_synonyms_keywords.txt` |
| **Run** | `Rscript scripts/03_export_openrefine.R && bash scripts/start_openrefine.sh && python scripts/04_openrefine_clean.py` |

## Why clean

bibliometrix counts strings. "random forest" and "random forest comparison", or "Julio Laria
Menchaca" and "Julio Laria-Menchaca", are different strings, so without cleaning one concept or
one person is split into several weak nodes in every network.

## Step 03: one long table per field

bibliometrix stores multi-valued fields as one cell separated by `;`. OpenRefine works best with
one value per row, so the script writes four CSV files to `openrefine/input/`:

| File | Rows | Columns |
|---|---|---|
| `keywords.csv` | 4,993 | `record_id`, `value` |
| `authors.csv` | 1,851 | `record_id`, `position`, `value` (full name), `au_form` (bibliometrix short form) |
| `affiliations.csv` | 1,749 | `record_id`, `value` |
| `sources.csv` | 576 | `record_id`, `value` |

## Step 04: OpenRefine, scripted

OpenRefine 3.10 runs as a local server (`start_openrefine.sh`, port 3333). The Python script
talks to it through its HTTP API, which is what the OpenRefine web interface itself uses, so
every action is recorded in the project history exactly as if it had been clicked. For each
field:

1. **Create a project** from the CSV.
2. **Common transforms:** `value.trim()` and collapse repeated white space.
3. **Cluster** with the four methods of *Edit cells → Cluster and edit*:
   key collision with `fingerprint`, `ngram-fingerprint` (n = 2) and `metaphone3`, and nearest
   neighbour with `levenshtein` (radius 1).
4. **Decide** on every proposed cluster. A cluster is merged only when its values are the same
   entity: the same concept in the thesaurus, or the same person (same co-authors, institution or
   paper). Every decision is written to `openrefine/cluster_decisions.csv`.
5. **Mass edit:** apply the accepted merges and the keyword thesaurus.
6. **Export** the cleaned table to `data/clean/` and the **operation history** to
   `openrefine/history/<field>_operations.json`.

### The keyword thesaurus

`openrefine/thesaurus_keywords.csv` maps 97 variants to 20 canonical terms (columns `variant`,
`canonical`, `group`). Examples:

| Canonical term | Variants |
|---|---|
| BOOSTING | gradient boosting, XGBoost, AdaBoost, LightGBM, CatBoost |
| NEURAL NETWORKS | deep learning, LSTM, CNN, deep neural network (16 variants) |
| CLASS IMBALANCE | SMOTE, synthetic minority oversampling |
| EXPLAINABLE AI | SHAP, interpretability, interpretable classifiers |

The same thesaurus is also exported in the bibliometrix/biblioshiny *synonyms* format
(`canonical;variant1;variant2`) as `openrefine/bibliometrix_synonyms_keywords.txt`.

## Results (reference values)

| Field | Rows | Distinct before | Distinct after | Cells changed | Clusters proposed / accepted |
|---|---|---|---|---|---|
| Keywords | 4,993 | 2,065 | 1,966 | 274 | 150 / 11 (+ thesaurus) |
| Authors | 1,851 | 1,678 | 1,673 | 5 | 22 / 9 |
| Affiliations | 1,749 | 650 | 648 | 10 | 44 / 1 |
| Sources | 576 | 421 | 421 | 0 | 27 / 0 |
| **Total** | | | | **289** | **243 / 21** |

Most rejected clusters join different concepts that sound alike, for example
*institutional factors* / *institutional support* (metaphone3) or *motivation* / *amotivation*
(Levenshtein). Pairs without enough evidence (*Jung Hun Lee* / *Jung-Hun Lee*: different papers
and institutions) were kept apart.

## Repeating the cleaning in the OpenRefine interface

1. Open OpenRefine, create a project from `openrefine/input/keywords.csv`.
2. *Undo / Redo → Apply…*, paste the content of `openrefine/history/keywords_operations.json`.
3. Export the result; it is identical to `data/clean/keywords_clean.csv`.

## Without OpenRefine

`data/clean/` is committed, so `SKIP_OPENREFINE=1 bash run_all.sh` reproduces every later step
without starting OpenRefine.
