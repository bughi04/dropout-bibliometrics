# Step 02 — Screening and duplicates

| | |
|---|---|
| **Script** | `scripts/02_screen.R` |
| **Input** | `data/work/M_raw.rds` (618 records) |
| **Output** | `data/work/M_screened.rds` (588 records), `output/tables/screening_excluded.csv` (30 rows, with reasons), `output/tables/prisma_counts.csv` |
| **Run** | `Rscript scripts/02_screen.R` |

## Title screening (23 records removed)

The language filter and the `NOT` terms of the query are not perfect, so every title is
checked with three regular expressions (case-insensitive). The rules are written in the script,
so anyone can see and change them.

| Reason | Rule (examples of matched words) | Records |
|---|---|---|
| non-English title | Indonesian/Spanish/Portuguese words: *prediksi, mahasiswa, klasifikasi, deserción, evasão* | 9 |
| off-topic | *panel attrition, sample attrition, language attrition, workforce, calcium, older women* | 8 |
| school-level only | *high school dropouts, secondary level, vocational high school* | 6 |

The full list of excluded records with their titles is in `output/tables/screening_excluded.csv`.

## Duplicates (7 records removed)

Some works are indexed twice in OpenAlex with two IDs: a repository copy and the published
version, or the same chapter in two collections. They were found by comparing normalised titles
and checked by hand. For each pair, the record with more citations and a reference list was kept.
The seven pairs are listed in the script (`dups` table), for example `W4254125197` → kept
`W2981531455`.

## PRISMA 2020 counts

| Stage | n |
|---|---|
| Records identified (OpenAlex) | 618 |
| Duplicates removed | 7 |
| Records screened (title) | 611 |
| Records excluded | 23 (9 non-English, 8 off-topic, 6 school-level) |
| Studies included in the bibliometric analysis | **588** |

A bibliometric study analyses metadata, so there is no full-text retrieval or eligibility stage;
the PRISMA flow diagram on the website therefore ends at "included".
