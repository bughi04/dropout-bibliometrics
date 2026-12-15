"""Write pgfplots coordinate snippets (figdata/pgf_*.tex) from the bibliometrix tables,
so every number in the LaTeX charts comes straight from the R output."""
import csv, os, collections, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda f: list(csv.DictReader(open(os.path.join(ROOT, "output", "tables", f), encoding="utf-8")))
OUT = os.path.join(ROOT, "output", "figdata")
w = lambda name, s: open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)
coords = lambda pts: " ".join(f"({x},{y})" for x, y in pts)
facts = {}

# annual production + mean citations per year (two panels, no dual axis)
ac = T("avg_citations_per_year.csv")
w("pgf_annual.tex", coords([(r["PY"], r["n"]) for r in ac]))
w("pgf_citeyear.tex", coords([(r["PY"], f'{float(r["MeanTCperYear"]):.2f}') for r in ac]))
facts["annual"] = [(r["PY"], r["n"], round(float(r["MeanTCperArt"]), 1), round(float(r["MeanTCperYear"]), 2)) for r in ac]

# Bradford: cumulative articles by source rank
br = T("bradford.csv")
w("pgf_bradford.tex", coords([(r["Rank"], r["cumFreq"]) for r in br]))
z = collections.OrderedDict()
for r in br: z.setdefault(r["Zone"], []).append(r)
facts["bradford"] = {k: (len(v), int(v[-1]["cumFreq"]) - (int(v[0]["cumFreq"]) - int(v[0]["Freq"])), int(v[-1]["Rank"])) for k, v in z.items()}

# Lotka: observed vs theoretical (beta, C from bibliometrix)
lo = T("lotka.csv"); beta, C = 3.771561, 0.8762828
w("pgf_lotka_obs.tex", coords([(r["Documents written"], f'{float(r["Proportion of Authors"]):.5f}') for r in lo]))
w("pgf_lotka_th.tex", coords([(n, f"{C / n**beta:.6f}") for n in range(1, int(lo[-1]['Documents written']) + 1)]))
facts["lotka"] = [(r["Documents written"], r["N. of Authors"]) for r in lo]

# affiliations (cleaned), top 10
af = T("most_relevant_affiliations.csv")[:10]
w("pgf_affil.tex", coords([(r["n"], "{" + r["AFF"].title().replace("Of ", "of ").replace("De ", "de ").replace("Di ", "di ").replace("Do ", "do ").replace("Umc", "UMC") + "}") for r in af]))
w("pgf_affil_sym.tex", ",".join("{" + r["AFF"].title().replace("Of ", "of ").replace("De ", "de ").replace("Di ", "di ").replace("Do ", "do ").replace("Umc", "UMC") + "}" for r in af))

# corresponding author's countries (SCP / MCP), known countries only, top 10
cc = [r for r in T("corresponding_author_countries.csv") if r["Country"].strip() != "NA"][:10]
name = lambda c: c.strip().title().replace("Kindom", "Kingdom").replace("Usa", "USA")
w("pgf_cc_sym.tex", ",".join("{" + name(r["Country"]) + "}" for r in cc))
w("pgf_cc_scp.tex", coords([(r["SCP"].strip(), "{" + name(r["Country"]) + "}") for r in cc]))
w("pgf_cc_mcp.tex", coords([(r["MCP"].strip(), "{" + name(r["Country"]) + "}") for r in cc]))
facts["cc_na"] = [r for r in T("corresponding_author_countries.csv") if r["Country"].strip() == "NA"][0]["Articles"]
facts["cc"] = [(name(r["Country"]), r["Articles"].strip(), r["MCP"].strip(), r["MCP_Ratio"]) for r in cc]

# trend topics: as biblioshiny -- per median year, the n.items=3 most frequent terms with freq >= 5
tt = [r for r in T("trend_topics.csv") if float(r["freq"]) >= 5]
by = collections.defaultdict(list)
for r in tt: by[int(float(r["year_med"]))].append(r)
sel = []
for y in sorted(by):
    sel += sorted(by[y], key=lambda r: -float(r["freq"]))[:3]
sel = sorted(sel, key=lambda r: (float(r["year_med"]), -float(r["freq"])))
lines, labs = [], []
n = len(sel)
for i, r in enumerate(sel):
    y = n - 1 - i  # earliest topic on top
    q1, md, q3, f = float(r["year_q1"]), float(r["year_med"]), float(r["year_q3"]), float(r["freq"])
    lines.append(f"\\draw[tt] (axis cs:{q1:g},{y}) -- (axis cs:{q3:g},{y});"
                 f" \\fill[ttdot] (axis cs:{md:g},{y}) circle[radius={1.6 + 3.2 * math.sqrt(f / 234):.2f}pt];")
    labs.append((y, f"{r['item'].lower()} ({int(f)})"))
w("pgf_trend.tex", "\n".join(lines))
w("pgf_trend_labels.tex", ",".join("{" + l + "}" for _, l in sorted(labs)))
facts["trend_n"] = len(sel)
facts["trend"] = [(r["item"].lower(), r["year_q1"], r["year_med"], r["year_q3"], r["freq"]) for r in sel]

# RPYS
rp = [r for r in T("rpys.csv") if int(r["Year"]) >= 1960]
w("pgf_rpys_c.tex", coords([(r["Year"], r["Citations"]) for r in rp]))
w("pgf_rpys_d.tex", coords([(r["Year"], r["diffMedian5"]) for r in rp if int(r["Year"]) <= 2014]))

import json
json.dump(facts, open(os.path.join(OUT, "facts.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(facts, indent=0, ensure_ascii=False)[:3000])
