"""
make_cohort.py — Generate a reproducible SYNTHETIC patient cohort.

No real patient data is used or required. This creates a fake but
plausible inpatient cohort so the analysis in example.py is runnable
by anyone who clones the repo.
"""

import csv
import random

random.seed(42)  # reproducibility

N = 200
SEXES = ["M", "F"]


def make_row(pid: int) -> dict:
    sex = random.choice(SEXES)
    age = random.randint(30, 92)
    height = round(random.gauss(178 if sex == "M" else 165, 8), 1)
    weight = round(random.gauss(82 if sex == "M" else 70, 16), 1)
    weight = max(45.0, weight)
    # Older patients skew toward higher creatinine (worse renal function)
    scr = round(max(0.5, random.gauss(0.9 + (age - 50) * 0.012, 0.35)), 2)
    return {
        "patient_id": f"P{pid:04d}",
        "age_years": age,
        "sex": sex,
        "height_cm": height,
        "weight_kg": weight,
        "serum_creatinine_mg_dl": scr,
    }


def main(path: str = "../data/synthetic_cohort.csv") -> None:
    rows = [make_row(i) for i in range(1, N + 1)]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic patients to {path}")


if __name__ == "__main__":
    main()
