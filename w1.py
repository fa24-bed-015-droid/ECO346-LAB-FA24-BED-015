"""ECO346 lab, W1: solar share 2018 vs 2023, Equal Earth. FA24-BED-015. Run: python code/w1.py"""
from io import BytesIO
from urllib.request import urlopen
from pathlib import Path
import geopandas as gpd, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Patch

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
world = gpd.read_file(BytesIO(urlopen(B + "geo/world_ne110.gpkg").read()))
raw = pd.read_csv(B + "external/owid_energy_solar.csv")
KEY = "ISO_A3_EH"
m = world[world.ADMIN != "Antarctica"].copy()

def year(y):
    d = raw[(raw.year == y) & raw.solar_share_elec.notna() & raw.iso_code.notna()]
    return d[~d.iso_code.str.startswith("OWID_")].set_index("iso_code").solar_share_elec

for y in (2018, 2023):
    d = year(y)
    m[f"s{y}"] = m[KEY].map(d)
    print(y, "map units with value:", m[f"s{y}"].notna().sum(), "BEL:", d.get("BEL"),
          "max:", m[f"s{y}"].max(), "median:", m[f"s{y}"].median())
both = m.dropna(subset=["s2018", "s2023"])
print("both:", len(both), "rose:", (both.s2023 > both.s2018).sum(), "fell:", (both.s2023 < both.s2018).sum(),
      "same:", (both.s2023 == both.s2018).sum())
print("only 2018:", sorted(m[m.s2018.notna() & m.s2023.isna()].ADMIN), "only 2023:", sorted(m[m.s2023.notna() & m.s2018.isna()].ADMIN))

norm = Normalize(0, m[["s2018", "s2023"]].max().max())  # one scale for both maps
g = m.to_crs("EPSG:8857")
fig, ax = plt.subplots(1, 2, figsize=(16, 6), layout="constrained")
for a, y in zip(ax, (2018, 2023)):
    g.plot(ax=a, color="#bdbdbd", edgecolor="white", linewidth=.3)
    g.dropna(subset=[f"s{y}"]).plot(ax=a, column=f"s{y}", cmap="YlOrRd", norm=norm, edgecolor="white", linewidth=.3)
    a.set_title(str(y)); a.set_axis_off()
    a.legend(handles=[Patch(color="#bdbdbd", label="No data")], loc="lower left", fontsize=8)
fig.colorbar(plt.cm.ScalarMappable(norm, "YlOrRd"), ax=ax, orientation="horizontal", shrink=.5, label="Solar share of electricity (%)")
fig.suptitle("Solar share of electricity, 2018 and 2023 (same colour scale)\nSource: OWID energy data | Projection: Equal Earth (EPSG:8857)")
fig.savefig(Path("figures") / "w1_solar_2018_vs_2023.svg", bbox_inches="tight")
