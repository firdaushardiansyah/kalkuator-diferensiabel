"""Pengujian analisis kontinuitas dan diferensiabilitas fungsi potongan."""

from fractions import Fraction

from core.piecewise import analyze_piecewise


def test_case_4_piecewise_differentiable():
    res = analyze_piecewise("x^2", "2x - 1", "1")
    assert res.fa == Fraction(1)
    assert res.left_limit == Fraction(1)
    assert res.right_limit == Fraction(1)
    assert res.is_continuous is True
    assert res.left_deriv == Fraction(2)
    assert res.right_deriv == Fraction(2)
    assert res.is_differentiable is True
    assert res.derivative_at_a == Fraction(2)
    assert res.status_label == "Diferensiabel"
    assert len(res.diff_quotient_rows) == 6
    assert len(res.neighborhood_rows) == 7


def test_case_5_piecewise_continuous_corner():
    res = analyze_piecewise("x^2", "3x - 2", "1")
    assert res.fa == Fraction(1)
    assert res.left_limit == Fraction(1)
    assert res.right_limit == Fraction(1)
    assert res.is_continuous is True
    assert res.left_deriv == Fraction(2)
    assert res.right_deriv == Fraction(3)
    assert res.is_differentiable is False
    assert res.derivative_at_a is None
    assert res.status_label == "Tidak Diferensiabel (Patahan)"


def test_case_6_piecewise_discontinuous():
    res = analyze_piecewise("3x - 1", "2x + 1", "0")
    assert res.fa == Fraction(1)
    assert res.left_limit == Fraction(-1)
    assert res.right_limit == Fraction(1)
    assert res.is_continuous is False
    assert res.left_deriv is None
    assert res.right_deriv is None
    assert res.branch_left_deriv == Fraction(3)
    assert res.branch_right_deriv == Fraction(2)
    assert res.is_differentiable is False
    assert res.derivative_at_a is None
    assert res.status_label == "Tidak Diferensiabel (Tidak Kontinu)"


def test_case_11_piecewise_fractional_a_and_coeff():
    res = analyze_piecewise("x^2", "x - 1/4", "1/2")
    assert res.a == Fraction(1, 2)
    assert res.fa == Fraction(1, 4)
    assert res.left_limit == Fraction(1, 4)
    assert res.right_limit == Fraction(1, 4)
    assert res.is_continuous is True
    assert res.left_deriv == Fraction(1, 1)
    assert res.right_deriv == Fraction(1, 1)
    assert res.is_differentiable is True
    assert res.derivative_at_a == Fraction(1, 1)
