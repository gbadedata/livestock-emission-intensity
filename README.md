# It's Not the Cow, It's the How
### How the carbon intensity of the same animal product varies across the world

The third in a series, and the one that closes the loop. **[Project 1](https://github.com/gbadedata/meat-carbon-footprint)** asked *how much* meat the world eats and *what mix*; **[Project 2](https://github.com/gbadedata/food-environmental-footprint)** asked *where* a food's impact comes from and *across which dimensions*. Both leaned on a **single global emission factor per product** and named the same weakness: that number hides how much impact varies between producers, systems and regions. This project tackles it directly, using FAOSTAT's country-level **emission intensities**.

---

## Key findings

- **The same product, wildly different footprints.** In 2023, producing 1 kg of beef ranged from **~4 kg CO₂e** (Israel, Egypt) to **~270** (Niger, Mali) — a **~70× spread** the global average flattens away.
- **The variation is systemic and geographic.** Intensive, temperate systems are low-intensity; extensive Sahelian and tropical systems are high. A country efficient at beef tends to be efficient at milk too (**r = 0.67**).
- **Intensity is not fixed — it improves.** World beef intensity has fallen **~32%** since 1961, milk **~52%**, chicken **~41%**, as production systems became more productive.
- **Countries fall into clear efficiency tiers**, and the distance between them is a concrete, measurable opportunity.

![Most vs least carbon-efficient beef producers](figures/02_beef_best_worst.png)

---

## What this fixes — and the honest limits

Projects 1 and 2 flagged producer/regional variation as the unresolved core of their main limitation. This resolves the **between-country axis** of it. Three honesty notes matter:

- **Different system boundary from Projects 1–2.** FAOSTAT emission intensity is a *production / farm-gate* figure (enteric fermentation, manure, feed-related emissions); Poore & Nemecek — used earlier — is a *full life-cycle* figure. That's why beef centres on ~30 kg CO₂e/kg here rather than the ~60–99 used before. **The absolute numbers are not comparable; the point is the spread and its structure.**
- **Between-country, not within-country.** Even this hides farm-to-farm variation inside a country — the finest grain, and the honest remaining frontier (that data isn't public).
- **High intensity isn't simply "bad."** Extensive systems often use marginal land and support rural livelihoods. This analysis is about carbon intensity specifically, not a verdict on a system.

---

## Data

**FAOSTAT — Environment → Emissions intensities** (downloaded from FAOSTAT; the repo ships a trimmed copy covering the six analysed products). Per country, year (1961–2023) and product: **emission intensity (kg CO₂e/kg)**, plus emissions (kt CO₂e) and production (t).

> The full domain also covers buffalo/goat products, rice and cereals; this analysis focuses on beef, cow milk, chicken, eggs, pork and sheep meat.

**Files shipped:** `data/faostat_emissions_intensities.csv` — the trimmed source (the six products above; the *Emissions intensity*, *Emissions* and *Production* elements; all countries and years). `data/country_intensities_processed.csv` — per-country intensities for the analysis year with each country's assigned efficiency cluster.

---

## Data licence & citation

The **code** in this repository is released under the MIT License (see `LICENSE`). The **data is not mine** — it belongs to FAO and is redistributed here under its own licence, **CC BY 4.0**. If you reuse it, attribute FAO and keep the licence notice.

> FAO. 2026. *FAOSTAT: Emissions intensities.* [Accessed on 29 June 2026]. https://www.fao.org/faostat/en/#data/EI. Licence: CC-BY-4.0.

FAO has not reviewed or endorsed this analysis. Full database terms: https://www.fao.org/contact-us/terms/db-terms-of-use/en/

---

## Method

1. **Clean** — keep the livestock products; separate true countries from FAOSTAT regional aggregates (Area Code ≥ 5000).
2. **Filter to substantial producers** — a per-product minimum annual production threshold (beef 50,000 t; cow milk 100,000 t; chicken 50,000 t; eggs 30,000 t; pork 50,000 t; sheep meat 10,000 t), so tiny producers' unreliable intensities don't distort the spread.
3. **Describe the spread** (log-scale boxplots), **rank** the most/least efficient beef producers, track the **global trend** over time, test whether **efficiency carries across products**, and **cluster** countries into efficiency archetypes (k-means on log-intensities).

![The spread by product](figures/01_spread_by_product.png)
![Efficiency archetypes](figures/05_clusters.png)

---

## Run it

```bash
pip install -r requirements.txt
python analysis.py                                   # reproduce all figures
# or
jupyter notebook livestock_emission_intensity_analysis.ipynb
```

---

## Repo structure

```
.
├── livestock_emission_intensity_analysis.ipynb   # narrative analysis (executed)
├── analysis.py                                    # same analysis as a script
├── README.md
├── LICENSE
├── requirements.txt
├── data/                                          # trimmed FAOSTAT input + processed output
└── figures/                                       # generated charts
```

---

## Limitations

- **Different system boundary** from Projects 1–2 (farm-gate vs full LCA) — absolute numbers not comparable; the spread is the point.
- **Between-country, not within-country** — farm-level variation is finer still and not in any public dataset.
- **Substantial-producer filter** excludes tiny producers; clusters/PCA are illustrative.
- **High intensity ≠ bad** — extensive systems deliver other values this analysis doesn't weigh.
- FAOSTAT figures are modelled estimates that vary in quality by country.

## How this closes the three-project arc

**Project 1** — *how much / what mix* (demand, carbon-only, country). **Project 2** — *where the impact comes from / across which dimensions* (product, multi-impact, supply-chain stage). **Project 3** — *how the same product's intensity varies across producers and regions, and how it changes over time.* The single global factor the first two relied on turns out to be one point in a wide, improvable distribution — and for a production-focused consultancy, **that variation is the opportunity**.

---

*Data: FAOSTAT, Environment → Emissions intensities. Built as a portfolio project.*
