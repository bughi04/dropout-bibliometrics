"""11_check_reference_values.py -- compare a fresh run with the published reference values.

Extracts the key numbers of the study from output/ and openrefine/ (corpus size, cleaning,
main information, local citations, cluster memberships, thematic map, coupling, RPYS peaks)
and compares them with reference_values/key_values.json, which holds the values of the
published version (retrieval of 2 Dec 2026).

Usage (from the repository root):
    python scripts/11_check_reference_values.py           # compare, exit code 1 on mismatch
    python scripts/11_check_reference_values.py --freeze  # rewrite the reference file
"""
import csv, json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "output", "tables")
REF = os.path.join(ROOT, "reference_values", "key_values.json")


def rows(path):
    with open(path, encoding="utf-8") as f:
        return [{k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()} for r in csv.DictReader(f)]


def clusters(path):
    d = defaultdict(list)
    for r in rows(path):
        d[r["cluster"]].append(r["vertex"])
    return sorted(sorted(v) for v in d.values())


def extract():
    k = {}
    mi = {r["Description"]: r["Results"] for r in rows(os.path.join(T, "main_information.csv")) if r["Results"]}
    k["main_information"] = mi
    k["annual_production"] = {r["PY"]: int(r["n"]) for r in rows(os.path.join(T, "avg_citations_per_year.csv"))}
    ex = rows(os.path.join(T, "screening_excluded.csv"))
    k["screening_excluded"] = dict(sorted({r["reason"] if not r["reason"].startswith("duplicate") else "duplicate":
                                           sum(1 for x in ex if (x["reason"].startswith("duplicate") if r["reason"].startswith("duplicate") else x["reason"] == r["reason"]))
                                           for r in ex}.items()))
    k["cleaning_summary"] = rows(os.path.join(ROOT, "openrefine", "cleaning_summary.csv"))
    k["local_cited_documents_top10"] = [[r["Paper"].strip(", "), int(r["LCS"]), int(r["GCS"])]
                                        for r in rows(os.path.join(T, "most_local_cited_documents.csv"))[:10]]
    k["local_cited_references_top15"] = [[r["CR"].split(", DOI")[0], int(r["n"])]
                                         for r in rows(os.path.join(T, "most_local_cited_references.csv"))[:15]]
    k["cooccurrence_clusters"] = clusters(os.path.join(T, "cooccurrence_clusters.csv"))
    k["cocitation_clusters"] = clusters(os.path.join(T, "cocitation_clusters.csv"))
    k["country_clusters"] = clusters(os.path.join(T, "country_collab_clusters.csv"))
    k["thematic_map"] = sorted([r["name"], int(r["freq"]), int(r["rcentrality"]), int(r["rdensity"])]
                               for r in rows(os.path.join(T, "thematic_map_clusters.csv")))
    k["thematic_evolution_nodes"] = sorted([r["slice"], r["name"], int(r["freq"])]
                                           for r in rows(os.path.join(T, "thematic_evolution_nodes.csv")))
    k["coupling_clusters"] = sorted([int(r["freq"]), round(float(r["impact"]), 2)]
                                    for r in rows(os.path.join(T, "coupling_clusters.csv")))
    rp = [r for r in rows(os.path.join(T, "rpys.csv")) if int(r["Year"]) < 2015]
    k["rpys_top5"] = [[int(r["Year"]), int(r["Citations"]), int(r["diffMedian5"])]
                      for r in sorted(rp, key=lambda r: -int(r["diffMedian5"]))[:5]]
    return k


def main():
    cur = extract()
    if "--freeze" in sys.argv:
        os.makedirs(os.path.dirname(REF), exist_ok=True)
        with open(REF, "w", encoding="utf-8") as f:
            json.dump(cur, f, indent=1, ensure_ascii=False)
        print("reference values written to", os.path.relpath(REF, ROOT))
        return 0
    with open(REF, encoding="utf-8") as f:
        ref = json.load(f)
    bad = 0
    for key in ref:
        same = json.dumps(ref[key], sort_keys=True) == json.dumps(cur.get(key), sort_keys=True)
        print(f"  {'PASS' if same else 'FAIL'}  {key}")
        bad += not same
    print(f"{len(ref) - bad} of {len(ref)} checks match the published reference values")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
