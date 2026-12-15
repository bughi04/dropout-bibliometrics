# Step 05 — Apply the cleaning and build the cited references

| | |
|---|---|
| **Script** | `scripts/05_apply_cleaning.R` |
| **Input** | `data/work/M_screened.rds`, `data/clean/*.csv`, `openrefine/input/authors.csv`, `data/raw/openalex_cited_references.json.gz` |
| **Output** | `data/work/M_clean.rds` (the final dataset: 588 records), `data/work/ref_lookup.rds` |
| **Run** | `Rscript scripts/05_apply_cleaning.R` |

## What it does

1. **Keywords (`DE`).** Rebuilds each record's keyword list from `keywords_clean.csv`, removing a
   keyword that appears twice in one record after merging (e.g. *XGBoost* and *gradient boosting*
   both become *BOOSTING*).
2. **Affiliations (`C1`, `AU_UN`).** Rebuilt from `affiliations_clean.csv`.
3. **Authors (`AU`).** When OpenRefine merged two spellings of a full name, the bibliometrix short
   form of the variant is replaced by the short form of the canonical name, at the same position
   in the author list. Five short forms change, e.g. `MENCHACA JL` → `LARIA-MENCHACA J`.
4. **Cited references (`CR`).** bibliometrix's OpenAlex import stores references as work IDs.
   Each ID is replaced by a readable reference string built with bibliometrix's own internal
   function `build_single_cr()` from the cited-works file:
   `W2162897826` → `TINTO V, 1975, REV EDUC RES, V45, P89, DOI 10.3102/00346543045001089`.
   The IDs are kept in a new column `CRids`, which the historiograph uses to match citations
   inside the dataset.

## Reference values

* 588 records, 1,966 distinct keywords.
* 19,413 citations to 13,202 distinct cited works.
