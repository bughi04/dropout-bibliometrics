"""00_download_openalex.py -- download the corpus and its cited works from the OpenAlex API.

The study itself uses the frozen snapshot in data/raw/ (retrieved on 2 Dec 2026), so this
step is OPTIONAL: run it only to refresh the data. OpenAlex changes every day, so a new
download gives slightly different numbers (see reference_values/retrieval_by_year.csv).

Usage (from the repository root):
    python scripts/00_download_openalex.py                 # writes to data/raw_refresh/
    python scripts/00_download_openalex.py --out data/raw   # replaces the snapshot

Optional environment variables:
    OPENALEX_MAILTO   your e-mail, sent as mailto= (OpenAlex "polite pool")
    OPENALEX_API_KEY  an OpenAlex API key, sent as api_key=
"""
import argparse, datetime, gzip, json, os, sys, time

import requests

API = "https://api.openalex.org/works"
YEARS = range(2015, 2025)

# The search query (identical to the one in the reports). One request series per year.
QUERY = ('language:en,type:article|review|book-chapter,'
         'title.search:(dropout OR "drop-out" OR attrition OR "at-risk student" OR "student retention") '
         'NOT (patient OR patients OR therapy OR treatment OR employee OR employees OR trial OR clinic),'
         'title_and_abstract.search:("machine learning" OR "deep learning" OR "data mining" OR '
         '"early warning" OR "learning analytics" OR prediction OR predictive OR classification) AND '
         '(university OR "higher education" OR college OR undergraduate OR "tertiary education") '
         'NOT MOOC NOT MOOCs')
REF_FIELDS = "id,doi,display_name,publication_year,type,authorships,primary_location,biblio"


def params(extra):
    p = dict(extra)
    if os.environ.get("OPENALEX_MAILTO"):
        p["mailto"] = os.environ["OPENALEX_MAILTO"]
    if os.environ.get("OPENALEX_API_KEY"):
        p["api_key"] = os.environ["OPENALEX_API_KEY"]
    return p


def get(session, url, p, tries=5):
    for i in range(tries):
        r = session.get(url, params=params(p), timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(2 ** i)
            continue
        r.raise_for_status()
    r.raise_for_status()


def fetch_works(session, api=API):
    works = []
    for year in YEARS:
        cursor, n_year = "*", 0
        while cursor:
            page = get(session, api, {"filter": f"publication_year:{year},{QUERY}",
                                      "per-page": 200, "cursor": cursor})
            works += page["results"]
            n_year += len(page["results"])
            cursor = page["meta"].get("next_cursor") if page["results"] else None
        print(f"  {year}: {n_year} works", flush=True)
    return works


def slim_reference(w):
    """Keep only what bibliometrix needs to write a cited-reference string."""
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
    return {"id": w["id"], "doi": w.get("doi"), "display_name": w.get("display_name"),
            "publication_year": w.get("publication_year"), "type": w.get("type"),
            "authorships": [{"author": {"display_name": (a.get("author") or {}).get("display_name")}}
                            for a in (w.get("authorships") or [])[:3]],
            "primary_location": {"source": {"display_name": src}},
            "biblio": {k: (w.get("biblio") or {}).get(k) for k in ("volume", "first_page")}}


def fetch_references(session, works, api=API, batch=100):
    ids = sorted({r.rsplit("/", 1)[-1] for w in works for r in (w.get("referenced_works") or [])})
    print(f"  {len(ids)} distinct cited works", flush=True)
    out = []
    for i in range(0, len(ids), batch):
        chunk = ids[i:i + batch]
        page = get(session, api, {"filter": "openalex:" + "|".join(chunk),
                                  "per-page": batch, "select": REF_FIELDS})
        out += [slim_reference(w) for w in page["results"]]
    return out


def write_gz(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


def main(argv=None, api=API):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="data/raw_refresh", help="output folder (default: data/raw_refresh)")
    a = ap.parse_args(argv)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    s = requests.Session()
    print("Downloading works ...", flush=True)
    works = fetch_works(s, api)
    write_gz(os.path.join(a.out, "openalex_dropout_2015_2024.json.gz"),
             {"retrieved": now, "query": "publication_year:2015-2024," + QUERY,
              "source": "OpenAlex API", "results": works})
    print("Downloading cited works ...", flush=True)
    refs = fetch_references(s, works, api)
    write_gz(os.path.join(a.out, "openalex_cited_references.json.gz"),
             {"retrieved": now, "source": "OpenAlex API, works cited by openalex_dropout_2015_2024.json",
              "results": refs})
    print(f"Done: {len(works)} works, {len(refs)} cited works -> {a.out}/")


if __name__ == "__main__":
    sys.exit(main())
