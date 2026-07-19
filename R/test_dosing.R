# test_dosing.R — tests for dosing.R
#
# Run from the R/ directory:
#   Rscript test_dosing.R
#
# Uses testthat (install.packages("testthat") if needed).

library(testthat)
source("dosing.R")

test_that("Cockcroft-Gault matches hand calculation for a male", {
  # (140-60)*80 / (72*1) = 88.89
  expect_equal(cockcroft_gault(60, 80, 1.0), 88.888, tolerance = 1e-2)
})

test_that("female correction multiplies by 0.85", {
  m <- cockcroft_gault(60, 80, 1.0, is_female = FALSE)
  f <- cockcroft_gault(60, 80, 1.0, is_female = TRUE)
  expect_equal(f, 0.85 * m)
})

test_that("zero creatinine is rejected", {
  expect_error(cockcroft_gault(60, 80, 0))
})

test_that("IBW equals base weight at 60 inches", {
  expect_equal(ideal_body_weight(152.4, is_female = FALSE), 50.0, tolerance = 1e-6)
  expect_equal(ideal_body_weight(152.4, is_female = TRUE), 45.5, tolerance = 1e-6)
})

test_that("adjusted body weight lies between IBW and TBW", {
  ibw <- ideal_body_weight(170)
  adj <- adjusted_body_weight(120, 170)
  expect_true(adj > ibw && adj < 120)
})

test_that("half-life from ke", {
  expect_equal(half_life(0.0693), 10.0, tolerance = 0.05)
})

test_that("loading dose", {
  expect_equal(loading_dose(20, 35), 700)
})

test_that("bioavailability scales maintenance rate", {
  full <- maintenance_dose_rate(10, 5, 1.0)
  half <- maintenance_dose_rate(10, 5, 0.5)
  expect_equal(half, 2 * full)
})

test_that("renal categories", {
  expect_equal(renal_category(100), "normal")
  expect_equal(renal_category(75), "mild")
  expect_equal(renal_category(45), "moderate")
  expect_equal(renal_category(20), "severe")
  expect_equal(renal_category(10), "kidney_failure")
})

cat("All R tests defined. Running...\n")
