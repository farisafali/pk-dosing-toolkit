"""
example.py — Apply the dosing toolkit to the synthetic cohort.

Computes Cockcroft-Gault creatinine clearance for every patient (using
an appropriate dosing weight), assigns a renal-function band, and saves
a summary figure. This is the kind of batch renal-triage a pharmacy team
might run to flag patients who need dose review.

Run:
    python make_cohort.py     # once, to create the data
    python example.py
"""

import csv
import matplotlib
matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt

from dosing import cockcroft_gault, dosing_weight, renal_category

DATA = "../data/synthetic_cohort.csv"
FIG = "../figures/renal_function_distribution.png"

CATEGORY_ORDER = ["normal", "mild", "moderate", "severe", "kidney_failure"]
CATEGORY_COLORS = {
    "normal": "#2a9d8f", "mild": "#8ab17d", "moderate": "#e9c46a",
    "severe": "#f4a261", "kidney_failure": "#e76f51",
}


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def analyse(rows):
    results = []
    for r in rows:
        is_female = r["sex"] == "F"
        wt = dosing_weight(float(r["weight_kg"]), float(r["height_cm"]), is_female)
        crcl = cockcroft_gault(float(r["age_years"]), wt,
                               float(r["serum_creatinine_mg_dl"]), is_female)
        results.append({**r, "crcl": crcl, "category": renal_category(crcl)})
    return results


def summarise(results):
    counts = {c: 0 for c in CATEGORY_ORDER}
    for r in results:
        counts[r["category"]] += 1
    total = len(results)
    print(f"Cohort size: {total}")
    for c in CATEGORY_ORDER:
        pct = 100 * counts[c] / total
        print(f"  {c:16s} {counts[c]:4d}  ({pct:4.1f}%)")
    flagged = counts["moderate"] + counts["severe"] + counts["kidney_failure"]
    print(f"\n{flagged} patients "
          f"({100*flagged/total:.1f}%) have CrCl < 60 -> flag for dose review.")
    return counts


def plot(results, counts):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    crcls = [r["crcl"] for r in results]
    ax1.hist(crcls, bins=25, color="#264653", edgecolor="white")
    ax1.axvline(60, color="#e76f51", linestyle="--", linewidth=2,
                label="CrCl = 60 (review threshold)")
    ax1.set_xlabel("Estimated CrCl (mL/min)")
    ax1.set_ylabel("Patients")
    ax1.set_title("Creatinine clearance distribution")
    ax1.legend(fontsize=8)

    cats = CATEGORY_ORDER
    vals = [counts[c] for c in cats]
    ax2.bar(cats, vals, color=[CATEGORY_COLORS[c] for c in cats])
    ax2.set_ylabel("Patients")
    ax2.set_title("Renal-function bands")
    ax2.tick_params(axis="x", rotation=30)

    fig.suptitle("Synthetic inpatient cohort — renal dosing triage",
                 fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG, dpi=130, bbox_inches="tight")
    print(f"\nSaved figure to {FIG}")


if __name__ == "__main__":
    rows = load(DATA)
    results = analyse(rows)
    counts = summarise(results)
    plot(results, counts)
