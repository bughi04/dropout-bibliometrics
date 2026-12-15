# Step 07 — SYNTHESIS analyses (biblioshiny: Conceptual, Intellectual, Social structure)

| | |
|---|---|
| **Script** | `scripts/07_synthesis.R` |
| **Input** | `data/work/M_clean.rds` |
| **Output** | `output/tables/*.csv`, `output/figures/bib_*.png` (the original bibliometrix plots), `data/work/{thematic_map,thematic_evolution,coupling,hist}.rds` |
| **Run** | `Rscript scripts/07_synthesis.R` |

## Settings that apply to all analyses

* **Seed.** `set.seed(2026)`: Louvain clustering has a random component; the seed makes the
  clusters identical on every run.
* **Keyword field.** The cleaned OpenAlex keywords (`DE`). Keywords Plus (`ID`, OpenAlex
  concepts) are too broad (*psychology*, *computer science*).
* **Query terms removed.** *STUDENT RETENTION, STUDENT DROPOUT PREDICTION, HIGHER EDUCATION,
  UNIVERSITY DROPOUT, SCHOOL DROPOUT, STUDENT ATTRITION, UNIVERSITY STUDENTS, UNDERGRADUATE
  STUDENTS* occur in almost every record and link everything with everything. They are removed
  from the thematic map, thematic evolution and factorial analysis (kept in the co-occurrence
  network). List: `output/tables/removed_query_terms.txt`.
* **Clustering.** Louvain on association-strength–normalised networks. The default *walktrap*
  gave one giant cluster.
* **Countries.** Taken directly from OpenAlex (`AU_CO`). bibliometrix's text extraction of
  countries (`metaTagExtraction`) was not used: it matched "OMAN" inside "ROMANIA".

## Analyses

| biblioshiny | Function and parameters | Main output | Reference value |
|---|---|---|---|
| Documents → Trend topics | `fieldByYear(DE, min.freq = 5, n.items = 3)` | `trend_topics.csv` | |
| Conceptual → Co-occurrence network | `biblioNetwork(co-occurrences, author_keywords)`, `networkPlot(n = 40, louvain, edges.min = 2)` | `cooccurrence_clusters.csv` | 3 clusters |
| Conceptual → Thematic map | `thematicMap(DE, n = 200, minfreq = 4, louvain)` | `thematic_map_clusters.csv`, `thematic_map_words.csv` | 9 themes; largest *at-risk students* (671 occurrences) |
| Conceptual → Thematic evolution | `thematicEvolution(DE, years = c(2019, 2022), n = 200, minFreq = 3)` | `thematic_evolution_*.csv` | *decision tree* → *random forest*, inclusion 0.41 |
| Conceptual → Factorial analysis | `conceptualStructure(MCA, minDegree = 10, clust = 4)` | `factorial_terms.csv` | Dim 1 46.17 %, Dim 2 21.24 % |
| Intellectual → Co-citation network | `biblioNetwork(co-citation, references)`, `networkPlot(n = 30, louvain, edges.min = 3)` | `cocitation_clusters.csv` | 4 clusters, hub Tinto 1975 |
| Intellectual → Historiograph | `histNetwork()`, `histPlot(n = 20)` | `historiograph_top.csv` | 20 nodes, 16 links |
| Social → Countries' collaboration | `biblioNetwork(collaboration, countries)`, `networkPlot(n = 35, louvain)` | `country_collab_pairs.csv`, `country_collab_clusters.csv` | 5 clusters; strongest pairs 4 papers |
| Social → Authors' collaboration | `biblioNetwork(collaboration, authors)` + `igraph::components` | printed | 497 components, largest 26 authors |
| Clustering by coupling | `couplingMap(documents, CR, n = 300, minfreq = 2, impact = local)` | `coupling_clusters.csv`, `coupling_documents.csv` | 3 clusters: 143 / 143 / 14 documents |
| Documents → Reference spectroscopy | `rpys(timespan = c(1960, 2024))` | `rpys.csv` | peaks 1975 (+144), 2001 (+129), 2009–10 |

## Tabs that were not used, and why

* *Three-field plot*, *word cloud*, *tree map*: they repeat the keyword frequencies.
* *Most global cited documents*: rewards general papers outside the field; local citations are used instead.
* *Countries' collaboration world map*: same information as the country network.
