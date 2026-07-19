# PK Dosing Toolkit

A small, tested library of the pharmacokinetic and renal-dosing
calculations a hospital pharmacist uses at the bedside — implemented in
**both Python and R**, with a worked example on a synthetic patient cohort.

> ⚠️ **Educational / portfolio use only.** These functions are not
> validated for clinical decision-making. Always confirm dosing against
> an approved reference and your institutional protocol.

## Why this exists

I'm a hospital pharmacist moving into bioinformatics and computational
biology. This repo pairs clinical dosing knowledge with clean, tested,
reproducible code — the same calculation implemented twice so the logic
is transparent in whichever language you read.

## What's inside

| Function | Purpose |
|---|---|
| `cockcroft_gault` | Estimate creatinine clearance (renal function) |
| `ideal_body_weight` / `adjusted_body_weight` | Body-weight descriptors for dosing |
| `dosing_weight` | Pick the appropriate weight for CrCl |
| `elimination_rate_constant` / `half_life` | First-order PK parameters |
| `loading_dose` / `maintenance_dose_rate` | Dose calculations from Vd and clearance |
| `renal_category` | Band CrCl into a dose-review triage category |

## Worked example

`example.py` / `example.R` apply the toolkit to a **synthetic** 200-patient
cohort (no real data), estimate creatinine clearance for each patient, and
flag those below the CrCl 60 mL/min dose-review threshold.

![Renal function distribution](figures/renal_function_distribution.png)

```
Cohort size: 200
  normal             66  (33.0%)
  mild               46  (23.0%)
  moderate           73  (36.5%)
  severe             14  ( 7.0%)
  kidney_failure      1  ( 0.5%)

88 patients (44.0%) have CrCl < 60 -> flag for dose review.
```

## Run it

**Python** (3.9+):
```bash
cd python
pip install -r requirements.txt
python make_cohort.py    # generate the synthetic data
python example.py        # run the analysis + save the figure
pytest -v                # run the tests (15 tests)
```

**R** (4.0+):
```bash
cd R
Rscript example.R        # run the analysis + save the figure
Rscript test_dosing.R    # run the tests
```

## Repository layout

```
pk-dosing-toolkit/
├── python/
│   ├── dosing.py          # the library
│   ├── test_dosing.py     # pytest suite
│   ├── make_cohort.py     # synthetic data generator
│   ├── example.py         # worked analysis
│   └── requirements.txt
├── R/
│   ├── dosing.R           # the library (R port)
│   ├── test_dosing.R      # testthat suite
│   └── example.R          # worked analysis
├── data/                  # generated synthetic cohort
└── figures/               # generated output figure
```

## References

- Cockcroft DW, Gault MH. *Nephron.* 1976;16(1):31-41.
- Devine BJ. *Drug Intell Clin Pharm.* 1974.
- Rowland M, Tozer TN. *Clinical Pharmacokinetics and Pharmacodynamics.* 4th ed.

## License

MIT — see [LICENSE](LICENSE).
