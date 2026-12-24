"""ECO346 lab, D3: unweighted vs weighted district shares. FA24-BED-015. Run: python code/d3.py"""
import io
from urllib.request import urlopen
import geopandas as gpd, pandas as pd, numpy as np, mapclassify
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
geo = gpd.read_file(io.BytesIO(urlopen(BASE + "geo/pak_districts_pslm2019.gpkg").read()))  # read in memory, no local copy

N = 15
k = (N - 1) % 126 + 1
focus = int(codes.dist_code.iloc[k - 1])
focus_name = codes.pslm_name.iloc[k - 1].title()

# Q1: weighted shares (missing fies_raw left out of shares, kept in household counts)
v = hh.dropna(subset=["fies_raw"]).copy()
v["fi"] = (v.fies_raw >= 4).astype(float)
def share(g): return 100 * np.average(g.fi, weights=g.hhweight)
d = pd.DataFrame({"share": v.groupby("dist_code")[["fi", "hhweight"]].apply(share),
                  "n": hh.groupby("dist_code").size(),
                  "n_valid": v.groupby("dist_code").size()})
m = geo.merge(d, left_on="dist_code", right_index=True, how="left")
print("Map units with a value:", m.share.notna().sum(), "of", len(m))
print("Districts with <50 households:", (d.n < 50).sum(), "| <50 with valid FIES:", (d.n_valid < 50).sum())
print(d[d.n < 50].join(codes.set_index("dist_code").pslm_name).to_string())

# Q2: classifications
q = mapclassify.Quantiles(d.share, k=5)
fj = mapclassify.FisherJenks(d.share, k=5)
for name, c in [("Quantile", q), ("Fisher-Jenks", fj)]:
    d[name] = c.yb + 1
    m[name] = m.dist_code.map(d[name])
    print(name, "min", round(d.share.min(), 2), "upper breaks", np.round(c.bins, 2), "counts", c.counts)

CRS = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"
m = m.to_crs(CRS)
COL = ListedColormap(["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"])
GRAY = "#bdbdbd"
NOTE = "Projection: Albers equal-area conic (standard parallels 25°N, 35°N)."
TITLE = "Food-insecure households (FIES ≥ 4 of 8), PSLM 2019–20"

def base(ax):
    m[m.share.isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.4)
    ax.set_axis_off()

def small(ax):
    p = m[m.n < 50].representative_point()
    ax.scatter(p.x, p.y, marker="x", s=18, c="black", linewidths=.9)

extra = [Patch(color=GRAY, label="not surveyed"),
         plt.Line2D([], [], marker="x", ls="", c="black", label="fewer than 50 households")]

def classmap(ax, name, c, label):
    base(ax)
    for i in range(5):
        s = m[m[name] == i + 1]
        if len(s): s.plot(ax=ax, color=COL(i), edgecolor="#555", linewidth=.25)
    small(ax)
    low = [d.share.min(), *c.bins[:-1]]
    h = [Patch(color=COL(i), label=f"{low[i]:.1f}–{c.bins[i]:.1f}%") for i in range(5)]
    ax.legend(handles=h + extra, title="% of households (weighted)", loc="upper left", fontsize=8, title_fontsize=8, frameon=False)
    ax.set_title(label)

def save(fig, f): fig.savefig("figures/" + f, bbox_inches="tight"); plt.close(fig)

# D3: no weights
d["unweighted"] = 100 * v.groupby("dist_code").fi.mean()
u = mapclassify.FisherJenks(d.unweighted, k=5)
d["Unweighted"] = u.yb + 1
m["Unweighted"] = m.dist_code.map(d["Unweighted"])
print("Unweighted breaks", round(d.unweighted.min(), 2), np.round(u.bins, 2), u.counts)
print("Focus", d.loc[focus][["share", "unweighted", "Fisher-Jenks", "Unweighted", "n"]].to_dict())
gap = d.unweighted - d.share
print("Changed class:", (d.Unweighted != d["Fisher-Jenks"]).sum(), "median abs gap", gap.abs().median(), "max", gap.abs().max(), codes.set_index("dist_code").pslm_name[gap.abs().idxmax()])
w = v[v.dist_code == focus]
print("weights", w.hhweight.describe().to_dict(), "FI households", int(w.fi.sum()), "weight FI/notFI", w.groupby("fi").hhweight.mean().to_dict())

def legend(ax, c, col, unit):
    low = [d[col].min(), *c.bins[:-1]]
    h = [Patch(color=COL(i), label=f"{low[i]:.1f}–{c.bins[i]:.1f}%") for i in range(5)]
    ax.legend(handles=h + extra, title=unit, loc="upper left", fontsize=8, title_fontsize=8, frameon=False)

fig, ax = plt.subplots(1, 2, figsize=(16, 9))
for a, name, c, col, t, unit in [(ax[0], "Fisher-Jenks", fj, "share", "Weighted (Assignment 4)", "% of households (weighted)"),
                                 (ax[1], "Unweighted", u, "unweighted", "Unweighted", "% of households (unweighted)")]:
    base(a)
    for i in range(5):
        s = m[m[name] == i + 1]
        if len(s): s.plot(ax=a, color=COL(i), edgecolor="#555", linewidth=.25)
    small(a); legend(a, c, col, unit); a.set_title(t)
fig.suptitle(TITLE + ": Fisher–Jenks, five classes"); fig.text(.5, .06, NOTE, ha="center", fontsize=9)
fig.savefig("figures/d3_weighted_vs_unweighted.svg", bbox_inches="tight")
