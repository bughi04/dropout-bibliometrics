"""04_openrefine_clean.py -- clean the four bibliometric fields in OpenRefine.

Steps (same as in the GUI, but scripted and logged):
 1. create one OpenRefine project per field (keywords, authors, affiliations, sources)
 2. common transforms: trim + collapse whitespace
 3. Cluster & edit with four methods: key collision (fingerprint, n-gram fingerprint,
    metaphone3) and nearest neighbour (Levenshtein, radius 1)
 4. every proposed cluster is logged with an accept / reject decision
 5. accepted merges + the keyword thesaurus are applied as mass edits
 6. cleaned tables and each project's operation history (JSON, re-usable in the
    OpenRefine GUI via Undo/Redo > Apply) are exported
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orefine as o

# work inside <repo>/openrefine, whatever the current directory is
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(ROOT, "openrefine"))
os.makedirs("history", exist_ok=True)
os.makedirs("../data/clean", exist_ok=True)

METHODS = [("binning", "fingerprint", {}),
           ("binning", "ngram-fingerprint", {"ngram-size": 2}),
           ("binning", "metaphone3", {}),
           ("knn", "levenshtein", {"radius": 1.0, "blocking-ngram-size": 6})]

# Merges accepted after checking the evidence (shared co-authors / institution / same paper)
AUTHOR_MERGES = {
    "Luis Catela Nunes": ["Nunes, Luís Catela"],
    "Rafaela Henriques": ["Henriques, Rafaela"],
    "Ana Balcão Reis": ["Balcão Reis, Ana"],
    "Mayra Guadalupe Treviño-Berrones": ["Mayra Guadalupe Treviño Berrones"],
    "Julio Laria-Menchaca": ["Julio Laria Menchaca"],
    "Bui Thi Thuy Hang": ["BuiThiThu Hang"],
    "Alfredo Guzmán Rincón": ["Alfredo Guzmán"],
    "Robinson Crusoé da Cruz": ["Robinson Cruz"],
}
AFFIL_MERGES = {
    "UNIVERSITI TEKNOLOGI MARA": ["UNIVERSITI TEKNOLOGI MARA SYSTEM"],
    "AMSTERDAM UMC": ["AMSTERDAM UMC LOCATION VRIJE UNIVERSITEIT AMSTERDAM"],
}
thes = {}
for r in csv.DictReader(open("thesaurus_keywords.csv", encoding="utf-8")):
    thes.setdefault(r["canonical"], []).append(r["variant"])
MERGES = {"keywords": thes, "authors": AUTHOR_MERGES, "affiliations": AFFIL_MERGES, "sources": {}}


def accepted(cluster_values, merges):
    vals = set(cluster_values)
    for canon, variants in merges.items():
        group = set(variants) | {canon}
        if len(vals & group) >= 2 and vals <= group:
            return canon
    return None


projects, log, summary = {}, [], []
for field in ["keywords", "authors", "affiliations", "sources"]:
    pid = o.create_project(f"input/{field}.csv", f"dropout_{field}_clean")
    projects[field] = pid
    o.text_transform(pid, "value", "value.trim()")
    o.text_transform(pid, "value", "value.replace(/\\s+/,' ')")
    n_clusters = {}
    for ctype, fn, params in METHODS:
        cl = o.clusters(pid, "value", ctype, fn, params)
        n_clusters[fn] = len(cl)
        for c in cl:
            vals = [x["v"] for x in c]
            canon = accepted(vals, MERGES[field])
            log.append({"field": field, "method": fn,
                        "values": " | ".join(f"{x['v']} ({x['c']})" for x in c),
                        "decision": f"merge -> {canon}" if canon else "reject (different entities)"})
    # apply accepted merges / thesaurus (only variants present in the data)
    present = {r["value"] for r in csv.DictReader(open(f"input/{field}.csv", encoding="utf-8"))}
    edits = [{"from": [v for v in variants if v in present], "to": canon}
             for canon, variants in MERGES[field].items()]
    edits = [e for e in edits if e["from"]]
    if edits:
        o.mass_edit(pid, "value", edits)
    n_changed = sum(1 for r in csv.DictReader(open(f"input/{field}.csv", encoding="utf-8"))
                    for e in edits if r["value"] in e["from"])
    o.export_csv(pid, f"../data/clean/{field}_clean.csv")
    json.dump(o.operations(pid), open(f"history/{field}_operations.json", "w"), indent=2, ensure_ascii=False)
    before = len(present)
    after = len({r["value"] for r in csv.DictReader(open(f"../data/clean/{field}_clean.csv", encoding="utf-8"))})
    summary.append({"field": field, "rows": sum(1 for _ in open(f"input/{field}.csv", encoding="utf-8")) - 1,
                    "distinct_before": before, "distinct_after": after,
                    "cells_changed": n_changed, "merge_groups": len(edits), **{f"clusters_{k}": v for k, v in n_clusters.items()}})
    print(summary[-1])

json.dump(projects, open("projects_clean.json", "w"))
with open("cluster_decisions.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["field", "method", "values", "decision"]); w.writeheader(); w.writerows(log)
with open("cleaning_summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
# bibliometrix / biblioshiny synonyms file: "canonical;variant1;variant2;..."
with open("bibliometrix_synonyms_keywords.txt", "w", encoding="utf-8") as f:
    for canon, variants in thes.items():
        f.write(";".join([canon] + variants) + "\n")
print("accepted cluster merges:", sum(1 for r in log if r["decision"].startswith("merge")),
      "of", len(log), "proposed clusters")
