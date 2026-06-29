import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import warnings; warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid"); plt.rcParams["figure.dpi"]=120

SRC = "data/faostat_emissions_intensities.csv"
LABEL = {
 "Meat of cattle with the bone, fresh or chilled":"Beef",
 "Raw milk of cattle":"Cow milk",
 "Meat of chickens, fresh or chilled":"Chicken",
 "Hen eggs in shell, fresh":"Eggs",
 "Meat of pig with the bone, fresh or chilled":"Pork",
 "Meat of sheep, fresh or chilled":"Sheep meat",
 "Meat of goat, fresh or chilled":"Goat meat",
 "Meat of buffalo, fresh or chilled":"Buffalo meat",
 "Rice":"Rice",
}
ANIMAL = ["Beef","Cow milk","Chicken","Eggs","Pork","Sheep meat"]

# ---------- LOAD & CLEAN ----------
d = pd.read_csv(SRC, low_memory=False, encoding="utf-8")
d.columns = [c.strip().strip("\ufeff") for c in d.columns]
d = d[d["Item"].isin(LABEL)].copy()
d["product"] = d["Item"].map(LABEL)
# separate true countries (FAOSTAT regional aggregates use Area Code >= 5000)
AGG_WORDS = ["World","Africa","Americas","Asia","Europe","Oceania","income","European Union",
             "Least Developed","Land Locked","Small Island","Net Food","OECD","Annex","Region","Southern",
             "Northern","Eastern","Western","Central","Sub-Saharan","Developed","Developing"]
is_country = (d["Area Code"] < 5000) & (~d["Area"].str.contains("|".join(AGG_WORDS), case=False, na=False)) & (d["Area"]!="China")
intensity = d[(d["Element"]=="Emissions intensity")].copy()
ic = intensity[is_country.loc[intensity.index]].copy()          # country intensities
print("Intensity rows:", len(intensity), "| country rows:", len(ic), "| areas(country):", ic["Area"].nunique())

# production (for noise filtering), country-level
prod = d[(d["Element"]=="Production")].copy()
prodc = prod[is_country.loc[prod.index]].copy()

# choose analysis year: latest with broad Beef coverage
cov = ic[ic["product"]=="Beef"].groupby("Year")["Area"].nunique()
YEAR = int(cov[cov>=100].index.max()) if (cov>=100).any() else int(cov.index.max())
print("Analysis year:", YEAR, "| beef-reporting countries:", int(cov.get(YEAR, np.nan)))

iy = ic[ic["Year"]==YEAR].pivot_table(index="Area", columns="product", values="Value")
py = prodc[prodc["Year"]==YEAR].pivot_table(index="Area", columns="product", values="Value")  # tonnes

# ---------- FIG 1: the spread across countries, per product ----------
def filt(prodname, minprod):  # substantial producers only (drops tiny/artefact values)
    s = iy[prodname]
    keep = (py[prodname].reindex(s.index).fillna(0) >= minprod) & (s > 0)
    return s[keep].dropna()
MINPROD = {"Beef":50000,"Cow milk":100000,"Chicken":50000,"Eggs":30000,"Pork":50000,"Sheep meat":10000}
spread = {p: filt(p, MINPROD[p]) for p in ANIMAL}
plt.figure(figsize=(9,5.5))
data = [spread[p].values for p in ANIMAL]
plt.boxplot(data, labels=ANIMAL, showfliers=True)
plt.yscale("log"); plt.ylabel("Emissions intensity (kg CO2e/kg product, log scale)")
plt.title(f"The 'global average' hides a huge spread: country emission intensity by product ({YEAR})")
plt.tight_layout(); plt.savefig("figures/01_spread_by_product.png"); plt.close()
print(f"\n{YEAR} cross-country intensity spread (kg CO2e/kg):")
for p in ANIMAL:
    s=spread[p]; print(f"  {p:11s} min {s.min():6.2f} | median {s.median():6.2f} | max {s.max():7.2f} | max/min x{s.max()/s.min():5.0f}  (n={len(s)})")

# ---------- FIG 2: beef best vs worst countries ----------
beef = spread["Beef"].sort_values()
ends = pd.concat([beef.head(12), beef.tail(12)])
colors = ["#55a868"]*12 + ["#c44e52"]*12
plt.figure(figsize=(8.5,7))
plt.barh(ends.index, ends.values, color=colors)
plt.xlabel("kg CO2e per kg of beef"); plt.title(f"Producing 1 kg of beef: most vs least carbon-efficient countries ({YEAR})")
import matplotlib.patches as mp
plt.legend(handles=[mp.Patch(color="#55a868",label="Lowest intensity"),mp.Patch(color="#c44e52",label="Highest intensity")], loc="lower right")
plt.tight_layout(); plt.savefig("figures/02_beef_best_worst.png"); plt.close()
print(f"\nBeef — lowest 5: {', '.join(f'{k} ({v:.1f})' for k,v in beef.head(5).items())}")
print(f"Beef — highest 5: {', '.join(f'{k} ({v:.1f})' for k,v in beef.tail(5).items())}")

# ---------- FIG 3: global intensity over time (World aggregate) ----------
world = d[(d["Area"]=="World") & (d["Element"]=="Emissions intensity")]
plt.figure(figsize=(8.5,5))
for p in ["Beef","Cow milk","Chicken"]:
    w = world[world["product"]==p].sort_values("Year")
    plt.plot(w["Year"], w["Value"], marker="o", ms=2, label=p)
plt.ylabel("World emissions intensity (kg CO2e/kg)"); plt.xlabel("Year")
plt.title("Emission intensity is not fixed — it falls as production systems improve")
plt.legend(); plt.tight_layout(); plt.savefig("figures/03_intensity_trend.png"); plt.close()
for p in ["Beef","Cow milk","Chicken"]:
    w=world[world["product"]==p].sort_values("Year")
    if len(w)>1:
        a,b=w.iloc[0],w.iloc[-1]
        print(f"World {p}: {a['Value']:.2f} ({int(a['Year'])}) -> {b['Value']:.2f} ({int(b['Year'])}), {(b['Value']-a['Value'])/a['Value']*100:+.0f}%")

# ---------- FIG 4: does efficiency carry across products? beef vs milk ----------
bm = iy[["Beef","Cow milk"]].replace(0,np.nan).dropna()
bm = bm[(py["Beef"].reindex(bm.index).fillna(0)>=50000) & (py["Cow milk"].reindex(bm.index).fillna(0)>=100000)]
r = np.corrcoef(np.log(bm["Beef"]), np.log(bm["Cow milk"]))[0,1]
plt.figure(figsize=(7,6))
plt.scatter(bm["Beef"], bm["Cow milk"], s=30, edgecolor="k", lw=.3, alpha=.8)
for area,row in bm.iterrows():
    if row["Beef"]>bm["Beef"].quantile(.92) or row["Beef"]<bm["Beef"].quantile(.06):
        plt.annotate(area,(row["Beef"],row["Cow milk"]),fontsize=7,alpha=.8)
plt.xscale("log"); plt.yscale("log"); plt.xlabel("Beef intensity (kg CO2e/kg)"); plt.ylabel("Cow-milk intensity (kg CO2e/kg)")
plt.title(f"Efficiency tends to travel together across products (log-log, r={r:.2f})")
plt.tight_layout(); plt.savefig("figures/04_beef_vs_milk.png"); plt.close()
print(f"\nCorrelation of log beef vs log milk intensity across countries: r={r:.2f} (n={len(bm)})")

# ---------- FIG 5: cluster countries into efficiency archetypes ----------
feats = ["Beef","Cow milk","Chicken","Eggs","Pork"]
X = iy[feats].replace(0,np.nan).replace([np.inf,-np.inf],np.nan).dropna()
X = X[(py["Beef"].reindex(X.index).fillna(0)>=50000)]
Xl = np.log(X)  # log because intensities are right-skewed
Z = StandardScaler().fit_transform(Xl)
km = KMeans(n_clusters=3, n_init=10, random_state=42).fit_predict(Z)
pc = PCA(n_components=2).fit_transform(Z)
cl = X.copy(); cl["cluster"]=km; cl["PC1"]=pc[:,0]; cl["PC2"]=pc[:,1]
order = cl.groupby("cluster")["Beef"].mean().sort_values().index
remap = {c:i for i,c in enumerate(order)}; cl["cluster"]=cl["cluster"].map(remap)
plt.figure(figsize=(8.5,6.5))
sns.scatterplot(data=cl,x="PC1",y="PC2",hue="cluster",palette="Set2",s=55)
for area,row in cl.iterrows():
    if abs(row.PC1)>2.4 or abs(row.PC2)>2.2: plt.annotate(area,(row.PC1,row.PC2),fontsize=7,alpha=.75)
plt.title(f"Countries cluster into livestock-efficiency archetypes ({YEAR})")
plt.tight_layout(); plt.savefig("figures/05_clusters.png"); plt.close()
prof = cl.groupby("cluster")[feats].median().round(1); prof["n"]=cl.groupby("cluster").size()
print("\nEfficiency archetypes (median intensity, kg CO2e/kg):"); print(prof.to_string())
for c in sorted(cl["cluster"].unique()):
    print(f"  cluster {c}: {', '.join(cl[cl.cluster==c].index[:6])}")

# ---------- FIG 6: tie-back — global average vs the country spread (beef) ----------
wbeef = world[(world["product"]=="Beef") & (world["Year"]==YEAR)]["Value"]
wval = float(wbeef.iloc[0]) if len(wbeef) else beef.median()
plt.figure(figsize=(8.5,5))
plt.hist(beef.values, bins=30, color="#4c72b0", alpha=.85)
plt.axvline(wval, color="#c44e52", lw=2, label=f"World average = {wval:.1f}")
plt.axvline(beef.median(), color="black", lw=1.5, ls="--", label=f"Country median = {beef.median():.1f}")
plt.xlabel("Beef emissions intensity (kg CO2e/kg)"); plt.ylabel("Number of countries")
plt.title(f"A single 'global factor' is one point in a wide distribution (beef, {YEAR})")
plt.legend(); plt.tight_layout(); plt.savefig("figures/06_global_vs_spread.png"); plt.close()

# ---------- SAVE ----------
out = iy.copy(); out["cluster"]=cl["cluster"]; out.to_csv("data/country_intensities_processed.csv")
print("\nAll 6 figures + processed data saved. DONE.")
