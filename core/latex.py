"""Pemformatan LaTeX dan teks biasa untuk bilangan Fraction, akar, dan polinomial."""

from __future__ import annotations

from fractions import Fraction
from typing import Sequence

from core.polynomial import ExactRoot, Polynomial, QuadraticRadicalRoot


def format_fraction_latex(val: Fraction) -> str:
    """Memformat Fraction menjadi LaTeX bersih (bulat tanpa penyebut, pecahan sebagai \\frac)."""
    if val.denominator == 1:
        return str(val.numerator)
    if val.numerator < 0:
        return rf"-\frac{{{abs(val.numerator)}}}{{{val.denominator}}}"
    return rf"\frac{{{val.numerator}}}{{{val.denominator}}}"


def format_fraction_plain(val: Fraction) -> str:
    """Memformat Fraction menjadi teks biasa."""
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


def format_fraction_decimal(val: Fraction, digits: int = 6) -> str:
    """Memformat Fraction menjadi desimal rapi tanpa nol berlebih."""
    num = float(val)
    if abs(num) < 1e-15:
        return "0"
    formatted = f"{num:.{digits}f}".rstrip("0").rstrip(".")
    return formatted if formatted != "-0" else "0"


def format_root_latex(root: ExactRoot) -> str:
    if isinstance(root, Fraction):
        return format_fraction_latex(root)
    return root.to_latex()


def format_root_plain(root: ExactRoot) -> str:
    if isinstance(root, Fraction):
        return format_fraction_plain(root)
    return root.to_plain()


def root_to_float(root: ExactRoot) -> float:
    if isinstance(root, Fraction):
        return float(root)
    return root.to_float()


def format_roots_list_latex(roots: Sequence[ExactRoot]) -> str:
    return ", ".join(format_root_latex(r) for r in roots)


def format_polynomial_latex(poly: Polynomial, var: str = "x") -> str:
    """Memformat polinomial dari pangkat tertinggi ke terendah dalam LaTeX."""
    if poly.is_zero:
        return "0"

    parts: list[str] = []
    for power in range(poly.degree, -1, -1):
        coeff = poly.coeffs[power]
        if coeff == 0:
            continue

        is_negative = coeff < 0
        abs_coeff = abs(coeff)

        if power == 0:
            term_mag = format_fraction_latex(abs_coeff)
        else:
            var_part = var if power == 1 else f"{var}^{{{power}}}"
            if abs_coeff == 1:
                term_mag = var_part
            else:
                term_mag = f"{format_fraction_latex(abs_coeff)}{var_part}"

        if not parts:
            parts.append(f"-{term_mag}" if is_negative else term_mag)
        else:
            sign = "-" if is_negative else "+"
            parts.append(f" {sign} {term_mag}")

    return "".join(parts)


def format_polynomial_plain(poly: Polynomial, var: str = "x") -> str:
    """Memformat polinomial menjadi teks biasa yang mudah dibaca."""
    if poly.is_zero:
        return "0"

    parts: list[str] = []
    for power in range(poly.degree, -1, -1):
        coeff = poly.coeffs[power]
        if coeff == 0:
            continue

        is_negative = coeff < 0
        abs_coeff = abs(coeff)

        if power == 0:
            term_mag = format_fraction_plain(abs_coeff)
        else:
            var_part = var if power == 1 else f"{var}^{power}"
            if abs_coeff == 1:
                term_mag = var_part
            else:
                coeff_str = (
                    f"({format_fraction_plain(abs_coeff)})"
                    if abs_coeff.denominator != 1
                    else format_fraction_plain(abs_coeff)
                )
                term_mag = f"{coeff_str}{var_part}"

        if not parts:
            parts.append(f"-{term_mag}" if is_negative else term_mag)
        else:
            sign = "-" if is_negative else "+"
            parts.append(f" {sign} {term_mag}")

    return "".join(parts)


def wrap_paren_if_needed(poly: Polynomial, latex_str: str | None = None) -> str:
    """Membungkus polinomial dalam tanda kurung jika memiliki lebih dari 1 suku atau negatif."""
    s = latex_str if latex_str is not None else format_polynomial_latex(poly)
    non_zero_terms = sum(1 for c in poly.coeffs if c != 0)
    if non_zero_terms > 1 or (non_zero_terms == 1 and poly.leading_coeff < 0):
        return f"({s})"
    if poly.is_constant and poly.coeffs[0].denominator != 1:
        return rf"\left({s}\right)"
    return s
