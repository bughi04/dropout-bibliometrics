"""Redraw the bibliometrix (biblioshiny) figures with readable labels.

All numbers, clusters and maps come from bibliometrix (scripts/07_synthesis.R, scripts/08_export_figdata.R);
this script only redraws them. Colours: Okabe-Ito colour-blind-safe palette; every cluster is
also labelled directly, so colour is never the only cue.
"""
import os, sys, math, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch
from matplotlib.path import Path
import networkx as nx
from adjustText import adjust_text
import numpy as np

np.random.seed(2026)
# Reproducible figures: adjustText stops after 1 second by default, so label positions would
# depend on CPU speed; it is given a fixed number of iterations instead (iter_lim below), and
# Python's string hashing is fixed so that set and dict orders are the same on every run.
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD, TB, OUT = (os.path.join(ROOT, "output", d) for d in ("figdata", "tables", "figures"))
PAL = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#8C6D31", "#999999"]
INK, MUTED, EDGE = "#1d2433", "#5d6577", "#b9b5ab"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})


def save(fig, out):
    """Write the figure as PDF (paper) and PNG (website); no timestamps, so reruns give identical PDFs."""
    fig.savefig(f"{OUT}/{out}", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(f"{OUT}/{out[:-4]}.png", dpi=200)
    plt.close(fig)


def rd(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def network(name, out, size=(7.2, 5.4), k=None, min_w=None, cluster_names=None, label_fix=None, seed=4):
    nodes, edges = rd(f"{FD}/{name}_nodes.csv"), rd(f"{FD}/{name}_edges.csv")
    G = nx.Graph()
    for n in nodes:
        lab = n["label"]
        if label_fix: lab = label_fix.get(lab, lab)
        G.add_node(n["id"], label=lab, freq=float(n["freq"]), cl=int(n["cluster"]))
    for e in edges:
        if min_w is None or float(e["w"]) >= min_w:
            G.add_edge(e["a"], e["b"], w=float(e["w"]))
    # layout: pull same-cluster nodes together (as biblioshiny's community repulsion does)
    H = G.copy()
    for u, v, d in H.edges(data=True):
        d["lw"] = d["w"] * (3.0 if G.nodes[u]["cl"] == G.nodes[v]["cl"] else 0.35)
    pos = nx.spring_layout(H, weight="lw", seed=seed, k=k, iterations=400)
    fig, ax = plt.subplots(figsize=size)
    wmax = max(d["w"] for *_, d in G.edges(data=True))
    for u, v, d in G.edges(data=True):
        same = G.nodes[u]["cl"] == G.nodes[v]["cl"]
        ax.plot(*zip(pos[u], pos[v]), color=PAL[G.nodes[u]["cl"] - 1] if same else EDGE,
                lw=0.3 + 2.6 * d["w"] / wmax, alpha=0.45 if same else 0.35, zorder=1)
    fmax = max(nx.get_node_attributes(G, "freq").values())
    texts = []
    for n, d in G.nodes(data=True):
        ax.scatter(*pos[n], s=30 + 900 * d["freq"] / fmax, color=PAL[d["cl"] - 1], edgecolor="white",
                   lw=1, zorder=2, alpha=0.95)
        texts.append(ax.text(*pos[n], d["label"], fontsize=7.2, color=INK, zorder=3,
                             ha="center", va="center"))
    adjust_text(texts, ax=ax, iter_lim=2000, expand=(1.15, 1.35), arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.4))
    if cluster_names:
        handles = [plt.Line2D([], [], marker="o", ls="", color=PAL[i], ms=7, label=f"{i+1}. {t}")
                   for i, t in enumerate(cluster_names)]
        ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.09), ncol=min(4, len(handles)),
                  frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.2)
    ax.axis("off"); ax.margins(0.05)
    fig.tight_layout(); save(fig, out)


def thematic_map(clusters_csv, words_csv, out, title=None, size=(6.8, 5.0), nlab=3):
    cl, wd = rd(clusters_csv), rd(words_csv)
    top = {}
    for w in sorted(wd, key=lambda r: -float(r["Occurrences"])):
        top.setdefault(w["Cluster_Label"], []).append(w["Words"])
    xs = [float(c["rcentrality"]) for c in cl]; ys = [float(c["rdensity"]) for c in cl]
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    fmax = max(float(c["freq"]) for c in cl)
    fig, ax = plt.subplots(figsize=size)
    ax.axvline(mx, color=MUTED, ls="--", lw=0.7); ax.axhline(my, color=MUTED, ls="--", lw=0.7)
    q = dict(fontsize=8, color=MUTED, fontweight="bold", alpha=0.9)
    pad = 0.6
    ax.text(min(xs) - pad, max(ys) + pad, "NICHE THEMES", ha="left", va="top", **q)
    ax.text(max(xs) + pad, max(ys) + pad, "MOTOR THEMES", ha="right", va="top", **q)
    ax.text(min(xs) - pad, min(ys) - pad, "EMERGING OR\nDECLINING THEMES", ha="left", va="bottom", **q)
    ax.text(max(xs) + pad, min(ys) - pad, "BASIC THEMES", ha="right", va="bottom", **q)
    texts = []
    for i, c in enumerate(cl):
        x, y = float(c["rcentrality"]), float(c["rdensity"])
        col = PAL[i % len(PAL)]
        ax.scatter(x, y, s=180 + 2600 * float(c["freq"]) / fmax, color=col, alpha=0.35, edgecolor=col, lw=1.2, zorder=2)
        words = top.get(c["name"], [c["name"]])[:nlab]
        texts.append(ax.text(x, y, words[0] + "\n" + "\n".join(words[1:]), fontsize=7.2, color=INK, ha="center",
                             va="center", zorder=3, linespacing=1.1,
                             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.8, alpha=0.9)))
    adjust_text(texts, ax=ax, iter_lim=2000, expand=(1.05, 1.2), arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5))
    ax.set_xlim(min(xs) - pad - 0.3, max(xs) + pad + 0.3); ax.set_ylim(min(ys) - pad - 0.3, max(ys) + pad + 0.3)
    ax.set_xlabel("Relevance degree (centrality rank)"); ax.set_ylabel("Development degree (density rank)")
    ax.set_xticks([]); ax.set_yticks([])
    if title: ax.set_title(title, fontsize=9, color=INK, loc="left")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); save(fig, out)


def factorial(out):
    rows = rd(f"{TB}/factorial_terms.csv")
    names = {1: "ML prediction and analytics", 2: "Persistence and motivation",
             3: "Classic classifiers", 4: "Tinto's integration"}
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    ax.axvline(0, color=MUTED, ls="--", lw=0.6); ax.axhline(0, color=MUTED, ls="--", lw=0.6)
    texts = []
    for r in rows:
        c = int(r["clust"]); x, y = float(r["Dim1"]), float(r["Dim2"])
        ax.scatter(x, y, s=22, color=PAL[c - 1], zorder=2)
        texts.append(ax.text(x, y, r["term"], fontsize=6.4, color=PAL[c - 1] if c != 5 else INK, zorder=3))
    adjust_text(texts, ax=ax, iter_lim=2000, expand=(1.1, 1.3), arrowprops=dict(arrowstyle="-", color=EDGE, lw=0.4))
    handles = [plt.Line2D([], [], marker="o", ls="", color=PAL[i - 1], ms=6, label=f"{i}. {t}") for i, t in names.items()]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=7.5)
    ax.set_xlabel("Dim 1 (46.17% of inertia)"); ax.set_ylabel("Dim 2 (21.24% of inertia)")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); save(fig, out)


def historiograph(out):
    nodes, edges = rd(f"{FD}/hist_nodes.csv"), rd(f"{FD}/hist_edges.csv")
    by_year = {}
    for n in sorted(nodes, key=lambda r: -int(r["LCS"])):
        by_year.setdefault(int(n["year"]), []).append(n)
    pos = {}
    for y, ns in by_year.items():
        for i, n in enumerate(ns):
            pos[n["id"]] = (y, (i - (len(ns) - 1) / 2) * 1.0)
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    for e in edges:
        (x0, y0), (x1, y1) = pos[e["from"]], pos[e["to"]]
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=0.8, shrinkA=6, shrinkB=6,
                                    connectionstyle="arc3,rad=0.15"), zorder=1)
    lmax = max(int(n["LCS"]) for n in nodes)
    for n in nodes:
        x, y = pos[n["id"]]
        ax.scatter(x, y, s=25 + 260 * int(n["LCS"]) / lmax, color=PAL[0], alpha=0.85, edgecolor="white", zorder=2)
        ax.text(x, y + 0.33, n["label"].rsplit(" ", 1)[0], fontsize=6.6, ha="center", va="bottom", color=INK, zorder=3)
    ax.set_yticks([]); ax.set_xticks(sorted(by_year)); ax.set_xlim(min(by_year) - 0.6, max(by_year) + 0.6)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.set_xlabel("Publication year (node size = local citations; arrow = cites)")
    fig.tight_layout(); save(fig, out)


def evolution(out):
    nodes, edges = rd(f"{TB}/thematic_evolution_nodes.csv"), rd(f"{TB}/thematic_evolution_edges.csv")
    slices = sorted({int(n["slice"]) for n in nodes})
    periods = {int(n["slice"]): n["group"] for n in nodes}
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    box_w, gap = 0.46, 0.012
    yspan = {}
    for s in slices:
        ns = sorted([n for n in nodes if int(n["slice"]) == s], key=lambda r: -float(r["freq"]))
        tot = sum(float(n["freq"]) for n in ns)
        y = 1.0
        for n in ns:
            h = 0.86 * float(n["freq"]) / tot
            yspan[n["id"]] = [s, y - h, y, y]   # slice, bottom, top, cursor for outgoing/incoming
            y -= h + gap
    col = {}
    for s in slices:
        for i, n in enumerate(sorted([n for n in nodes if int(n["slice"]) == s], key=lambda r: -float(r["freq"]))):
            col[n["id"]] = None
    # colour a theme by its name so that the same theme keeps its colour across periods
    names = sorted({n["name"] for n in nodes}, key=lambda t: -sum(float(n["freq"]) for n in nodes if n["name"] == t))
    cname = {t: PAL[i % len(PAL)] if i < 7 else "#bdbdbd" for i, t in enumerate(names)}
    out_cur = {k: v[2] for k, v in yspan.items()}; in_cur = {k: v[2] for k, v in yspan.items()}
    wsum = max(float(e["Inc_Weighted"]) for e in edges)
    for e in sorted(edges, key=lambda r: -float(r["Inc_Weighted"])):
        if float(e["Inclusion"]) < 0.1: continue
        a, b = e["from"], e["to"]
        sa, sb = yspan[a][0], yspan[b][0]
        w = 0.06 * float(e["Inc_Weighted"]) / wsum + 0.004
        x0, x1 = sa + box_w / 2, sb - box_w / 2
        ya, yb = out_cur[a], in_cur[b]
        out_cur[a] -= w; in_cur[b] -= w
        verts = [(x0, ya), ((x0 + x1) / 2, ya), ((x0 + x1) / 2, yb), (x1, yb),
                 (x1, yb - w), ((x0 + x1) / 2, yb - w), ((x0 + x1) / 2, ya - w), (x0, ya - w), (x0, ya)]
        codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
        name_a = next(n["name"] for n in nodes if n["id"] == a)
        ax.add_patch(PathPatch(Path(verts, codes), fc=cname[name_a], ec="none", alpha=0.32, zorder=1))
    for n in nodes:
        s, y0, y1, _ = yspan[n["id"]]
        c = cname[n["name"]]
        ax.add_patch(FancyBboxPatch((s - box_w / 2, y0), box_w, y1 - y0, boxstyle="round,pad=0,rounding_size=0.008",
                                    fc="white", ec="none", zorder=2))
        ax.add_patch(FancyBboxPatch((s - box_w / 2, y0), box_w, y1 - y0, boxstyle="round,pad=0,rounding_size=0.008",
                                    fc=c, ec=c, lw=0.9, alpha=0.28, zorder=2.1))
        ax.text(s, (y0 + y1) / 2, f"{n['name']} ({int(float(n['freq']))})", ha="center", va="center", fontsize=6.4,
                color=INK, zorder=3, fontweight="bold" if y1 - y0 > 0.06 else "normal")
    for s in slices:
        ax.text(s, 1.035, periods[s], ha="center", va="bottom", fontsize=8.5, color=INK, fontweight="bold")
    ax.set_xlim(slices[0] - 0.25, slices[-1] + 0.25); ax.set_ylim(-0.05, 1.08); ax.axis("off")
    fig.tight_layout(); save(fig, out)


if __name__ == "__main__":
    network("cooc", "fig_cooccurrence.pdf", k=0.95, size=(7.2, 6.0), min_w=4,
            cluster_names=["Retention & student factors", "Prediction methods", "Analytics & early warning"])
    network("cocit", "fig_cocitation.pdf", k=0.6, label_fix={"Bonifro 2020": "Del Bonifro 2020"},
            cluster_names=["Retention theory", "EDM / machine learning", "Psychology of success", "Economics of dropout"])
    network("country", "fig_country.pdf", k=0.7, size=(7.2, 5.0),
            cluster_names=["USA-centred", "Ibero-American", "Brazil-Portugal", "Europe-Asia", "Australia-SE Asia"])
    thematic_map(f"{TB}/thematic_map_clusters.csv", f"{TB}/thematic_map_words.csv", "fig_thematic_map.pdf")
    factorial("fig_factorial.pdf")
    historiograph("fig_historiograph.pdf")
    evolution("fig_thematic_evolution.pdf")
    print("figures written")
