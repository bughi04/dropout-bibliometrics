# Step 06 — Descriptive analyses (biblioshiny: Overview, Sources, Authors, Documents)

| | |
|---|---|
| **Script** | `scripts/06_descriptive.R` |
| **Input** | `data/work/M_clean.rds` |
| **Output** | `output/tables/*.csv` (see below), `output/figures/bib_bradford.png` |
| **Run** | `Rscript scripts/06_descriptive.R` |

Each biblioshiny menu item calls a bibliometrix function; the script calls the same functions.

| biblioshiny menu | Function | Output table |
|---|---|---|
| Overview → Main information | `biblioAnalysis()`, `summary()` | `main_information.csv`, `annual_production.csv` |
| Overview → Average citations per year | (computed: mean TC / years since publication) | `avg_citations_per_year.csv` |
| Sources → Most relevant sources | `summary()` | `most_relevant_sources.csv` |
| Sources → Bradford's law | `bradford()` | `bradford.csv`, `bib_bradford.png` |
| Sources → Local impact | `Hindex(field = "source")` | `source_local_impact.csv` |
| Authors → Most relevant authors | `summary()` | `most_relevant_authors.csv` |
| Authors → Lotka's law | `lotka()` | `lotka.csv` |
| Authors → Local impact | `Hindex(field = "author")` | `author_local_impact.csv` |
| Authors → Production over time | `authorProdOverTime()` | `author_prod_over_time.csv` |
| Affiliations | count of cleaned `AU_UN` | `most_relevant_affiliations.csv` |
| Countries (corresponding author) | `summary()` | `corresponding_author_countries.csv`, `most_cited_countries.csv` |
| Documents → Most local cited documents | `localCitations()` | `most_local_cited_documents.csv` |
| Documents → Most local cited references | `citations(field = "article")` | `most_local_cited_references.csv` |

## Reference values

| Indicator | Value |
|---|---|
| Documents / sources / authors | 588 / 421 / 1,663 |
| Annual growth rate | 13.87 % |
| Average citations per document | 35.83 |
| Co-authors per document / international co-authorship | 3.15 / 15.48 % |
| Bradford core (zone 1) | 56 sources, 194 documents |
| Lotka | 1,509 authors (90.6 %) with one document; β = 3.77 |
| Most locally cited document | Kemper et al. 2020 (LCS 29, GCS 267) |
| Most locally cited reference | Tinto 1975 (141 citing documents) |
