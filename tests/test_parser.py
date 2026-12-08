"""Pengujian tokenizer, parser aman, dan penolakan input tidak valid."""

from fractions import Fraction
import pytest

from core.derivative import differentiate_expression
from core.parser import (
    ParseError,
    ast_to_latex,
    parse_constant_fraction,
    parse_expression,
)
from core.piecewise import analyze_piecewise
from core.polynomial import MathDomainError


def test_valid_implicit_multiplication_and_numbers():
    for expr in [
        "4x^2 + 3x - 2",
        "(2x+1)(x-3)",
        "x(x+1)",
        "3(x+1)(x-2)",
        "(1/2)x^2 - 1/4",
        "0.5x^2 + 1.5x",
        "2*x**2 + 1",
    ]:
        ast = parse_expression(expr)
        latex = ast_to_latex(ast)
        assert latex


def test_constant_fraction_parsing():
    assert parse_constant_fraction("1/2") == Fraction(1, 2)
    assert parse_constant_fraction("-3/4") == Fraction(-3, 4)
    assert parse_constant_fraction("0.25") == Fraction(1, 4)
    assert parse_constant_fraction("5") == Fraction(5, 1)


@pytest.mark.parametrize(
    "bad_input",
    [
        "",
        "   ",
        "(x+1",
        "x+1)",
        "()",
        "abc",
        "__import__('os')",
        "2x+*3",
        "1,5x",
        "X^2 + 1",
        "x2 + 1",
        "1/2x",
        "2x + $",
    ],
)
def test_invalid_parser_inputs_raise_parse_error(bad_input):
    with pytest.raises(ParseError):
        parse_expression(bad_input)


@pytest.mark.parametrize(
    "bad_expr",
    [
        "(x+1)/0",
        "(x+1)/(x-x)",
        "x^3/(x^2)",
        "x+1/x-2",
        "x^7 + 1",
        "(x+1)(x+2)(x+3)",
        "(x^3+1)(x-1)",
        "2^x",
        "x^-1",
        "x^(1/2)",
    ],
)
def test_invalid_domain_or_degree_inputs_raise_domain_error(bad_expr):
    with pytest.raises((ParseError, MathDomainError)):
        differentiate_expression(bad_expr)


@pytest.mark.parametrize(
    "bad_a",
    ["", "   ", "abc", "x", "1/0", "0.5+"],
)
def test_invalid_piecewise_a_inputs(bad_a):
    with pytest.raises(ParseError):
        analyze_piecewise("x^2", "2x-1", bad_a)


def test_invalid_piecewise_branch_inputs():
    with pytest.raises((ParseError, MathDomainError)):
        analyze_piecewise("x^3", "2x-1", "1")
    with pytest.raises((ParseError, MathDomainError)):
        analyze_piecewise("(x+1)/(x-1)", "2x-1", "1")
    with pytest.raises((ParseError, MathDomainError)):
        analyze_piecewise("", "2x-1", "1")
