"""Pengujian perhitungan turunan pertama, klasifikasi aturan, dan kasus khusus domain."""

from fractions import Fraction
import pytest

from core.derivative import differentiate_expression
from core.polynomial import Polynomial, QuadraticRadicalRoot


def test_case_1_power_rule():
    res = differentiate_expression("4x^2 + 3x - 2")
    assert res.rule_name == "Aturan Pangkat"
    assert res.df_num == Polynomial([3, 8])
    assert res.df_den == Polynomial.constant(1)
    assert res.result_plain == "f'(x) = 8x + 3"
    assert len(res.steps) >= 3
    assert all(v.abs_diff < 1e-8 for v in res.verification_points)


def test_case_2_product_rule():
    res = differentiate_expression("(2x+1)(x-3)")
    assert res.rule_name == "Aturan Hasil Kali"
    assert res.u_poly == Polynomial([1, 2])
    assert res.v_poly == Polynomial([-3, 1])
    assert res.df_num == Polynomial([-5, 4])
    assert res.result_plain == "f'(x) = 4x - 5"


def test_case_3_quotient_rule_with_asymptote():
    res = differentiate_expression("(x+1)/(x-2)")
    assert res.rule_name == "Aturan Hasil Bagi"
    assert res.df_num == Polynomial([-3])
    assert res.df_den == Polynomial([4, -4, 1])
    assert res.undefined_roots == (Fraction(2, 1),)
    assert res.asymptote_roots == (Fraction(2, 1),)
    assert res.hole_roots == ()
    assert "x = 2" in res.domain_note
    assert res.result_plain == "f'(x) = -3/(x - 2)^2, x != 2"


def test_case_7_product_rule_quadratic_factors():
    res = differentiate_expression("(x^2+1)(x^2-x)")
    assert res.rule_name == "Aturan Hasil Kali"
    # 4x^3 - 3x^2 + 2x - 1
    assert res.df_num == Polynomial([-1, 2, -3, 4])
    assert res.result_plain == "f'(x) = 4x^3 - 3x^2 + 2x - 1"


def test_case_8_quotient_rule_quadratic_numerator():
    res = differentiate_expression("(x^2+1)/(x+3)")
    assert res.rule_name == "Aturan Hasil Bagi"
    # (x^2 + 6x - 1) / (x + 3)^2
    assert res.df_num == Polynomial([-1, 6, 1])
    assert res.df_den == Polynomial([9, 6, 1])
    assert res.undefined_roots == (Fraction(-3, 1),)
    assert res.result_plain == "f'(x) = (x^2 + 6x - 1)/(x + 3)^2, x != -3"


def test_case_9_quotient_with_hole_common_factor():
    res = differentiate_expression("(x^2-1)/(x-1)")
    assert res.rule_name == "Aturan Hasil Bagi"
    assert res.has_common_factor is True
    assert res.undefined_roots == (Fraction(1, 1),)
    assert res.hole_roots == (Fraction(1, 1),)
    assert res.asymptote_roots == ()
    assert res.simplified_f_latex == "x + 1"
    assert res.simplified_df_latex == "1"
    assert res.simplified_df_plain == "1"
    assert "lubang" in res.domain_note.lower()


def test_case_10_constant_function():
    res = differentiate_expression("5")
    assert res.rule_name == "Aturan Pangkat"
    assert res.df_num == Polynomial.zero()
    assert res.result_latex == "f'(x) = 0"
    assert res.result_plain == "f'(x) = 0"


def test_constant_absorbed_in_product_rule():
    res = differentiate_expression("3(x+1)(x-2)")
    assert res.rule_name == "Aturan Hasil Kali"
    assert res.u_poly == Polynomial([3, 3])
    assert res.v_poly == Polynomial([-2, 1])
    # (3x+3)(x-2) = 3x^2 - 3x - 6 -> deriv 6x - 3
    assert res.df_num == Polynomial([-3, 6])


def test_x_times_linear_uses_product_rule():
    res = differentiate_expression("x(x+1)")
    assert res.rule_name == "Aturan Hasil Kali"
    assert res.df_num == Polynomial([1, 2])


def test_expanded_paren_power_polynomial():
    res = differentiate_expression("(x+1)^2")
    assert res.rule_name == "Aturan Pangkat"
    assert res.df_num == Polynomial([2, 2])


def test_quadratic_denominator_roots_irrational_and_complex():
    # x^2 - 2 -> akar +-sqrt(2)
    res_irr = differentiate_expression("(x+1)/(x^2-2)")
    assert len(res_irr.undefined_roots) == 2
    assert isinstance(res_irr.undefined_roots[0], QuadraticRadicalRoot)
    assert res_irr.undefined_roots[0].m == 2

    # x^2 + 1 -> tidak ada akar real
    res_no_root = differentiate_expression("x/(x^2+1)")
    assert res_no_root.undefined_roots == ()
    assert "tidak memiliki akar real" in res_no_root.domain_note.lower()


def test_fractional_coefficients_exact():
    res = differentiate_expression("(1/2)x^2 - (3/4)x + 1/5")
    assert res.rule_name == "Aturan Pangkat"
    assert res.df_num == Polynomial([Fraction(-3, 4), Fraction(1, 1)])
    assert res.result_latex == r"f'(x) = x - \frac{3}{4}"
