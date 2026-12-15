# Step 11 — Check against the reference values

| | |
|---|---|
| **Script** | `scripts/11_check_reference_values.py` |
| **Input** | `output/tables/*.csv`, `openrefine/cleaning_summary.csv`, `reference_values/key_values.json` |
| **Output** | PASS / FAIL per check; exit code 1 if anything differs |
| **Run** | `python scripts/11_check_reference_values.py` |

`reference_values/key_values.json` holds the key numbers of the published version (data
retrieved 2 Dec 2026). After a run, the script extracts the same numbers again and compares
them:

| Check | What is compared |
|---|---|
| `main_information` | every row of the bibliometrix main-information table |
| `annual_production` | documents per year after screening |
| `screening_excluded` | records removed per reason |
| `cleaning_summary` | OpenRefine rows, distinct values, cells changed, clusters per method |
| `local_cited_documents_top10` | the 10 most locally cited documents with LCS and GCS |
| `local_cited_references_top15` | the 15 most cited references with counts |
| `cooccurrence_clusters`, `cocitation_clusters`, `country_clusters` | cluster memberships |
| `thematic_map` | theme names, sizes, centrality and density ranks |
| `thematic_evolution_nodes` | themes of each period and their sizes |
| `coupling_clusters` | coupling cluster sizes and local impact |
| `rpys_top5` | the five strongest RPYS peaks |

A full run from the snapshot in a fresh environment (15 Dec 2026) gave **13 of 13 PASS**.
If you refresh the data with step 00, the checks are expected to fail, because OpenAlex has
changed; the report then shows which parts of the study moved.
