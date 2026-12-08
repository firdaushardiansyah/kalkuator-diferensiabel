"""Pengujian integrasi antarmuka Streamlit menggunakan AppTest."""

from __future__ import annotations

import logging
from pathlib import Path
import warnings
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_initial_render_and_tabs_no_exceptions():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception
    assert len(at.tabs) == 3


def test_derivative_quick_examples_and_form_submit():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Klik tombol contoh cepat pertama (4x^2 + 3x - 2)
    ex_btn = [b for b in at.button if b.key == "ex_deriv_0"][0]
    ex_btn.click().run()
    assert not at.exception
    assert at.session_state["deriv_input"] == "4x^2 + 3x - 2"
    assert at.session_state["deriv_result"].result_plain == "f'(x) = 8x + 3"

    # Klik tombol contoh cepat lubang (x^2-1)/(x-1)
    hole_btn = [b for b in at.button if b.key == "ex_deriv_5"][0]
    hole_btn.click().run()
    assert not at.exception
    assert at.session_state["deriv_result"].has_common_factor is True
    assert at.session_state["deriv_result"].simplified_df_plain == "1"

    # Ketik manual (2x+1)(x-3) ke input form lalu klik submit
    deriv_input = [t for t in at.text_input if t.key == "deriv_input"][0]
    deriv_input.set_value("(2x+1)(x-3)")
    submit_btn = [b for b in at.button if "Hitung Turunan" in b.label][0]
    submit_btn.click().run()
    assert not at.exception
    assert at.session_state["deriv_result"].rule_name == "Aturan Hasil Kali"
    assert at.session_state["deriv_result"].result_plain == "f'(x) = 4x - 5"


def test_derivative_invalid_inputs_no_crash():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    for bad in ["", "(x+1", "(x+1)/0", "abc", "x^3/(x^2)", "x+1/x-2", "__import__('os')", "2x+*3"]:
        deriv_input = [t for t in at.text_input if t.key == "deriv_input"][0]
        deriv_input.set_value(bad)
        submit_btn = [b for b in at.button if "Hitung Turunan" in b.label][0]
        submit_btn.click().run()
        assert not at.exception
        assert at.session_state["deriv_error"] is not None
        assert at.session_state["deriv_result"] is None


def test_piecewise_quick_examples_and_manual_submit():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Klik contoh patahan
    pw_btn = [b for b in at.button if b.key == "ex_pw_1"][0]
    pw_btn.click().run()
    assert not at.exception
    assert at.session_state["pw_result"].status_label == "Tidak Diferensiabel (Patahan)"

    # Isi manual kasus pecahan a = 1/2
    left_in = [t for t in at.text_input if t.key == "pw_left"][0]
    right_in = [t for t in at.text_input if t.key == "pw_right"][0]
    a_in = [t for t in at.text_input if t.key == "pw_a"][0]
    left_in.set_value("x^2")
    right_in.set_value("x - 1/4")
    a_in.set_value("1/2")
    submit_pw = [b for b in at.button if "Periksa Diferensiabilitas" in b.label][0]
    submit_pw.click().run()
    assert not at.exception
    assert at.session_state["pw_result"].is_differentiable is True
    assert str(at.session_state["pw_result"].derivative_at_a) == "1"

    # Uji a tidak valid
    a_in = [t for t in at.text_input if t.key == "pw_a"][0]
    a_in.set_value("abc")
    submit_pw = [b for b in at.button if "Periksa Diferensiabilitas" in b.label][0]
    submit_pw.click().run()
    assert not at.exception
    assert at.session_state["pw_error"] is not None


def test_no_streamlit_deprecation_warnings(caplog):
    with caplog.at_level(logging.WARNING):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            at = AppTest.from_file(APP_PATH, default_timeout=15)
            at.run()
            ex_btn = [b for b in at.button if b.key == "ex_deriv_2"][0]
            ex_btn.click().run()
            pw_btn = [b for b in at.button if b.key == "ex_pw_0"][0]
            pw_btn.click().run()

    dep_msgs = [
        str(w.message)
        for w in caught
        if "use_container_width" in str(w.message) or "deprecated" in str(w.message).lower()
    ]
    log_deps = [
        rec.message
        for rec in caplog.records
        if "use_container_width" in rec.message or "deprecated" in rec.message.lower()
    ]
    assert dep_msgs == [] and log_deps == [], f"Ditemukan warning depresiasi: {dep_msgs + log_deps}"
