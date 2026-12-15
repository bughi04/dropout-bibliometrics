# Step 00 — Data retrieval from OpenAlex

| | |
|---|---|
| **Script** | `scripts/00_download_openalex.py` (optional: the study uses the frozen snapshot) |
| **Input** | the search query below |
| **Output** | `data/raw/openalex_dropout_2015_2024.json.gz` (618 works, all fields), `data/raw/openalex_cited_references.json.gz` (13,264 cited works) |
| **Run** | `python scripts/00_download_openalex.py --out data/raw_refresh` |

## Why OpenAlex

OpenAlex is an open index of scholarly works (CC0 licence). Unlike Scopus or Web of Science,
its data may be redistributed, so the **complete raw data of the study is in this repository**
and anyone can rerun every later step on exactly the same records. bibliometrix reads OpenAlex
API data directly (`convert2df(..., dbsource = "openalex_api")`).

## The query

The keywords come from a keyword matrix checked against four controlled vocabularies
(ERIC Thesaurus, UNESCO Thesaurus, ACM CCS 2012, IEEE Taxonomy); see the paper, Table I.
Three concept blocks are combined with AND: the **outcome** (dropout), the **method**
(prediction / machine learning) and the **population** (higher education).

```text
filter=
  publication_year:2015-2024,
  language:en,
  type:article|review|book-chapter,
  title.search:(dropout OR "drop-out" OR attrition OR "at-risk student" OR "student retention")
               NOT (patient OR patients OR therapy OR treatment OR employee OR employees OR trial OR clinic),
  title_and_abstract.search:("machine learning" OR "deep learning" OR "data mining" OR "early warning"
               OR "learning analytics" OR prediction OR predictive OR classification)
               AND (university OR "higher education" OR college OR undergraduate OR "tertiary education")
               NOT MOOC NOT MOOCs
```

The `NOT` terms in the title remove medical "dropout" (patients, trials), workforce
attrition and MOOC studies, which are a different population.

## How the data was retrieved

* **Works.** One request series per publication year (2015, …, 2024), with
  cursor paging (`cursor=*`, then `meta.next_cursor`) and 200 records per page. Every field of
  every work is kept: authors with institutions and countries, source, keywords, concepts,
  citation counts and `referenced_works`.
* **Cited works.** OpenAlex gives references only as work IDs (`W2162897826`). bibliometrix needs
  readable reference strings (`TINTO V, 1975, REV EDUC RES, V45, P89`) for co-citation, so all
  distinct referenced IDs were fetched in batches of 100 (`filter=openalex:W1|W2|…`) and only the
  fields needed for a reference string were kept (first three authors, year, source, volume,
  first page, DOI, title).

The snapshot used in the study was downloaded on **2 December 2026, 09:35 UTC** through the
OpenAlex API (from a browser session, because the course computer could not reach the API
directly). `00_download_openalex.py` sends the same requests.

## Reference values (as retrieved)

| Year | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Records | 36 | 29 | 35 | 45 | 62 | 72 | 60 | 78 | 96 | 105 | **618** |

* 548 of the 618 records have an abstract, 533 have a reference list.
* The 618 records cite 13,634 distinct OpenAlex IDs; the API returned 13,264 of them (the other
  370 IDs no longer resolve, usually because OpenAlex merged or removed the work).
* After screening, the 588 included records hold 19,413 citations to 13,202 distinct works.
* The same query returned **588** records on 10 November 2026: OpenAlex adds and re-indexes works
  every day. A fresh download will therefore **not** give exactly these numbers; compare it with
  `reference_values/retrieval_by_year.csv` to see how much it changed.

## Testing

The download logic (year split, cursor paging, reference batches, output format) is tested
without network access by `tests/test_download_mock.py`, which serves the snapshot through a
local mock of the OpenAlex API and checks that the script rebuilds the same 618 works and the
same cited works.
