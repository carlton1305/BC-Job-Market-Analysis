"""Draw the charts from the CSV files in data/. Run from anywhere: python charts/make_charts.py"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
INK, MUTED, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#9a9a9a"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
SOURCE = "Source: Statistics Canada, table 14-10-0442-01."

SHORT = {
    "[72]": "Accommodation and food", "[81]": "Other services", "[11]": "Agriculture and forestry",
    "[56]": "Admin and support", "[62]": "Health care", "[48-49]": "Transportation",
    "[23]": "Construction", "[44-45]": "Retail", "[22]": "Utilities", "[54]": "Professional services",
    "[91]": "Public administration", "[71]": "Arts and recreation", "[31-33]": "Manufacturing",
    "[52]": "Finance and insurance", "[53]": "Real estate", "[51]": "Information and culture",
    "[41]": "Wholesale", "[55]": "Management of companies", "[61]": "Education",
}
def short(name):
    return SHORT[name[name.rindex("["):]]

def titles(fig, title, sub, note):
    fig.text(0.02, 0.97, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.915, sub, fontsize=10, color=MUTED, va="top")
    fig.text(0.02, 0.015, note, fontsize=8, color=MUTED, va="bottom")

compare = pd.read_csv(ROOT / "data/industry_compare.csv")
compare["name"] = compare.industry.map(short)
total = pd.read_csv(ROOT / "data/bc_total.csv").iloc[0]
rate, growth = total.avg_vacancy_rate, total.wage_growth_pct

def colour(row):
    if row.avg_vacancy_rate <= rate:
        return GREY
    return BLUE if row.wage_growth_pct > growth else ORANGE
compare["colour"] = compare.apply(colour, axis=1)

def legend(ax, **kw):
    dots = [plt.Line2D([], [], marker="o", ls="", ms=8, color=c) for c in (BLUE, ORANGE, GREY)]
    ax.legend(dots, ["Hard to fill, pay rising faster", "Hard to fill, pay not keeping up",
                     "Vacancy rate below the BC average"], frameon=False, fontsize=9, **kw)

# 1. Vacancy rate ranking
d = compare.sort_values("avg_vacancy_rate")
fig, ax = plt.subplots(figsize=(9, 7))
fig.subplots_adjust(left=0.24, right=0.96, top=0.86, bottom=0.09)
ax.barh(d.name, d.avg_vacancy_rate, color=d.colour, height=0.66)
for y, v in enumerate(d.avg_vacancy_rate):
    ax.text(v + 0.05, y, f"{v:.2f}%", va="center", fontsize=9, zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.axvline(rate, color=INK, lw=1, ls=(0, (4, 3)))
ax.text(rate + 0.05, -0.1, f"BC average {rate:.2f}%", fontsize=9, va="center")
ax.set_xlim(0, 6); ax.set_xticks([]); ax.tick_params(length=0); ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="y", labelcolor=INK)
legend(ax, loc="lower right", bbox_to_anchor=(1, 0.12))
titles(fig, "Restaurants and hotels have the hardest time hiring in BC",
       "Average job vacancy rate, Q4 2025 to Q3 2026",
       SOURCE + " Mining is left out because one quarter was a low-quality estimate (grade E).")
fig.savefig(ROOT / "charts/1_vacancy_rate.png", dpi=170); plt.close(fig)

# 2. Vacancy rate against wage growth
fig, ax = plt.subplots(figsize=(9.5, 7))
fig.subplots_adjust(left=0.09, right=0.97, top=0.84, bottom=0.12)
ax.axvline(rate, color=GREY, lw=1, ls=(0, (4, 3))); ax.axhline(growth, color=GREY, lw=1, ls=(0, (4, 3)))
ax.scatter(compare.avg_vacancy_rate, compare.wage_growth_pct, c=compare.colour, s=80, edgecolor="white", lw=1.5, zorder=3)
LEFT = {"Information and culture", "Wholesale", "Professional services", "Retail", "Arts and recreation",
        "Public administration", "Utilities", "Accommodation and food"}
SHIFT = {"Wholesale": -6, "Manufacturing": -8, "Public administration": 6, "Professional services": -8}
CENTRED = {"Management of companies": 13, "Finance and insurance": -13}  # label above or below the dot
for r in compare.itertuples():
    left = r.name in LEFT
    if r.name in CENTRED:
        offset, ha = (0, CENTRED[r.name]), "center"
    else:
        offset, ha = (-8 if left else 8, SHIFT.get(r.name, 0)), "right" if left else "left"
    ax.annotate(r.name, (r.avg_vacancy_rate, r.wage_growth_pct), xytext=offset,
                textcoords="offset points", ha=ha, va="center", fontsize=9)
ax.text(6.15, growth + 1, f"BC average +{growth:.0f}%", ha="right", fontsize=8.5, color=MUTED)
ax.text(rate + 0.04, 12.3, f"BC average {rate:.2f}%", fontsize=8.5, color=MUTED)
ax.set_xlim(1, 6.2); ax.set_ylim(10, 90)
ax.xaxis.set_major_formatter("{x:.0f}%"); ax.yaxis.set_major_formatter("+{x:.0f}%")
ax.set_xlabel("Average job vacancy rate, Q4 2025 to Q3 2026")
ax.set_ylabel("Growth in average offered hourly wage")
ax.tick_params(length=0)
legend(ax, loc="lower right", bbox_to_anchor=(1, 0.05))
titles(fig, "Hard-to-fill industries are split on pay",
       "Vacancy rate against offered wage growth from 2015-16 to 2025-26, not adjusted for inflation", SOURCE)
fig.savefig(ROOT / "charts/2_vacancy_vs_wage_growth.png", dpi=170); plt.close(fig)

# 3. Trend, one panel per industry
t = pd.read_csv(ROOT / "data/vacancy_trend.csv")
t["date"] = pd.to_datetime(t.dates)
quarters = pd.date_range("2015-04-01", "2026-07-01", freq="QS")
wide = t.pivot(index="date", columns="industry", values="vacancy_rate").reindex(quarters)
bc = wide.pop("Total, all industries")
fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True)
fig.subplots_adjust(left=0.06, right=0.97, top=0.82, bottom=0.1, hspace=0.25, wspace=0.08)
order = ["[72]", "[62]", "[48-49]", "[23]"]
for ax, code in zip(axes.flat, order):
    col = next(c for c in wide if c.endswith(code))
    ax.plot(bc.index, bc, color=GREY, lw=2)
    ax.plot(wide.index, wide[col], color=BLUE if code == "[72]" else ORANGE, lw=2)
    ax.set_title(short(col), loc="left", fontsize=11, fontweight="bold")
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.spines["left"].set_visible(False); ax.set_ylim(0, 16); ax.yaxis.set_major_formatter("{x:.0f}%")
fig.legend([plt.Line2D([], [], color=BLUE, lw=2), plt.Line2D([], [], color=ORANGE, lw=2), plt.Line2D([], [], color=GREY, lw=2)],
           ["Pay rising faster", "Pay not keeping up", "BC, all industries"], loc="upper left",
           bbox_to_anchor=(0.012, 0.895), ncol=3, frameon=False, fontsize=9)
titles(fig, "Vacancy rates have fallen a long way since 2021-22", "Quarterly job vacancy rate",
       SOURCE + " Gaps are quarters with no data (Q2 and Q3 2020) or a low-quality estimate (construction, Q1 2016).")
fig.savefig(ROOT / "charts/3_vacancy_trend.png", dpi=170); plt.close(fig)
