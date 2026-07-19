"""
dosing.py — Core pharmacokinetic and renal-dosing calculations.

A small, well-tested library of the bedside calculations a hospital
pharmacist reaches for daily: renal function estimation, body-weight
descriptors, and first-order pharmacokinetic parameters.

EDUCATIONAL / PORTFOLIO USE ONLY. These functions are not validated
for clinical decision-making. Always confirm dosing against an
approved reference and institutional protocol.

References
----------
- Cockcroft DW, Gault MH. Nephron. 1976;16(1):31-41.
- Devine BJ. Drug Intell Clin Pharm. 1974.
- Rowland M, Tozer TN. Clinical Pharmacokinetics and
  Pharmacodynamics. 4th ed.
"""

from __future__ import annotations


def cockcroft_gault(age_years: float,
                    weight_kg: float,
                    serum_creatinine_mg_dl: float,
                    is_female: bool = False) -> float:
    """Estimate creatinine clearance (mL/min) using Cockcroft-Gault.

    CrCl = ((140 - age) * weight) / (72 * SCr), multiplied by 0.85 for females.

    Parameters
    ----------
    age_years : patient age in years
    weight_kg : body weight in kilograms (see note on which weight to use)
    serum_creatinine_mg_dl : serum creatinine in mg/dL
    is_female : apply the 0.85 sex correction factor

    Returns
    -------
    Estimated creatinine clearance in mL/min.

    Notes
    -----
    In practice, use ideal body weight (or adjusted body weight in obesity)
    rather than total body weight. See ideal_body_weight / adjusted_body_weight.
    """
    if serum_creatinine_mg_dl <= 0:
        raise ValueError("serum creatinine must be positive")
    if age_years < 0 or weight_kg <= 0:
        raise ValueError("age must be >= 0 and weight must be positive")

    crcl = ((140 - age_years) * weight_kg) / (72 * serum_creatinine_mg_dl)
    if is_female:
        crcl *= 0.85
    return crcl


def ideal_body_weight(height_cm: float, is_female: bool = False) -> float:
    """Ideal body weight (kg) via the Devine formula.

    Men:   50.0 kg + 2.3 kg per inch over 60 inches (152.4 cm)
    Women: 45.5 kg + 2.3 kg per inch over 60 inches
    """
    if height_cm <= 0:
        raise ValueError("height must be positive")
    inches_over_60 = (height_cm - 152.4) / 2.54
    base = 45.5 if is_female else 50.0
    ibw = base + 2.3 * inches_over_60
    return max(ibw, 0.0)


def adjusted_body_weight(total_weight_kg: float,
                         height_cm: float,
                         is_female: bool = False,
                         factor: float = 0.4) -> float:
    """Adjusted body weight (kg), used when total >> ideal (obesity).

    AdjBW = IBW + factor * (TBW - IBW), with factor typically 0.4.
    """
    ibw = ideal_body_weight(height_cm, is_female)
    return ibw + factor * (total_weight_kg - ibw)


def dosing_weight(total_weight_kg: float,
                  height_cm: float,
                  is_female: bool = False) -> float:
    """Pick a sensible weight for CrCl: use adjusted BW when TBW exceeds
    IBW by more than ~30%, otherwise use total body weight."""
    ibw = ideal_body_weight(height_cm, is_female)
    if total_weight_kg > 1.3 * ibw:
        return adjusted_body_weight(total_weight_kg, height_cm, is_female)
    return total_weight_kg


def elimination_rate_constant(clearance_l_h: float, vd_l: float) -> float:
    """First-order elimination rate constant ke (1/h) = CL / Vd."""
    if vd_l <= 0:
        raise ValueError("volume of distribution must be positive")
    return clearance_l_h / vd_l


def half_life(ke_per_h: float) -> float:
    """Elimination half-life (h) = ln(2) / ke = 0.693 / ke."""
    if ke_per_h <= 0:
        raise ValueError("ke must be positive")
    return 0.6931471805599453 / ke_per_h


def loading_dose(target_conc_mg_l: float,
                 vd_l: float,
                 bioavailability: float = 1.0) -> float:
    """Loading dose (mg) = (Cp_target * Vd) / F."""
    if not 0 < bioavailability <= 1:
        raise ValueError("bioavailability must be in (0, 1]")
    return (target_conc_mg_l * vd_l) / bioavailability


def maintenance_dose_rate(target_conc_mg_l: float,
                          clearance_l_h: float,
                          bioavailability: float = 1.0) -> float:
    """Maintenance dosing rate (mg/h) = (Cp_target * CL) / F."""
    if not 0 < bioavailability <= 1:
        raise ValueError("bioavailability must be in (0, 1]")
    return (target_conc_mg_l * clearance_l_h) / bioavailability


def renal_category(crcl_ml_min: float) -> str:
    """Coarse renal-function band used for dose-adjustment triage."""
    if crcl_ml_min >= 90:
        return "normal"
    if crcl_ml_min >= 60:
        return "mild"
    if crcl_ml_min >= 30:
        return "moderate"
    if crcl_ml_min >= 15:
        return "severe"
    return "kidney_failure"
