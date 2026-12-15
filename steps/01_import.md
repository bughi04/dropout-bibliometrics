# Step 01 — Import into bibliometrix

| | |
|---|---|
| **Script** | `scripts/01_import.R` |
| **Input** | `data/raw/openalex_dropout_2015_2024.json.gz` |
| **Output** | `data/work/works_list.RData`, `data/work/M_raw.rds` (bibliometrix data frame, 618 rows), `output/tables/retrieval_by_year.csv` |
| **Run** | `Rscript scripts/01_import.R` |

## What it does

1. Reads the OpenAlex JSON snapshot with `jsonlite` (the file is gzip-compressed; the script
   decompresses it on the fly).
2. Saves the list of works in an `.RData` file, the format bibliometrix expects for API data.
3. Converts it with `bibliometrix::convert2df(file, dbsource = "openalex_api")`. This creates
   the standard bibliometrix data frame `M`: one row per document, one column per field tag.
4. Writes the number of records per publication year as a reference value.

## Field mapping (OpenAlex → bibliometrix)

| Tag | Meaning | From OpenAlex |
|---|---|---|
| `AU` | authors (short form, e.g. `KEMPER L`) | `authorships[].author.display_name` |
| `C1`, `AU_UN` | affiliations | `authorships[].institutions[].display_name` |
| `AU_CO` | countries | `authorships[].countries` |
| `TI`, `AB` | title, abstract | `title`, `abstract_inverted_index` (rebuilt) |
| `SO` | source | `primary_location.source.display_name` |
| `PY`, `TC` | year, citations | `publication_year`, `cited_by_count` |
| `DE` | author keywords | `keywords[].display_name` (assigned by OpenAlex) |
| `ID` | Keywords Plus | `concepts` with score ≥ 0.5 |
| `CR` | cited references | `referenced_works` (IDs; turned into strings in step 05) |

## Note on locale

Run R with a UTF-8 locale (`LC_ALL=C.UTF-8`, set by `run_all.sh`). Otherwise R may write accented
names as `<U+00F3>`, and "Fernández" and "Fernandez" become different authors.
