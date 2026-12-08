"""Aplikasi web interaktif Kalkulator Turunan & Diferensiabilitas (Quiz 3 RL118, Kasus D)."""

from __future__ import annotations

import streamlit as st

from core.derivative import DerivativeResult, differentiate_expression
from core.latex import format_fraction_latex, format_polynomial_latex
from core.parser import ParseError, ast_to_latex, parse_constant_fraction, parse_expression
from core.piecewise import PiecewiseResult, analyze_piecewise
from core.polynomial import MathDomainError
from ui.components import (
    render_alert,
    render_derivative_result,
    render_formulas_and_guide,
    render_piecewise_result,
    render_preview,
)
from ui.styles import inject_custom_styles

st.set_page_config(
    page_title="Kalkulator Turunan & Diferensiabilitas",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def _init_session_state() -> None:
    defaults: dict[str, object] = {
        "deriv_input": "",
        "deriv_result": None,
        "deriv_error": None,
        "deriv_preview_latex": None,
        "pw_left": "",
        "pw_right": "",
        "pw_a": "1",
        "pw_result": None,
        "pw_error": None,
        "pw_preview_latex": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _run_derivative(expr_text: str) -> None:
    st.session_state["deriv_preview_latex"] = None
    st.session_state["deriv_result"] = None
    st.session_state["deriv_error"] = None
    try:
        ast = parse_expression(expr_text)
        st.session_state["deriv_preview_latex"] = rf"f(x) = {ast_to_latex(ast)}"
        res: DerivativeResult = differentiate_expression(expr_text)
        st.session_state["deriv_result"] = res
    except (ParseError, MathDomainError) as exc:
        st.session_state["deriv_error"] = str(exc)
    except Exception:
        st.session_state["deriv_error"] = (
            "Terjadi kesalahan saat memproses ekspresi. Periksa kembali format penulisan fungsi."
        )


def _run_piecewise(left_text: str, right_text: str, a_text: str) -> None:
    st.session_state["pw_preview_latex"] = None
    st.session_state["pw_result"] = None
    st.session_state["pw_error"] = None
    try:
        res: PiecewiseResult = analyze_piecewise(left_text, right_text, a_text)
        st.session_state["pw_preview_latex"] = res.piecewise_latex
        st.session_state["pw_result"] = res
    except (ParseError, MathDomainError) as exc:
        st.session_state["pw_error"] = str(exc)
    except Exception:
        st.session_state["pw_error"] = (
            "Terjadi kesalahan saat menganalisis fungsi potongan. Periksa kembali masukan Anda."
        )


def _on_click_deriv_example(expr: str) -> None:
    st.session_state["deriv_input"] = expr
    _run_derivative(expr)


def _on_click_deriv_clear() -> None:
    st.session_state["deriv_input"] = ""
    st.session_state["deriv_result"] = None
    st.session_state["deriv_error"] = None
    st.session_state["deriv_preview_latex"] = None


def _on_click_pw_example(left_expr: str, right_expr: str, a_expr: str) -> None:
    st.session_state["pw_left"] = left_expr
    st.session_state["pw_right"] = right_expr
    st.session_state["pw_a"] = a_expr
    _run_piecewise(left_expr, right_expr, a_expr)


def _on_click_pw_clear() -> None:
    st.session_state["pw_left"] = ""
    st.session_state["pw_right"] = ""
    st.session_state["pw_a"] = "1"
    st.session_state["pw_result"] = None
    st.session_state["pw_error"] = None
    st.session_state["pw_preview_latex"] = None


def _render_derivative_tab() -> None:
    st.markdown(
        '<div style="font-weight:700; color:#4B2E1C; margin-bottom:6px;">Contoh Cepat (Klik untuk Mengisi &amp; Menghitung)</div>',
        unsafe_allow_html=True,
    )
    examples = [
        ("4x^2 + 3x - 2", "4x² + 3x − 2 (Pangkat)"),
        ("(2x+1)(x-3)", "(2x+1)(x−3) (Hasil Kali)"),
        ("(x+1)/(x-2)", "(x+1)/(x−2) (Hasil Bagi)"),
        ("(x^2+1)(x^2-x)", "(x²+1)(x²−x) (Kuadrat)"),
        ("(x^2+1)/(x+3)", "(x²+1)/(x+3)"),
        ("(x^2-1)/(x-1)", "(x²−1)/(x−1) (Lubang)"),
        ("5", "5 (Konstanta)"),
    ]
    cols = st.columns(4)
    for idx, (expr_val, label) in enumerate(examples):
        with cols[idx % 4]:
            st.button(
                label,
                key=f"ex_deriv_{idx}",
                width="stretch",
                on_click=_on_click_deriv_example,
                args=(expr_val,),
            )
    with cols[len(examples) % 4]:
        st.button(
            "Bersihkan",
            key="ex_deriv_clear",
            width="stretch",
            on_click=_on_click_deriv_clear,
        )

    with st.form("form_derivative", clear_on_submit=False):
        expr_val = st.text_input(
            "Masukkan fungsi f(x):",
            key="deriv_input",
            placeholder="Contoh: 4x^2 + 3x - 2, (2x+1)(x-3), atau (x+1)/(x-2)",
        )
        submitted = st.form_submit_button("Hitung Turunan", type="primary")
        if submitted:
            _run_derivative(expr_val)

    if st.session_state["deriv_preview_latex"]:
        render_preview("Fungsi yang Terbaca", st.session_state["deriv_preview_latex"])

    if st.session_state["deriv_error"]:
        render_alert("Masukan Fungsi Tidak Dapat Diproses", st.session_state["deriv_error"], strong=True)
    elif st.session_state["deriv_result"] is not None:
        render_derivative_result(st.session_state["deriv_result"])
    else:
        st.markdown(
            """
            <div class="empty-state">
                <div style="font-weight:700; color:#4B2E1C; margin-bottom:4px;">Siap Menghitung Turunan Pertama</div>
                <div>Ketik fungsi aljabar pada kolom di atas lalu tekan <strong>Enter</strong> atau klik <strong>Hitung Turunan</strong>, atau pilih salah satu tombol contoh cepat.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_piecewise_tab() -> None:
    st.markdown(
        '<div style="font-weight:700; color:#4B2E1C; margin-bottom:6px;">Contoh Cepat Fungsi Potongan</div>',
        unsafe_allow_html=True,
    )
    pw_examples = [
        ("x^2", "2x - 1", "1", "Diferensiabel (x², 2x−1, a=1)"),
        ("x^2", "3x - 2", "1", "Patahan (x², 3x−2, a=1)"),
        ("3x - 1", "2x + 1", "0", "Tak Kontinu (3x−1, 2x+1, a=0)"),
        ("x^2", "x - 1/4", "1/2", "Pecahan (x², x−1/4, a=1/2)"),
    ]
    cols = st.columns(3)
    for idx, (l_ex, r_ex, a_ex, lbl) in enumerate(pw_examples):
        with cols[idx % 3]:
            st.button(
                lbl,
                key=f"ex_pw_{idx}",
                width="stretch",
                on_click=_on_click_pw_example,
                args=(l_ex, r_ex, a_ex),
            )
    with cols[len(pw_examples) % 3]:
        st.button(
            "Bersihkan",
            key="ex_pw_clear",
            width="stretch",
            on_click=_on_click_pw_clear,
        )

    with st.form("form_piecewise", clear_on_submit=False):
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            left_val = st.text_input(
                "Cabang kiri f₁(x) untuk x < a:",
                key="pw_left",
                placeholder="Contoh: x^2",
            )
        with c2:
            right_val = st.text_input(
                "Cabang kanan f₂(x) untuk x ≥ a:",
                key="pw_right",
                placeholder="Contoh: 2x - 1",
            )
        with c3:
            a_val = st.text_input(
                "Titik sambung a:",
                key="pw_a",
                placeholder="Contoh: 1 atau 1/2",
            )
        submitted_pw = st.form_submit_button("Periksa Diferensiabilitas", type="primary")
        if submitted_pw:
            _run_piecewise(left_val, right_val, a_val)

    if st.session_state["pw_preview_latex"]:
        render_preview("Fungsi Potongan yang Terbaca", st.session_state["pw_preview_latex"])

    if st.session_state["pw_error"]:
        render_alert(
            "Masukan Fungsi Potongan Tidak Valid",
            st.session_state["pw_error"],
            strong=True,
        )
    elif st.session_state["pw_result"] is not None:
        render_piecewise_result(st.session_state["pw_result"])
    else:
        st.markdown(
            """
            <div class="empty-state">
                <div style="font-weight:700; color:#4B2E1C; margin-bottom:4px;">Siap Memeriksa Diferensiabilitas</div>
                <div>Isi kedua cabang polinomial (linear atau kuadrat) serta titik sambung <strong>a</strong> (mendukung bilangan bulat, desimal, dan pecahan seperti <code>1/2</code>), lalu klik <strong>Periksa Diferensiabilitas</strong>.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    _init_session_state()
    inject_custom_styles()

    st.markdown(
        """
        <div class="paper-header">
            <div class="paper-header-kicker">Matematika Dasar RL118 • Kasus D</div>
            <h1>Kalkulator Turunan &amp; Diferensiabilitas</h1>
            <p class="paper-header-sub">
                Perhitungan eksak turunan pertama fungsi aljabar (aturan pangkat, hasil kali, hasil bagi) dan analisis diferensiabilitas fungsi potongan di titik x = a.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_deriv, tab_pw, tab_guide = st.tabs(
        ["Turunan", "Diferensiabilitas", "Rumus & Cara Kerja"]
    )

    with tab_deriv:
        _render_derivative_tab()

    with tab_pw:
        _render_piecewise_tab()

    with tab_guide:
        render_formulas_and_guide()


if __name__ == "__main__":
    main()
