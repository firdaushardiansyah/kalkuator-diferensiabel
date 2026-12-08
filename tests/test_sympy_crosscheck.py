"""Verifikasi silang otomatis seluruh hasil turunan dan potongan terhadap SymPy."""

from fractions import Fraction
import pytest
import sympy as sp

from core.derivative import differentiate_expression
from core.parser import BinOpNode, ExprNode, NegNode, NumNode, VarNode, parse_expression
from core.piecewise import analyze_piecewise
from core.polynomial import Polynomial

X_SYM = sp.Symbol("x", real=True)


def _ast_to_sympy(node: ExprNode) -> sp.Expr:
    if isinstance(node, NumNode):
        return sp.Rational(node.value.numerator, node.value.denominator)
    if isinstance(node, VarNode):
        return X_SYM
    if isinstance(node, NegNode):
        return -_ast_to_sympy(node.operand)
    if isinstance(node, BinOpNode):
        l = _ast_to_sympy(node.left)
        r = _ast_to_sympy(node.right)
        if node.op == "+":
            return l + r
        if node.op == "-":
            return l - r
        if node.op == "*":
            return l * r
        if node.op == "/":
            return l / r
        if node.op == "^":
            return l ** r
    raise ValueError(f"Node tidak dikenal: {node}")


def _poly_to_sympy(poly: Polynomial) -> sp.Expr:
    expr = sp.Integer(0)
    for power, coeff in enumerate(poly.coeffs):
        expr += sp.Rational(coeff.numerator, coeff.denominator) * (X_SYM ** power)
    return expr


@pytest.mark.parametrize(
    "expr_str",
    [
        "4x^2 + 3x - 2",
        "(2x+1)(x-3)",
        "(x+1)/(x-2)",
        "(x^2+1)(x^2-x)",
        "(x^2+1)/(x+3)",
        "(x^2-1)/(x-1)",
        "5",
        "x(x+1)",
        "3(x+1)(x-2)",
        "(x+1)^2",
        "(1/2)x^3 - (3/4)x + 7",
        "(-2x^2 + x - 1)/(x^2 - 4)",
        "(x^2 + 2x + 1)/(x^2 + 1)",
        "-x^2 + 4x - 9",
        "-(x+1)/(x-3)",
    ],
)
def test_derivative_matches_sympy(expr_str):
    res = differentiate_expression(expr_str)
    ast = parse_expression(expr_str)
    sym_f = _ast_to_sympy(ast)
    sym_df = sp.diff(sym_f, X_SYM)

    our_df = _poly_to_sympy(res.df_num) / _poly_to_sympy(res.df_den)
    assert sp.simplify(our_df - sym_df) == 0

    if res.simplified_df_num is not None and res.simplified_df_den is not None:
        our_simp = _poly_to_sympy(res.simplified_df_num) / _poly_to_sympy(res.simplified_df_den)
        assert sp.simplify(our_simp - sym_df) == 0


@pytest.mark.parametrize(
    "left_str,right_str,a_str",
    [
        ("x^2", "2x - 1", "1"),
        ("x^2", "3x - 2", "1"),
        ("3x - 1", "2x + 1", "0"),
        ("x^2", "x - 1/4", "1/2"),
        ("-x^2 + 4", "2x + 1", "-1"),
        ("2x + 3", "2x + 3", "5/2"),
    ],
)
def test_piecewise_matches_sympy(left_str, right_str, a_str):
    res = analyze_piecewise(left_str, right_str, a_str)
    sym_f1 = _ast_to_sympy(parse_expression(left_str))
    sym_f2 = _ast_to_sympy(parse_expression(right_str))
    sym_a = sp.Rational(res.a.numerator, res.a.denominator)

    sym_fa = sym_f2.subs(X_SYM, sym_a)
    sym_ll = sp.limit(sym_f1, X_SYM, sym_a, "-")
    sym_rl = sp.limit(sym_f2, X_SYM, sym_a, "+")

    assert sp.Rational(res.fa.numerator, res.fa.denominator) == sym_fa
    assert sp.Rational(res.left_limit.numerator, res.left_limit.denominator) == sym_ll
    assert sp.Rational(res.right_limit.numerator, res.right_limit.denominator) == sym_rl

    sym_cont = bool(sp.Eq(sym_fa, sym_ll) and sp.Eq(sym_fa, sym_rl))
    assert res.is_continuous == sym_cont

    sym_df1 = sp.diff(sym_f1, X_SYM).subs(X_SYM, sym_a)
    sym_df2 = sp.diff(sym_f2, X_SYM).subs(X_SYM, sym_a)
    assert sp.Rational(res.branch_left_deriv.numerator, res.branch_left_deriv.denominator) == sym_df1
    assert sp.Rational(res.branch_right_deriv.numerator, res.branch_right_deriv.denominator) == sym_df2

    sym_diffable = sym_cont and bool(sp.Eq(sym_df1, sym_df2))
    assert res.is_differentiable == sym_diffable
