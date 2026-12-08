"""Klasifikasi bentuk fungsi aljabar dan perhitungan turunan pertama secara eksak."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from core.latex import (
    format_fraction_decimal,
    format_fraction_latex,
    format_polynomial_latex,
    format_polynomial_plain,
    format_root_latex,
    format_root_plain,
    format_roots_list_latex,
    root_to_float,
    wrap_paren_if_needed,
)
from core.parser import (
    BinOpNode,
    ExprNode,
    NegNode,
    NumNode,
    ParseError,
    VarNode,
    ast_to_latex,
    parse_expression,
)
from core.polynomial import ExactRoot, MathDomainError, Polynomial, find_real_roots


@dataclass(frozen=True)
class DerivativeStep:
    number: int
    title: str
    latex: str


@dataclass(frozen=True)
class NumericalCheckPoint:
    x_val: Fraction
    exact_deriv: Fraction
    approx_deriv: Fraction
    abs_diff: float


@dataclass(frozen=True)
class DerivativeResult:
    raw_input: str
    input_latex: str
    rule_name: str  # "Aturan Pangkat", "Aturan Hasil Kali", "Aturan Hasil Bagi"
    rule_formula_latex: str
    steps: tuple[DerivativeStep, ...]
    result_latex: str
    result_plain: str
    # Bentuk eksak f dan f' sebagai rasional P(x)/Q(x)
    f_num: Polynomial
    f_den: Polynomial
    df_num: Polynomial
    df_den: Polynomial  # untuk hasil bagi: v^2
    # Info penyederhanaan (jika pembilang dan penyebut punya faktor persekutuan)
    has_common_factor: bool
    simplified_f_latex: str | None
    simplified_df_latex: str | None
    simplified_df_plain: str | None
    simplified_df_num: Polynomial | None
    simplified_df_den: Polynomial | None
    # Domain / titik tak terdefinisi
    undefined_roots: tuple[ExactRoot, ...]
    hole_roots: tuple[ExactRoot, ...]
    asymptote_roots: tuple[ExactRoot, ...]
    domain_note: str
    # Komponen aturan hasil kali / bagi (opsional)
    u_poly: Polynomial | None = None
    v_poly: Polynomial | None = None
    du_poly: Polynomial | None = None
    dv_poly: Polynomial | None = None
    # Verifikasi numerik
    verification_points: tuple[NumericalCheckPoint, ...] = ()

    def evaluate_f_float(self, x: float) -> float | None:
        den_val = self.f_den.evaluate_float(x)
        if abs(den_val) < 1e-12:
            return None
        return self.f_num.evaluate_float(x) / den_val

    def evaluate_df_float(self, x: float) -> float | None:
        den_val = self.df_den.evaluate_float(x)
        if abs(den_val) < 1e-12:
            return None
        return self.df_num.evaluate_float(x) / den_val


def _eval_constant_node(node: ExprNode) -> Fraction:
    if isinstance(node, NumNode):
        return node.value
    if isinstance(node, VarNode):
        raise MathDomainError("Pangkat tidak boleh memuat variabel 'x'.")
    if isinstance(node, NegNode):
        return -_eval_constant_node(node.operand)
    if isinstance(node, BinOpNode):
        left = _eval_constant_node(node.left)
        right = _eval_constant_node(node.right)
        if node.op == "+":
            return left + right
        if node.op == "-":
            return left - right
        if node.op == "*":
            return left * right
        if node.op == "/":
            if right == 0:
                raise MathDomainError("Pembagian dengan nol pada pangkat tidak valid.")
            return left / right
        if node.op == "^":
            if right.denominator != 1:
                raise MathDomainError("Pangkat harus berupa bilangan bulat.")
            return left ** int(right)
    raise MathDomainError("Bentuk pangkat tidak valid.")


def try_as_polynomial(node: ExprNode, max_degree: int = 6) -> Polynomial | None:
    """Mengubah AST menjadi Polynomial jika tidak memuat pembagian bervariabel x."""
    if isinstance(node, NumNode):
        return Polynomial.constant(node.value)
    if isinstance(node, VarNode):
        return Polynomial.x()
    if isinstance(node, NegNode):
        inner = try_as_polynomial(node.operand, max_degree=max_degree)
        return -inner if inner is not None else None
    if isinstance(node, BinOpNode):
        if node.op == "+":
            l = try_as_polynomial(node.left, max_degree=max_degree)
            r = try_as_polynomial(node.right, max_degree=max_degree)
            return (l + r) if (l is not None and r is not None) else None
        if node.op == "-":
            l = try_as_polynomial(node.left, max_degree=max_degree)
            r = try_as_polynomial(node.right, max_degree=max_degree)
            return (l - r) if (l is not None and r is not None) else None
        if node.op == "*":
            l = try_as_polynomial(node.left, max_degree=max_degree)
            r = try_as_polynomial(node.right, max_degree=max_degree)
            if l is None or r is None:
                return None
            if not l.is_zero and not r.is_zero and (l.degree + r.degree > max_degree):
                raise MathDomainError(
                    f"Derajat polinomial hasil perkalian ({l.degree + r.degree}) melebihi batas maksimal {max_degree}."
                )
            return l * r
        if node.op == "/":
            r = try_as_polynomial(node.right, max_degree=max_degree)
            if r is None:
                return None
            if r.is_zero:
                raise MathDomainError("Penyebut bernilai nol, fungsi tidak terdefinisi.")
            if r.degree > 0:
                return None
            l = try_as_polynomial(node.left, max_degree=max_degree)
            if l is None:
                return None
            return l.div_const(r.coeffs[0])
        if node.op == "^":
            exp_val = _eval_constant_node(node.right)
            if exp_val.denominator != 1 or exp_val < 0:
                raise MathDomainError(
                    "Pangkat harus berupa bilangan bulat non-negatif (0, 1, 2, ...)."
                )
            exp_int = int(exp_val)
            base = try_as_polynomial(node.left, max_degree=max_degree)
            if base is None:
                return None
            if not base.is_zero and base.degree * exp_int > max_degree:
                raise MathDomainError(
                    f"Derajat polinomial hasil perpangkatan ({base.degree * exp_int}) melebihi batas maksimal {max_degree}."
                )
            return base ** exp_int
    return None


def _power_rule_term_latex(coeff: Fraction, power: int) -> str:
    """Menyusun langkah turunan aturan pangkat untuk satu suku c*x^n."""
    c_latex = format_fraction_latex(coeff)
    c_wrap = rf"\left({c_latex}\right)" if coeff < 0 or coeff.denominator != 1 else c_latex
    if power == 0:
        return rf"\frac{{d}}{{dx}}\left({c_latex}\right) = 0"
    if power == 1:
        term = "x" if coeff == 1 else ("-x" if coeff == -1 else f"{c_latex}x")
        res = format_fraction_latex(coeff)
        if coeff == 1:
            return rf"\frac{{d}}{{dx}}(x) = 1 \cdot x^{{0}} = 1"
        if coeff == -1:
            return rf"\frac{{d}}{{dx}}(-x) = -1 \cdot x^{{0}} = -1"
        return rf"\frac{{d}}{{dx}}({term}) = {c_wrap} \cdot 1 \cdot x^{{0}} = {res}"
    # power >= 2
    var_part = f"x^{{{power}}}"
    term = var_part if coeff == 1 else (f"-{var_part}" if coeff == -1 else f"{c_latex}{var_part}")
    new_coeff = coeff * power
    new_power = power - 1
    res_var = "x" if new_power == 1 else f"x^{{{new_power}}}"
    new_coeff_latex = format_fraction_latex(new_coeff)
    if new_coeff == 1:
        res_term = res_var
    elif new_coeff == -1:
        res_term = f"-{res_var}"
    else:
        res_term = f"{new_coeff_latex}{res_var}"

    if coeff == 1:
        return rf"\frac{{d}}{{dx}}\left({term}\right) = {power}x^{{{new_power}}} = {res_term}"
    if coeff == -1:
        return rf"\frac{{d}}{{dx}}\left({term}\right) = -{power}x^{{{new_power}}} = {res_term}"
    return rf"\frac{{d}}{{dx}}\left({term}\right) = {c_wrap} \cdot {power}x^{{{new_power}}} = {res_term}"


def _build_verification(
    f_num: Polynomial,
    f_den: Polynomial,
    df_num: Polynomial,
    df_den: Polynomial,
    undefined_floats: list[float],
) -> tuple[NumericalCheckPoint, ...]:
    """Menghitung verifikasi numerik f'(x) vs hasil bagi selisih pusat di 3 titik valid."""
    candidates = [
        Fraction(-2, 1),
        Fraction(-1, 2),
        Fraction(0, 1),
        Fraction(1, 2),
        Fraction(3, 2),
        Fraction(2, 1),
        Fraction(5, 2),
        Fraction(3, 1),
        Fraction(4, 1),
    ]
    h = Fraction(1, 100000)
    points: list[NumericalCheckPoint] = []
    for x0 in candidates:
        x0_f = float(x0)
        if any(abs(x0_f - r) < 0.15 for r in undefined_floats):
            continue
        den_val = f_den.evaluate(x0)
        den_plus = f_den.evaluate(x0 + h)
        den_minus = f_den.evaluate(x0 - h)
        df_den_val = df_den.evaluate(x0)
        if den_val == 0 or den_plus == 0 or den_minus == 0 or df_den_val == 0:
            continue
        exact_d = df_num.evaluate(x0) / df_den_val
        f_plus = f_num.evaluate(x0 + h) / den_plus
        f_minus = f_num.evaluate(x0 - h) / den_minus
        approx_d = (f_plus - f_minus) / (2 * h)
        diff = abs(float(exact_d) - float(approx_d))
        points.append(
            NumericalCheckPoint(
                x_val=x0,
                exact_deriv=exact_d,
                approx_deriv=approx_d,
                abs_diff=diff,
            )
        )
        if len(points) == 3:
            break
    return tuple(points)


def _solve_power_rule(raw_input: str, input_latex: str, poly: Polynomial) -> DerivativeResult:
    if poly.degree > 6:
        raise MathDomainError(
            f"Derajat polinomial ({poly.degree}) melebihi batas maksimal 6."
        )
    deriv = poly.derivative()
    f_latex = format_polynomial_latex(poly)
    df_latex = format_polynomial_latex(deriv)
    df_plain = format_polynomial_plain(deriv)

    steps: list[DerivativeStep] = []
    if input_latex != f_latex:
        steps.append(
            DerivativeStep(
                number=1,
                title="Identifikasi fungsi sebagai polinomial dalam bentuk baku",
                latex=rf"f(x) = {input_latex} = {f_latex}",
            )
        )
    else:
        steps.append(
            DerivativeStep(
                number=1,
                title="Identifikasi fungsi sebagai polinomial (memakai aturan pangkat)",
                latex=rf"f(x) = {f_latex}",
            )
        )

    if poly.is_constant:
        steps.append(
            DerivativeStep(
                number=2,
                title="Turunan fungsi konstanta bernilai nol",
                latex=_power_rule_term_latex(poly.coeffs[0], 0),
            )
        )
        steps.append(
            DerivativeStep(
                number=3,
                title="Hasil akhir turunan pertama",
                latex=rf"f'(x) = 0",
            )
        )
    else:
        term_steps = []
        for power in range(poly.degree, -1, -1):
            coeff = poly.coeffs[power]
            if coeff != 0:
                term_steps.append(_power_rule_term_latex(coeff, power))
        steps.append(
            DerivativeStep(
                number=2,
                title="Terapkan aturan pangkat d/dx(x^n) = n·x^(n-1) pada setiap suku",
                latex=r"\\ ".join(term_steps),
            )
        )
        steps.append(
            DerivativeStep(
                number=3,
                title="Gabungkan hasil turunan tiap suku",
                latex=rf"f'(x) = {df_latex}",
            )
        )

    verif = _build_verification(
        poly, Polynomial.constant(1), deriv, Polynomial.constant(1), []
    )
    return DerivativeResult(
        raw_input=raw_input,
        input_latex=input_latex,
        rule_name="Aturan Pangkat",
        rule_formula_latex=r"\frac{d}{dx}\left(x^n\right) = n \cdot x^{n-1}",
        steps=tuple(steps),
        result_latex=rf"f'(x) = {df_latex}",
        result_plain=f"f'(x) = {df_plain}",
        f_num=poly,
        f_den=Polynomial.constant(1),
        df_num=deriv,
        df_den=Polynomial.constant(1),
        has_common_factor=False,
        simplified_f_latex=None,
        simplified_df_latex=None,
        simplified_df_plain=None,
        simplified_df_num=None,
        simplified_df_den=None,
        undefined_roots=(),
        hole_roots=(),
        asymptote_roots=(),
        domain_note="Terdefinisi untuk semua x ∈ ℝ.",
        verification_points=verif,
    )


def _solve_product_rule(
    raw_input: str, input_latex: str, u: Polynomial, v: Polynomial
) -> DerivativeResult:
    if u.degree > 2 or v.degree > 2:
        raise MathDomainError(
            "Setiap faktor pada aturan hasil kali harus berderajat maksimal 2."
        )
    du = u.derivative()
    dv = v.derivative()
    term1 = du * v
    term2 = u * dv
    total = term1 + term2
    f_expanded = u * v

    u_l = format_polynomial_latex(u)
    v_l = format_polynomial_latex(v)
    du_l = format_polynomial_latex(du)
    dv_l = format_polynomial_latex(dv)
    t1_l = format_polynomial_latex(term1)
    t2_l = format_polynomial_latex(term2)
    tot_l = format_polynomial_latex(total)
    tot_plain = format_polynomial_plain(total)

    steps = (
        DerivativeStep(
            number=1,
            title="Identifikasi faktor u(x) dan v(x) untuk aturan hasil kali",
            latex=rf"u(x) = {u_l}, \quad v(x) = {v_l}",
        ),
        DerivativeStep(
            number=2,
            title="Hitung turunan masing-masing faktor (aturan pangkat)",
            latex=rf"u'(x) = {du_l}, \quad v'(x) = {dv_l}",
        ),
        DerivativeStep(
            number=3,
            title="Hitung komponen u'v dan uv'",
            latex=(
                rf"u'v = {wrap_paren_if_needed(du, du_l)} \cdot {wrap_paren_if_needed(v, v_l)} = {t1_l}"
                r"\\ "
                rf"uv' = {wrap_paren_if_needed(u, u_l)} \cdot {wrap_paren_if_needed(dv, dv_l)} = {t2_l}"
            ),
        ),
        DerivativeStep(
            number=4,
            title="Jumlahkan dan sederhanakan (uv)' = u'v + uv'",
            latex=rf"f'(x) = {wrap_paren_if_needed(term1, t1_l)} + {wrap_paren_if_needed(term2, t2_l)} = {tot_l}",
        ),
    )

    verif = _build_verification(
        f_expanded, Polynomial.constant(1), total, Polynomial.constant(1), []
    )
    return DerivativeResult(
        raw_input=raw_input,
        input_latex=input_latex,
        rule_name="Aturan Hasil Kali",
        rule_formula_latex=r"(uv)' = u'v + uv'",
        steps=steps,
        result_latex=rf"f'(x) = {tot_l}",
        result_plain=f"f'(x) = {tot_plain}",
        f_num=f_expanded,
        f_den=Polynomial.constant(1),
        df_num=total,
        df_den=Polynomial.constant(1),
        has_common_factor=False,
        simplified_f_latex=None,
        simplified_df_latex=None,
        simplified_df_plain=None,
        simplified_df_num=None,
        simplified_df_den=None,
        undefined_roots=(),
        hole_roots=(),
        asymptote_roots=(),
        domain_note="Terdefinisi untuk semua x ∈ ℝ.",
        u_poly=u,
        v_poly=v,
        du_poly=du,
        dv_poly=dv,
        verification_points=verif,
    )


def _format_rational_latex(num: Polynomial, den: Polynomial) -> str:
    if den.is_constant:
        reduced = num.div_const(den.coeffs[0])
        return format_polynomial_latex(reduced)
    return rf"\frac{{{format_polynomial_latex(num)}}}{{{format_polynomial_latex(den)}}}"


def _format_rational_plain(num: Polynomial, den: Polynomial) -> str:
    if den.is_constant:
        reduced = num.div_const(den.coeffs[0])
        return format_polynomial_plain(reduced)
    num_s = format_polynomial_plain(num)
    den_s = format_polynomial_plain(den)
    if sum(1 for c in num.coeffs if c != 0) > 1:
        num_s = f"({num_s})"
    if sum(1 for c in den.coeffs if c != 0) > 1:
        den_s = f"({den_s})"
    return f"{num_s}/{den_s}"


def _solve_quotient_rule(
    raw_input: str, input_latex: str, u: Polynomial, v: Polynomial
) -> DerivativeResult:
    if v.is_zero:
        raise MathDomainError("Penyebut bernilai nol, fungsi tidak terdefinisi.")
    if u.degree > 2:
        raise MathDomainError(
            f"Derajat pembilang ({u.degree}) melebihi batas maksimal 2 pada aturan hasil bagi."
        )
    if v.degree > 2:
        raise MathDomainError(
            f"Derajat penyebut ({v.degree}) melebihi batas maksimal 2 pada aturan hasil bagi."
        )

    du = u.derivative()
    dv = v.derivative()
    term_u_dv = u * dv
    term_du_v = du * v
    deriv_num = term_du_v - term_u_dv
    deriv_den = v * v

    v_roots_info = find_real_roots(v)
    undefined_roots = v_roots_info.roots

    # Cek faktor persekutuan u dan v
    common_uv = u.gcd(v)
    has_common = common_uv.degree >= 1

    hole_roots: list[ExactRoot] = []
    asymptote_roots: list[ExactRoot] = []

    if has_common:
        u_simp, _ = u.divmod_poly(common_uv)
        v_simp, _ = v.divmod_poly(common_uv)
        # Normalisasi penyebut agar koefisien utama rapi
        if not v_simp.is_zero:
            lead_v = v_simp.leading_coeff
            if v_simp.degree == 0:
                u_simp = u_simp.div_const(lead_v)
                v_simp = Polynomial.constant(1)
            else:
                v_prim = v_simp.nice_primitive()
                scale_factor = v_prim.leading_coeff / v_simp.leading_coeff
                v_simp = v_prim
                u_simp = u_simp.scale(scale_factor)

        v_simp_roots = set(find_real_roots(v_simp).roots) if v_simp.degree >= 1 else set()
        for r in undefined_roots:
            if r in v_simp_roots:
                asymptote_roots.append(r)
            else:
                hole_roots.append(r)

        # Sederhanakan juga turunan (u'v - uv') / v^2
        common_df = deriv_num.gcd(deriv_den)
        df_num_simp, _ = deriv_num.divmod_poly(common_df)
        df_den_simp, _ = deriv_den.divmod_poly(common_df)
        if df_den_simp.degree == 0:
            df_num_simp = df_num_simp.div_const(df_den_simp.coeffs[0])
            df_den_simp = Polynomial.constant(1)
        else:
            df_den_prim = df_den_simp.nice_primitive()
            scale_d = df_den_prim.leading_coeff / df_den_simp.leading_coeff
            df_den_simp = df_den_prim
            df_num_simp = df_num_simp.scale(scale_d)

        simplified_f_latex = _format_rational_latex(u_simp, v_simp)
        simplified_df_latex = _format_rational_latex(df_num_simp, df_den_simp)
        simplified_df_plain = _format_rational_plain(df_num_simp, df_den_simp)
    else:
        asymptote_roots = list(undefined_roots)
        df_num_simp = None
        df_den_simp = None
        simplified_f_latex = None
        simplified_df_latex = None
        simplified_df_plain = None

    u_l = format_polynomial_latex(u)
    v_l = format_polynomial_latex(v)
    du_l = format_polynomial_latex(du)
    dv_l = format_polynomial_latex(dv)
    t1_l = format_polynomial_latex(term_du_v)
    t2_l = format_polynomial_latex(term_u_dv)
    num_l = format_polynomial_latex(deriv_num)
    v_sq_latex = rf"({v_l})^{{2}}" if sum(1 for c in v.coeffs if c != 0) > 1 or v.leading_coeff < 0 else rf"{v_l}^{{2}}"
    # Untuk kasus seperti v = x, x^2 tidak perlu kurung; untuk x-2 -> (x-2)^2
    if v.degree == 1 and v.coeffs[0] == 0 and v.coeffs[1] == 1:
        v_sq_latex = r"x^{2}"
    else:
        v_sq_latex = rf"\left({v_l}\right)^{{2}}"

    quotient_result_latex = rf"\frac{{{num_l}}}{{{v_sq_latex}}}"
    v_plain = format_polynomial_plain(v)
    v_sq_plain = f"({v_plain})^2" if (sum(1 for c in v.coeffs if c != 0) > 1 or v.leading_coeff < 0) else f"{v_plain}^2"
    num_plain = format_polynomial_plain(deriv_num)
    if sum(1 for c in deriv_num.coeffs if c != 0) > 1:
        num_plain_wrap = f"({num_plain})"
    else:
        num_plain_wrap = num_plain
    quotient_result_plain = f"{num_plain_wrap}/{v_sq_plain}"

    if undefined_roots:
        roots_l = format_roots_list_latex(undefined_roots)
        roots_plain = ", ".join(format_root_plain(r) for r in undefined_roots)
        cond_latex = rf", \quad x \neq {roots_l}"
        domain_note = f"f dan f' tidak terdefinisi di x = {roots_plain} (penyebut bernilai nol)."
        if has_common and hole_roots:
            hole_plain = ", ".join(
                (str(r) if isinstance(r, Fraction) else r.to_plain()) for r in hole_roots
            )
            domain_note += f" Terdapat lubang pada fungsi di x = {hole_plain}."
    else:
        cond_latex = ""
        domain_note = "Penyebut tidak memiliki akar real (v(x) ≠ 0 untuk semua x ∈ ℝ)."

    steps: list[DerivativeStep] = [
        DerivativeStep(
            number=1,
            title="Identifikasi pembilang u(x), penyebut v(x), dan syarat domain v(x) ≠ 0",
            latex=(
                rf"u(x) = {u_l}, \quad v(x) = {v_l}"
                + (rf", \quad v(x) \neq 0 \Rightarrow x \neq {format_roots_list_latex(undefined_roots)}" if undefined_roots else r", \quad v(x) \neq 0 \;\forall x \in \mathbb{R}")
            ),
        ),
        DerivativeStep(
            number=2,
            title="Hitung turunan pembilang dan penyebut",
            latex=rf"u'(x) = {du_l}, \quad v'(x) = {dv_l}",
        ),
        DerivativeStep(
            number=3,
            title="Hitung pembilang aturan hasil bagi u'v - uv' dan ekspansikan",
            latex=(
                rf"u'v = {wrap_paren_if_needed(du, du_l)} \cdot {wrap_paren_if_needed(v, v_l)} = {t1_l}"
                r"\\ "
                rf"uv' = {wrap_paren_if_needed(u, u_l)} \cdot {wrap_paren_if_needed(dv, dv_l)} = {t2_l}"
                r"\\ "
                rf"u'v - uv' = {wrap_paren_if_needed(term_du_v, t1_l)} - {wrap_paren_if_needed(term_u_dv, t2_l)} = {num_l}"
            ),
        ),
        DerivativeStep(
            number=4,
            title="Susun hasil aturan hasil bagi (u/v)' = (u'v - uv') / v²",
            latex=rf"f'(x) = {quotient_result_latex}{cond_latex}",
        ),
    ]

    if has_common and simplified_df_latex is not None:
        common_l = format_polynomial_latex(common_uv.nice_primitive())
        steps.append(
            DerivativeStep(
                number=5,
                title="Penyederhanaan faktor persekutuan (dengan tetap menjaga syarat domain)",
                latex=(
                    rf"\text{{Faktor persekutuan }} u \text{{ dan }} v: \; ({common_l})"
                    r"\\ "
                    rf"f(x) = {simplified_f_latex}, \quad f'(x) = {simplified_df_latex} \quad \text{{untuk }} x \neq {format_roots_list_latex(undefined_roots)}"
                ),
            )
        )

    verif = _build_verification(
        u, v, deriv_num, deriv_den, [root_to_float(r) for r in undefined_roots]
    )

    return DerivativeResult(
        raw_input=raw_input,
        input_latex=input_latex,
        rule_name="Aturan Hasil Bagi",
        rule_formula_latex=r"\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}, \quad v(x) \neq 0",
        steps=tuple(steps),
        result_latex=rf"f'(x) = {quotient_result_latex}{cond_latex}",
        result_plain=f"f'(x) = {quotient_result_plain}" + (f", x != {roots_plain}" if undefined_roots else ""),
        f_num=u,
        f_den=v,
        df_num=deriv_num,
        df_den=deriv_den,
        has_common_factor=has_common,
        simplified_f_latex=simplified_f_latex,
        simplified_df_latex=simplified_df_latex,
        simplified_df_plain=simplified_df_plain,
        simplified_df_num=df_num_simp,
        simplified_df_den=df_den_simp,
        undefined_roots=tuple(undefined_roots),
        hole_roots=tuple(hole_roots),
        asymptote_roots=tuple(asymptote_roots),
        domain_note=domain_note,
        u_poly=u,
        v_poly=v,
        du_poly=du,
        dv_poly=dv,
        verification_points=verif,
    )


def _flatten_mul_factors(node: ExprNode) -> list[ExprNode]:
    if isinstance(node, BinOpNode) and node.op == "*":
        return _flatten_mul_factors(node.left) + _flatten_mul_factors(node.right)
    return [node]


def _unwrap_neg(node: ExprNode) -> tuple[int, ExprNode]:
    sign = 1
    cur = node
    while isinstance(cur, NegNode):
        sign *= -1
        cur = cur.operand
    return sign, cur


def differentiate_expression(raw_input: str) -> DerivativeResult:
    """Mem-parsing, mengklasifikasikan bentuk fungsi, dan menghitung turunan pertama."""
    ast = parse_expression(raw_input)
    input_latex = ast_to_latex(ast)

    sign, core = _unwrap_neg(ast)

    # Kasus 1: Pembagian di tingkat teratas (u / v)
    if isinstance(core, BinOpNode) and core.op == "/":
        den_poly = try_as_polynomial(core.right, max_degree=6)
        if den_poly is None:
            raise MathDomainError(
                "Bentuk pecahan bertingkat (penyebut memuat pecahan bervariabel x) tidak didukung. "
                "Tulis sebagai pembagian dua polinomial u(x)/v(x)."
            )
        if den_poly.is_zero:
            raise MathDomainError("Penyebut bernilai nol, fungsi tidak terdefinisi.")
        num_poly = try_as_polynomial(core.left, max_degree=6)
        if num_poly is None:
            raise MathDomainError(
                "Bentuk pecahan bertingkat (pembilang memuat pecahan bervariabel x) tidak didukung. "
                "Tulis sebagai pembagian dua polinomial u(x)/v(x)."
            )
        if sign == -1:
            num_poly = -num_poly
        if den_poly.degree == 0:
            poly = num_poly.div_const(den_poly.coeffs[0])
            return _solve_power_rule(raw_input, input_latex, poly)
        return _solve_quotient_rule(raw_input, input_latex, num_poly, den_poly)

    # Kasus 2: Perkalian di tingkat teratas
    if isinstance(core, BinOpNode) and core.op == "*":
        raw_factors = _flatten_mul_factors(core)
        poly_factors: list[Polynomial] = []
        quot_factors: list[tuple[Polynomial, Polynomial]] = []
        overall_sign = sign

        for f in raw_factors:
            f_sign, f_core = _unwrap_neg(f)
            overall_sign *= f_sign
            if isinstance(f_core, BinOpNode) and f_core.op == "/":
                d_poly = try_as_polynomial(f_core.right, max_degree=6)
                n_poly = try_as_polynomial(f_core.left, max_degree=6)
                if d_poly is None or n_poly is None:
                    raise MathDomainError(
                        "Perkalian yang memuat pecahan bertingkat tidak didukung."
                    )
                if d_poly.is_zero:
                    raise MathDomainError("Penyebut bernilai nol, fungsi tidak terdefinisi.")
                if d_poly.degree == 0:
                    poly_factors.append(n_poly.div_const(d_poly.coeffs[0]))
                else:
                    quot_factors.append((n_poly, d_poly))
            else:
                p = try_as_polynomial(f_core, max_degree=6)
                if p is None:
                    raise MathDomainError(
                        "Salah satu faktor memuat pembagian bervariabel x yang tidak didukung dalam perkalian. "
                        "Gunakan bentuk (u(x))/(v(x)) atau dua faktor polinomial."
                    )
                poly_factors.append(p)

        if quot_factors:
            if len(quot_factors) == 1 and all(p.is_constant for p in poly_factors):
                const_mult = Fraction(overall_sign)
                for p in poly_factors:
                    const_mult *= p.coeffs[0]
                u_q, v_q = quot_factors[0]
                return _solve_quotient_rule(
                    raw_input, input_latex, u_q.scale(const_mult), v_q
                )
            raise MathDomainError(
                "Perkalian antara pecahan bervariabel x dengan faktor polinomial tidak didukung. "
                "Gabungkan menjadi satu pecahan u(x)/v(x) berderajat <= 2."
            )

        const_mult = Fraction(overall_sign)
        non_const: list[Polynomial] = []
        for p in poly_factors:
            if p.is_constant:
                const_mult *= p.coeffs[0]
            else:
                non_const.append(p)

        if const_mult == 0 or len(non_const) == 0:
            return _solve_power_rule(raw_input, input_latex, Polynomial.constant(const_mult if len(non_const) == 0 else 0))

        if len(non_const) == 1:
            return _solve_power_rule(raw_input, input_latex, non_const[0].scale(const_mult))

        if len(non_const) == 2:
            u_p = non_const[0].scale(const_mult)
            v_p = non_const[1]
            return _solve_product_rule(raw_input, input_latex, u_p, v_p)

        raise MathDomainError(
            f"Perkalian {len(non_const)} faktor polinomial non-konstan tidak didukung. "
            "Aturan hasil kali hanya menerima tepat dua faktor polinomial non-konstan."
        )

    # Kasus 3: Polinomial tunggal (penjumlahan, pengurangan, perpangkatan kurung, suku tunggal)
    if isinstance(core, BinOpNode) and core.op == "^":
        base_poly = try_as_polynomial(core.left, max_degree=6)
        if base_poly is None:
            raise MathDomainError(
                "Perpangkatan pada bentuk pecahan tidak didukung. "
                "Tulis sebagai satu pembagian polinomial berderajat <= 2."
            )

    poly = try_as_polynomial(core, max_degree=6)
    if poly is None:
        raise MathDomainError(
            "Bentuk penjumlahan/pengurangan dengan pecahan bervariabel x tidak didukung atau ambigu. "
            "Jika maksud Anda pembagian dua polinomial, gunakan tanda kurung: (x+1)/(x-2)."
        )
    if sign == -1:
        poly = -poly
    return _solve_power_rule(raw_input, input_latex, poly)
