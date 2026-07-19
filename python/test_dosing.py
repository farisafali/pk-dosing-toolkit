"""Tests for dosing.py — run with: pytest -v"""

import math
import pytest
from dosing import (
    cockcroft_gault, ideal_body_weight, adjusted_body_weight,
    elimination_rate_constant, half_life, loading_dose,
    maintenance_dose_rate, renal_category,
)


def test_cockcroft_gault_male():
    # 60 yo, 80 kg, SCr 1.0 -> ((140-60)*80)/(72*1) = 88.9 mL/min
    assert cockcroft_gault(60, 80, 1.0) == pytest.approx(88.89, abs=0.1)


def test_cockcroft_gault_female_correction():
    male = cockcroft_gault(60, 80, 1.0, is_female=False)
    female = cockcroft_gault(60, 80, 1.0, is_female=True)
    assert female == pytest.approx(0.85 * male)


def test_cockcroft_gault_rejects_zero_creatinine():
    with pytest.raises(ValueError):
        cockcroft_gault(60, 80, 0)


def test_ideal_body_weight_male_at_60_inches():
    # 152.4 cm == 60 inches -> exactly base weight 50 kg
    assert ideal_body_weight(152.4, is_female=False) == pytest.approx(50.0)


def test_ideal_body_weight_female_at_60_inches():
    assert ideal_body_weight(152.4, is_female=True) == pytest.approx(45.5)


def test_adjusted_body_weight_between_ibw_and_tbw():
    ibw = ideal_body_weight(170, is_female=False)
    adj = adjusted_body_weight(120, 170, is_female=False)
    assert ibw < adj < 120


def test_half_life_from_ke():
    assert half_life(0.0693) == pytest.approx(10.0, abs=0.05)


def test_ke_and_half_life_roundtrip():
    ke = elimination_rate_constant(clearance_l_h=7.0, vd_l=50.0)
    assert ke == pytest.approx(0.14)
    assert half_life(ke) == pytest.approx(math.log(2) / 0.14)


def test_loading_dose():
    # target 20 mg/L, Vd 35 L, F=1 -> 700 mg
    assert loading_dose(20, 35) == pytest.approx(700.0)


def test_maintenance_rate_accounts_for_bioavailability():
    full = maintenance_dose_rate(10, 5, bioavailability=1.0)
    half = maintenance_dose_rate(10, 5, bioavailability=0.5)
    assert half == pytest.approx(2 * full)


@pytest.mark.parametrize("crcl,expected", [
    (100, "normal"), (75, "mild"), (45, "moderate"),
    (20, "severe"), (10, "kidney_failure"),
])
def test_renal_category(crcl, expected):
    assert renal_category(crcl) == expected
