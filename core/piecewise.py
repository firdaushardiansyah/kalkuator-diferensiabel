"""Analisis kontinuitas dan diferensiabilitas fungsi potongan dua cabang polinomial."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from core.derivative import DerivativeStep, try_as_polynomial
from core.latex import (
    format_fraction_decimal,
    format_fraction_latex,
    format_fraction_plain,
    format_polynomial_latex,
    format_polynomial_plain,
)
from core.parser import ParseError, ast_to_latex, parse_constant_fraction, parse_expression
from core.polynomial import MathDomainError, Polynomial


@dataclass(frozen=True)
class DifferenceQuotientRow:
    h: Fraction
    h_label: str
    side: str  # "Kiri (h < 0)" atau "Kanan (h > 0)"
    x_plus_h: Fraction
    f_x_plus_h: Fraction
    quotient: Fraction


@dataclass(frozen=True)
class NeighborhoodValueRow:
    h: Fraction
    x_val: Fraction
    branch_label: str
    f_val: Fraction


@dataclass(frozen=True)
class PiecewiseVerificationRow:
    label: str
    exact_val: Fraction
    numeric_approx: Fraction
    abs_diff: float


@dataclass(frozen=True)
class PiecewiseResult:
    left_raw: str
    right_raw: str
    a_raw: str
    f1: Polynomial
    f2: Polynomial
    a: Fraction
    f1_latex: str
    f2_latex: str
    a_latex: str
    fa: Fraction
    left_limit: Fraction
    right_limit: Fraction
    is_continuous: bool
    continuity_reason: str
    f1_prime: Polynomial
    f2_prime: Polynomial
    branch_left_deriv: Fraction
    branch_right_deriv: Fraction
    left_deriv: Fraction | None
    right_deriv: Fraction | None
    is_differentiable: bool
    derivative_at_a: Fraction | None
    status_label: str  # "Diferensiabel", "Tidak Diferensiabel (Patahan)", "Tidak Diferensiabel (Tidak Kontinu)"
    conclusion_reason: str
    steps: tuple[DerivativeStep, ...]
    diff_quotient_rows: tuple[DifferenceQuotientRow, ...]
    neighborhood_rows: tuple[NeighborhoodValueRow, ...]
    verification_rows: tuple[PiecewiseVerificationRow, ...]
    piecewise_latex: str
    summary_latex: str

    def evaluate_f_float(self, x: float) -> float:
        a_f = float(self.a)
        if x < a_f:
            return self.f1.evaluate_float(x)
        return self.f2.evaluate_float(x)


def _parse_branch_polynomial(raw: str, branch_name: str) -> Polynomial:
    if not isinstance(raw, str) or not raw.strip():
        raise ParseError(f"Cabang {branch_name} tidak boleh kosong.")
    ast = parse_expression(raw)
    poly = try_as_polynomial(ast, max_degree=6)
    if poly is None:
        raise MathDomainError(
            f"Cabang {branch_name} harus berupa polinomial (tidak boleh memuat pembagian dengan variabel x)."
        )
    if poly.degree > 2:
        raise MathDomainError(
            f"Derajat cabang {branch_name} ({poly.degree}) melebihi batas maksimal 2 (hanya linear atau kuadrat)."
        )
    return poly


def analyze_piecewise(left_raw: str, right_raw: str, a_raw: str) -> PiecewiseResult:
    """Menganalisis kontinuitas dan diferensiabilitas fungsi potongan di x = a."""
    f1 = _parse_branch_polynomial(left_raw, "kiri (x < a)")
    f2 = _parse_branch_polynomial(right_raw, "kanan (x >= a)")
    a = parse_constant_fraction(a_raw, label="Titik sambung a")

    f1_l = format_polynomial_latex(f1)
    f2_l = format_polynomial_latex(f2)
    a_l = format_fraction_latex(a)

    fa = f2.evaluate(a)
    left_limit = f1.evaluate(a)
    right_limit = f2.evaluate(a)
    is_continuous = (left_limit == right_limit == fa)

    fa_l = format_fraction_latex(fa)
    ll_l = format_fraction_latex(left_limit)
    rl_l = format_fraction_latex(right_limit)

    if is_continuous:
        continuity_reason = (
            f"Kontinu di x = {format_fraction_plain(a)} karena "
            f"f(a) = {format_fraction_plain(fa)}, "
            f"limit kiri = {format_fraction_plain(left_limit)}, dan "
            f"limit kanan = {format_fraction_plain(right_limit)} (ketiganya sama)."
        )
    else:
        continuity_reason = (
            f"Tidak kontinu di x = {format_fraction_plain(a)} karena "
            f"limit kiri = {format_fraction_plain(left_limit)} tidak sama dengan "
            f"limit kanan / f(a) = {format_fraction_plain(fa)}."
        )

    f1_prime = f1.derivative()
    f2_prime = f2.derivative()
    branch_left_deriv = f1_prime.evaluate(a)
    branch_right_deriv = f2_prime.evaluate(a)

    f1p_l = format_polynomial_latex(f1_prime)
    f2p_l = format_polynomial_latex(f2_prime)
    bld_l = format_fraction_latex(branch_left_deriv)
    brd_l = format_fraction_latex(branch_right_deriv)

    if is_continuous:
        left_deriv: Fraction | None = branch_left_deriv
        right_deriv: Fraction | None = branch_right_deriv
        is_differentiable = (left_deriv == right_deriv)
        if is_differentiable:
            derivative_at_a: Fraction | None = left_deriv
            status_label = "Diferensiabel"
            conclusion_reason = (
                f"Fungsi diferensiabel di x = {format_fraction_plain(a)} karena fungsi kontinu di titik tersebut "
                f"serta turunan kiri dan turunan kanan ada, bernilai hingga, dan sama "
                f"(f'_-({format_fraction_plain(a)}) = f'_+({format_fraction_plain(a)}) = {format_fraction_plain(left_deriv)}). "
                f"Jadi f'({format_fraction_plain(a)}) = {format_fraction_plain(left_deriv)}."
            )
            summary_latex = rf"\text{{Diferensiabel di }} x = {a_l}, \quad f'\left({a_l}\right) = {bld_l}"
        else:
            derivative_at_a = None
            status_label = "Tidak Diferensiabel (Patahan)"
            conclusion_reason = (
                f"Fungsi TIDAK diferensiabel di x = {format_fraction_plain(a)}. "
                f"Meskipun fungsi kontinu di x = {format_fraction_plain(a)} (nilai = {format_fraction_plain(fa)}), "
                f"turunan kiri ({format_fraction_plain(left_deriv)}) tidak sama dengan turunan kanan "
                f"({format_fraction_plain(right_deriv)}), sehingga grafik memiliki patahan (sudut tajam) di x = {format_fraction_plain(a)}."
            )
            summary_latex = rf"\text{{Tidak diferensiabel di }} x = {a_l} \text{{ (patahan: }} {bld_l} \neq {brd_l}\text{{)}}"
    else:
        left_deriv = None
        right_deriv = None
        is_differentiable = False
        derivative_at_a = None
        status_label = "Tidak Diferensiabel (Tidak Kontinu)"
        conclusion_reason = (
            f"Fungsi TIDAK diferensiabel di x = {format_fraction_plain(a)} karena fungsi tidak kontinu di titik tersebut "
            f"(limit kiri = {format_fraction_plain(left_limit)} ≠ f({format_fraction_plain(a)}) = {format_fraction_plain(fa)}). "
            f"Syarat perlu diferensiabilitas adalah kontinuitas, sehingga turunan satu sisi di x = {format_fraction_plain(a)} tidak ada."
        )
        summary_latex = rf"\text{{Tidak diferensiabel di }} x = {a_l} \text{{ (tidak kontinu: }} {ll_l} \neq {fa_l}\text{{)}}"

    piecewise_latex = (
        rf"f(x) = \begin{{cases}} "
        rf"{f1_l}, & x < {a_l} \\ "
        rf"{f2_l}, & x \ge {a_l} "
        rf"\end{{cases}}"
    )

    step4_latex = (
        rf"f\left({a_l}\right) = \lim_{{x \to {a_l}^-}} f(x) = \lim_{{x \to {a_l}^+}} f(x) = {fa_l} \quad (\text{{Kontinu}})"
        if is_continuous
        else rf"\lim_{{x \to {a_l}^-}} f(x) = {ll_l} \neq {fa_l} = f\left({a_l}\right) \quad (\text{{Tidak Kontinu}})"
    )

    if is_continuous:
        step5_latex = (
            rf"f_1'(x) = {f1p_l} \Rightarrow f'_-({a_l}) = {bld_l}"
            r"\\ "
            rf"f_2'(x) = {f2p_l} \Rightarrow f'_+({a_l}) = {brd_l}"
        )
    else:
        step5_latex = (
            r"\text{Turunan kiri dan kanan } f \text{ di } x = " + a_l + r": \text{ tidak ada (fungsi tidak kontinu di } a\text{)}"
            r"\\ "
            rf"\text{{Info turunan cabang saja: }} f_1'({a_l}) = {bld_l}, \quad f_2'({a_l}) = {brd_l}"
        )

    steps = (
        DerivativeStep(
            number=1,
            title="Tuliskan fungsi potongan dan titik sambung x = a",
            latex=piecewise_latex,
        ),
        DerivativeStep(
            number=2,
            title=f"Hitung nilai fungsi f(a) menggunakan aturan x ≥ a (cabang kanan f₂)",
            latex=rf"f\left({a_l}\right) = f_2\left({a_l}\right) = {fa_l}",
        ),
        DerivativeStep(
            number=3,
            title="Hitung limit kiri dan limit kanan di x = a",
            latex=(
                rf"\lim_{{x \to {a_l}^-}} f(x) = f_1\left({a_l}\right) = {ll_l}"
                r"\\ "
                rf"\lim_{{x \to {a_l}^+}} f(x) = f_2\left({a_l}\right) = {rl_l}"
            ),
        ),
        DerivativeStep(
            number=4,
            title="Periksa syarat kontinuitas di x = a",
            latex=step4_latex,
        ),
        DerivativeStep(
            number=5,
            title="Periksa turunan kiri dan turunan kanan di x = a",
            latex=step5_latex,
        ),
        DerivativeStep(
            number=6,
            title="Kesimpulan diferensiabilitas",
            latex=summary_latex,
        ),
    )

    # Tabel hasil bagi selisih dan nilai f di sekitar a
    hs_dq = [
        (Fraction(-1, 10), "-0.1"),
        (Fraction(-1, 100), "-0.01"),
        (Fraction(-1, 1000), "-0.001"),
        (Fraction(1, 1000), "0.001"),
        (Fraction(1, 100), "0.01"),
        (Fraction(1, 10), "0.1"),
    ]
    dq_rows: list[DifferenceQuotientRow] = []
    for h_val, h_lbl in hs_dq:
        x_h = a + h_val
        f_xh = f1.evaluate(x_h) if x_h < a else f2.evaluate(x_h)
        q_val = (f_xh - fa) / h_val
        dq_rows.append(
            DifferenceQuotientRow(
                h=h_val,
                h_label=h_lbl,
                side="Kiri (h < 0)" if h_val < 0 else "Kanan (h > 0)",
                x_plus_h=x_h,
                f_x_plus_h=f_xh,
                quotient=q_val,
            )
        )

    hs_neigh = [
        Fraction(-1, 10),
        Fraction(-1, 100),
        Fraction(-1, 1000),
        Fraction(0, 1),
        Fraction(1, 1000),
        Fraction(1, 100),
        Fraction(1, 10),
    ]
    neigh_rows: list[NeighborhoodValueRow] = []
    for h_val in hs_neigh:
        x_v = a + h_val
        if x_v < a:
            b_lbl = "Kiri (x < a)"
            f_v = f1.evaluate(x_v)
        else:
            b_lbl = "Kanan (x >= a)"
            f_v = f2.evaluate(x_v)
        neigh_rows.append(
            NeighborhoodValueRow(
                h=h_val,
                x_val=x_v,
                branch_label=b_lbl,
                f_val=f_v,
            )
        )

    # Verifikasi numerik turunan cabang dengan selisih sangat kecil
    h_tiny = Fraction(1, 1000000)
    approx_f1 = (f1.evaluate(a) - f1.evaluate(a - h_tiny)) / h_tiny
    approx_f2 = (f2.evaluate(a + h_tiny) - f2.evaluate(a)) / h_tiny
    verif_rows: list[PiecewiseVerificationRow] = [
        PiecewiseVerificationRow(
            label="Turunan cabang kiri f₁'(a) vs selisih kiri (h = -10⁻⁶)",
            exact_val=branch_left_deriv,
            numeric_approx=approx_f1,
            abs_diff=abs(float(branch_left_deriv) - float(approx_f1)),
        ),
        PiecewiseVerificationRow(
            label="Turunan cabang kanan f₂'(a) vs selisih kanan (h = 10⁻⁶)",
            exact_val=branch_right_deriv,
            numeric_approx=approx_f2,
            abs_diff=abs(float(branch_right_deriv) - float(approx_f2)),
        ),
    ]
    if is_differentiable and derivative_at_a is not None:
        approx_center = (f2.evaluate(a + h_tiny) - f1.evaluate(a - h_tiny)) / (2 * h_tiny)
        verif_rows.append(
            PiecewiseVerificationRow(
                label="Turunan dua sisi f'(a) vs selisih pusat (h = 10⁻⁶)",
                exact_val=derivative_at_a,
                numeric_approx=approx_center,
                abs_diff=abs(float(derivative_at_a) - float(approx_center)),
            )
        )

    return PiecewiseResult(
        left_raw=left_raw,
        right_raw=right_raw,
        a_raw=a_raw,
        f1=f1,
        f2=f2,
        a=a,
        f1_latex=f1_l,
        f2_latex=f2_l,
        a_latex=a_l,
        fa=fa,
        left_limit=left_limit,
        right_limit=right_limit,
        is_continuous=is_continuous,
        continuity_reason=continuity_reason,
        f1_prime=f1_prime,
        f2_prime=f2_prime,
        branch_left_deriv=branch_left_deriv,
        branch_right_deriv=branch_right_deriv,
        left_deriv=left_deriv,
        right_deriv=right_deriv,
        is_differentiable=is_differentiable,
        derivative_at_a=derivative_at_a,
        status_label=status_label,
        conclusion_reason=conclusion_reason,
        steps=steps,
        diff_quotient_rows=tuple(dq_rows),
        neighborhood_rows=tuple(neigh_rows),
        verification_rows=tuple(verif_rows),
        piecewise_latex=piecewise_latex,
        summary_latex=summary_latex,
    )
