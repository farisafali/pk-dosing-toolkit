# dosing.R — Core pharmacokinetic and renal-dosing calculations (R port).
#
# EDUCATIONAL / PORTFOLIO USE ONLY. Not validated for clinical use.
#
# References:
#   Cockcroft & Gault, Nephron 1976;16(1):31-41.
#   Devine, Drug Intell Clin Pharm 1974.
#   Rowland & Tozer, Clinical Pharmacokinetics & Pharmacodynamics, 4th ed.

#' Estimate creatinine clearance (mL/min) via Cockcroft-Gault.
cockcroft_gault <- function(age_years, weight_kg, serum_creatinine_mg_dl,
                            is_female = FALSE) {
  if (serum_creatinine_mg_dl <= 0) stop("serum creatinine must be positive")
  if (age_years < 0 || weight_kg <= 0) stop("invalid age or weight")
  crcl <- ((140 - age_years) * weight_kg) / (72 * serum_creatinine_mg_dl)
  if (is_female) crcl <- crcl * 0.85
  crcl
}

#' Ideal body weight (kg) via the Devine formula.
ideal_body_weight <- function(height_cm, is_female = FALSE) {
  if (height_cm <= 0) stop("height must be positive")
  inches_over_60 <- (height_cm - 152.4) / 2.54
  base <- if (is_female) 45.5 else 50.0
  max(base + 2.3 * inches_over_60, 0.0)
}

#' Adjusted body weight (kg): IBW + factor * (TBW - IBW).
adjusted_body_weight <- function(total_weight_kg, height_cm,
                                 is_female = FALSE, factor = 0.4) {
  ibw <- ideal_body_weight(height_cm, is_female)
  ibw + factor * (total_weight_kg - ibw)
}

#' Choose a sensible dosing weight for CrCl estimation.
dosing_weight <- function(total_weight_kg, height_cm, is_female = FALSE) {
  ibw <- ideal_body_weight(height_cm, is_female)
  if (total_weight_kg > 1.3 * ibw) {
    adjusted_body_weight(total_weight_kg, height_cm, is_female)
  } else {
    total_weight_kg
  }
}

#' First-order elimination rate constant ke (1/h) = CL / Vd.
elimination_rate_constant <- function(clearance_l_h, vd_l) {
  if (vd_l <= 0) stop("volume of distribution must be positive")
  clearance_l_h / vd_l
}

#' Elimination half-life (h) = ln(2) / ke.
half_life <- function(ke_per_h) {
  if (ke_per_h <= 0) stop("ke must be positive")
  log(2) / ke_per_h
}

#' Loading dose (mg) = (Cp_target * Vd) / F.
loading_dose <- function(target_conc_mg_l, vd_l, bioavailability = 1.0) {
  if (bioavailability <= 0 || bioavailability > 1) stop("F must be in (0, 1]")
  (target_conc_mg_l * vd_l) / bioavailability
}

#' Maintenance dosing rate (mg/h) = (Cp_target * CL) / F.
maintenance_dose_rate <- function(target_conc_mg_l, clearance_l_h,
                                  bioavailability = 1.0) {
  if (bioavailability <= 0 || bioavailability > 1) stop("F must be in (0, 1]")
  (target_conc_mg_l * clearance_l_h) / bioavailability
}

#' Coarse renal-function band for dose-adjustment triage.
renal_category <- function(crcl_ml_min) {
  if (crcl_ml_min >= 90) return("normal")
  if (crcl_ml_min >= 60) return("mild")
  if (crcl_ml_min >= 30) return("moderate")
  if (crcl_ml_min >= 15) return("severe")
  "kidney_failure"
}
