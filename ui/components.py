"""Komponen rendering UI HTML/LaTeX kustom tanpa widget peringatan bawaan Streamlit."""

from __future__ import annotations

import html
import matplotlib.pyplot as plt
import streamlit as st

from core.derivative import DerivativeResult, DerivativeStep
from core.latex import (
    format_fraction_decimal,
    format_fraction_plain,
    format_polynomial_plain,
)
from core.piecewise import PiecewiseResult
from ui.plots import plot_derivative_figure, plot_piecewise_figure


def render_alert(title: str, message: str, strong: bool = True) -> None:
    """Menampilkan kotak peringatan/galat dengan gaya cokelat-putih solid."""
    cls = "alert-box" if strong else "alert-box-soft"
    prefix = "[!] " if strong else "[i] "
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="alert-title">{prefix}{html.escape(title)}</div>
            <div>{html.escape(message)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_preview(label: str, latex_expr: str) -> None:
    """Menampilkan pratinjau fungsi yang terbaca oleh parser dalam format LaTeX."""
    st.markdown(
        f"""
        <div class="preview-box">
            <div class="preview-caption">{html.escape(label)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(latex_expr)


def render_steps(steps: tuple[DerivativeStep, ...]) -> None:
    """Menampilkan langkah penyelesaian bernomor layaknya di kertas kerja ilmiah."""
    for step in steps:
        st.markdown(
            f"""
            <div class="step-card">
                <div class="step-header">
                    <span class="step-num">Langkah {step.number}</span>
                    {html.escape(step.title)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.latex(step.latex)


def render_derivative_result(res: DerivativeResult) -> None:
    """Merender seluruh hasil perhitungan turunan pertama, domain, grafik, dan verifikasi."""
    st.markdown('<div class="section-label">Hasil Perhitungan Turunan</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div style="margin-bottom: 10px;">
            <span class="rule-pill">Aturan Dipilih: {html.escape(res.rule_name)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(res.rule_formula_latex)

    st.markdown('<div class="section-label">Langkah Penyelesaian</div>', unsafe_allow_html=True)
    render_steps(res.steps)

    st.markdown(
        """
        <div class="final-box">
            <div class="final-box-title">Hasil Akhir Turunan Pertama</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(res.result_latex)

    if res.has_common_factor and res.simplified_df_latex is not None:
        render_alert(
            "Bentuk Sederhana & Catatan Lubang",
            f"Setelah menyederhanakan faktor persekutuan: f'(x) = {res.simplified_df_plain} (hanya untuk x di luar titik tak terdefinisi). {res.domain_note}",
            strong=False,
        )
    elif res.undefined_roots:
        render_alert("Catatan Domain Fungsi", res.domain_note, strong=True)
    else:
        render_alert("Domain Fungsi", res.domain_note, strong=False)

    with st.expander("Salin Hasil dalam Format LaTeX"):
        latex_copy = res.result_latex
        if res.has_common_factor and res.simplified_df_latex is not None:
            latex_copy += f"\n% Bentuk sederhana (x di luar domain terlarang):\nf'(x) = {res.simplified_df_latex}"
        st.code(latex_copy, language="latex")

    st.markdown('<div class="section-label">Grafik f(x) dan f\'(x)</div>', unsafe_allow_html=True)
    fig = plot_derivative_figure(res)
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    st.markdown('<div class="section-label">Verifikasi Numerik Otomatis</div>', unsafe_allow_html=True)
    if res.verification_points:
        rows_html = []
        for pt in res.verification_points:
            rows_html.append(
                "<tr>"
                f"<td>{html.escape(format_fraction_plain(pt.x_val))}</td>"
                f"<td>{html.escape(format_fraction_plain(pt.exact_deriv))} ({html.escape(format_fraction_decimal(pt.exact_deriv, 6))})</td>"
                f"<td>{html.escape(format_fraction_decimal(pt.approx_deriv, 8))}</td>"
                f"<td>{pt.abs_diff:.2e}</td>"
                "</tr>"
            )
        st.markdown(
            f"""
            <div class="table-scroll">
                <table class="paper-table">
                    <thead>
                        <tr>
                            <th>Titik Uji x</th>
                            <th>Nilai Eksak f'(x)</th>
                            <th>Hasil Bagi Selisih Pusat (h = 10⁻⁵)</th>
                            <th>Selisih Mutlak</th>
                        </tr>
                    </thead>
                    <tbody>
                        {"".join(rows_html)}
                    </tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_piecewise_result(res: PiecewiseResult) -> None:
    """Merender analisis kontinuitas, diferensiabilitas, tabel pendukung, dan grafik potongan."""
    st.markdown('<div class="section-label">Ringkasan Evaluasi di x = a</div>', unsafe_allow_html=True)

    cont_badge = (
        '<span class="status-badge-filled">&#9679; Kontinu di a</span>'
        if res.is_continuous
        else '<span class="status-badge-outline">&#9675; Tidak Kontinu di a</span>'
    )
    diff_badge = (
        '<span class="status-badge-filled">&#9679; Diferensiabel</span>'
        if res.is_differentiable
        else f'<span class="status-badge-outline">&#9675; {html.escape(res.status_label)}</span>'
    )

    st.markdown(
        f'<div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:10px;">{cont_badge}{diff_badge}</div>',
        unsafe_allow_html=True,
    )

    ld_str = (
        f"{format_fraction_plain(res.left_deriv)}"
        if res.left_deriv is not None
        else "Tidak ada (tidak kontinu)"
    )
    rd_str = (
        f"{format_fraction_plain(res.right_deriv)}"
        if res.right_deriv is not None
        else "Tidak ada (tidak kontinu)"
    )

    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric-cell">
                <div class="metric-cell-label">Nilai f(a)</div>
                <div class="metric-cell-val">{html.escape(format_fraction_plain(res.fa))}</div>
            </div>
            <div class="metric-cell">
                <div class="metric-cell-label">Limit Kiri (x → a⁻)</div>
                <div class="metric-cell-val">{html.escape(format_fraction_plain(res.left_limit))}</div>
            </div>
            <div class="metric-cell">
                <div class="metric-cell-label">Limit Kanan (x → a⁺)</div>
                <div class="metric-cell-val">{html.escape(format_fraction_plain(res.right_limit))}</div>
            </div>
            <div class="metric-cell">
                <div class="metric-cell-label">Turunan Kiri</div>
                <div class="metric-cell-val">{html.escape(ld_str)}</div>
            </div>
            <div class="metric-cell">
                <div class="metric-cell-label">Turunan Kanan</div>
                <div class="metric-cell-val">{html.escape(rd_str)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not res.is_continuous:
        render_alert(
            "Informasi Tambahan: Turunan Masing-Masing Cabang",
            (
                f"Karena fungsi tidak kontinu di x = {format_fraction_plain(res.a)}, turunan satu sisi f tidak ada. "
                f"Sebagai catatan tambahan, turunan cabang kiri f₁'(a) = {format_fraction_plain(res.branch_left_deriv)} "
                f"(dari f₁'(x) = {format_polynomial_plain(res.f1_prime)}) dan turunan cabang kanan "
                f"f₂'(a) = {format_fraction_plain(res.branch_right_deriv)} (dari f₂'(x) = {format_polynomial_plain(res.f2_prime)})."
            ),
            strong=False,
        )

    st.markdown('<div class="section-label">Langkah Pemeriksaan Runtut</div>', unsafe_allow_html=True)
    render_steps(res.steps)

    st.markdown(
        f"""
        <div class="final-box">
            <div class="final-box-title">Kesimpulan Akhir: {html.escape(res.status_label)}</div>
            <div>{html.escape(res.conclusion_reason)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(res.summary_latex)

    with st.expander("Salin Ringkasan dalam Format LaTeX"):
        st.code(f"{res.piecewise_latex}\n% Kesimpulan:\n{res.summary_latex}", language="latex")

    st.markdown('<div class="section-label">Grafik Fungsi Potongan</div>', unsafe_allow_html=True)
    fig = plot_piecewise_figure(res)
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    st.markdown('<div class="section-label">Tabel Pendukung Numerik</div>', unsafe_allow_html=True)
    render_alert(
        "Catatan Metodologi",
        "Tabel hasil bagi selisih dan nilai sekitar a di bawah ini hanya memperlihatkan pola pendekatan secara numerik. Kesimpulan diferensiabilitas tetap didasarkan sepenuhnya pada perhitungan aljabar eksak di atas.",
        strong=False,
    )

    dq_rows_html = []
    for row in res.diff_quotient_rows:
        dq_rows_html.append(
            "<tr>"
            f"<td>{html.escape(row.side)}</td>"
            f"<td>{html.escape(row.h_label)}</td>"
            f"<td>{html.escape(format_fraction_plain(row.x_plus_h))} ({html.escape(format_fraction_decimal(row.x_plus_h, 5))})</td>"
            f"<td>{html.escape(format_fraction_plain(row.f_x_plus_h))} ({html.escape(format_fraction_decimal(row.f_x_plus_h, 5))})</td>"
            f"<td>{html.escape(format_fraction_plain(row.quotient))} ({html.escape(format_fraction_decimal(row.quotient, 6))})</td>"
            "</tr>"
        )
    st.markdown(
        f"""
        <div style="font-weight:700; color:#4B2E1C; margin-bottom:4px;">Tabel 1. Hasil Bagi Selisih (f(a + h) − f(a)) / h</div>
        <div class="table-scroll">
            <table class="paper-table">
                <thead>
                    <tr>
                        <th>Arah</th>
                        <th>h</th>
                        <th>a + h</th>
                        <th>f(a + h)</th>
                        <th>(f(a + h) − f(a)) / h</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(dq_rows_html)}
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    neigh_rows_html = []
    for row in res.neighborhood_rows:
        neigh_rows_html.append(
            "<tr>"
            f"<td>{html.escape(format_fraction_decimal(row.h, 4))}</td>"
            f"<td>{html.escape(format_fraction_plain(row.x_val))} ({html.escape(format_fraction_decimal(row.x_val, 5))})</td>"
            f"<td>{html.escape(row.branch_label)}</td>"
            f"<td>{html.escape(format_fraction_plain(row.f_val))} ({html.escape(format_fraction_decimal(row.f_val, 5))})</td>"
            "</tr>"
        )
    st.markdown(
        f"""
        <div style="font-weight:700; color:#4B2E1C; margin:10px 0 4px 0;">Tabel 2. Nilai Fungsi f(x) di Sekitar x = {html.escape(format_fraction_plain(res.a))}</div>
        <div class="table-scroll">
            <table class="paper-table">
                <thead>
                    <tr>
                        <th>Pergeseran h</th>
                        <th>x = a + h</th>
                        <th>Cabang Aktif</th>
                        <th>Nilai f(x)</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(neigh_rows_html)}
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-label">Verifikasi Numerik</div>', unsafe_allow_html=True)
    v_rows_html = []
    for v in res.verification_rows:
        v_rows_html.append(
            "<tr>"
            f"<td>{html.escape(v.label)}</td>"
            f"<td>{html.escape(format_fraction_plain(v.exact_val))} ({html.escape(format_fraction_decimal(v.exact_val, 6))})</td>"
            f"<td>{html.escape(format_fraction_decimal(v.numeric_approx, 8))}</td>"
            f"<td>{v.abs_diff:.2e}</td>"
            "</tr>"
        )
    st.markdown(
        f"""
        <div class="table-scroll">
            <table class="paper-table">
                <thead>
                    <tr>
                        <th>Pemeriksaan</th>
                        <th>Nilai Eksak</th>
                        <th>Pendekatan Numerik (h = 10⁻⁶)</th>
                        <th>Selisih Mutlak</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(v_rows_html)}
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_formulas_and_guide() -> None:
    """Merender halaman Rumus & Cara Kerja yang jelas untuk presentasi dan pengguna."""
    st.markdown('<div class="section-label">Rumus Dasar Turunan Pertama</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="step-card">
            <div class="step-header"><span class="step-num">Rumus 1</span>Aturan Pangkat (Polinomial)</div>
            <div>Digunakan apabila fungsi berbentuk jumlah suku-suku polinomial (termasuk konstanta, derajat maksimal 6).</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(r"\frac{d}{dx}\left(x^n\right) = n \cdot x^{n-1}, \qquad \frac{d}{dx}(c) = 0")

    st.markdown(
        """
        <div class="step-card">
            <div class="step-header"><span class="step-num">Rumus 2</span>Aturan Hasil Kali</div>
            <div>Digunakan apabila fungsi berbentuk perkalian dua faktor polinomial non-konstan u(x)·v(x), masing-masing berderajat ≤ 2.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(r"(uv)' = u'v + uv'")

    st.markdown(
        """
        <div class="step-card">
            <div class="step-header"><span class="step-num">Rumus 3</span>Aturan Hasil Bagi</div>
            <div>Digunakan apabila fungsi berbentuk pembagian dua polinomial u(x)/v(x), masing-masing berderajat ≤ 2 dengan penyebut v(x) ≠ 0.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(r"\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}, \quad v(x) \neq 0")

    st.markdown('<div class="section-label">Syarat Diferensiabilitas Fungsi Potongan di x = a</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="step-card">
            <div class="step-header"><span class="step-num">Syarat</span>Kontinuitas dan Kesamaan Turunan Satu Sisi</div>
            <div>Suatu fungsi f diferensiabel di x = a jika dan hanya jika ketiga syarat berikut terpenuhi:</div>
            <ol style="margin-top:6px; margin-bottom:4px; padding-left:20px;">
                <li><strong>Kontinu di a:</strong> nilai f(a), limit kiri, dan limit kanan semuanya ada dan bernilai sama.</li>
                <li><strong>Turunan kiri dan kanan ada &amp; hingga:</strong> diperoleh dari limit hasil bagi selisih masing-masing sisi.</li>
                <li><strong>Turunan kiri = turunan kanan:</strong> tidak terdapat patahan (sudut tajam) di x = a.</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(
        r"\lim_{x \to a^-} f(x) = \lim_{x \to a^+} f(x) = f(a) \quad \text{dan} \quad "
        r"\lim_{h \to 0^-} \frac{f(a+h)-f(a)}{h} = \lim_{h \to 0^+} \frac{f(a+h)-f(a)}{h}"
    )

    st.markdown('<div class="section-label">Alur Kerja &amp; Format Masukan yang Didukung</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="table-scroll">
            <table class="paper-table">
                <thead>
                    <tr>
                        <th>Komponen</th>
                        <th>Aturan Masukan</th>
                        <th>Contoh Valid</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Bilangan &amp; Pecahan</td>
                        <td>Bulat, desimal bertitik (.), atau pecahan p/q</td>
                        <td>5, 0.25, 1/2, -3/4</td>
                    </tr>
                    <tr>
                        <td>Variabel &amp; Pangkat</td>
                        <td>Hanya huruf kecil x; pangkat dengan ^ atau **</td>
                        <td>4x^2 + 3x - 2, (x+1)^2</td>
                    </tr>
                    <tr>
                        <td>Perkalian Implisit</td>
                        <td>Angka/kurung langsung diikuti x atau kurung</td>
                        <td>2x, 3(x+1)(x-2), (2x+1)(x-3)</td>
                    </tr>
                    <tr>
                        <td>Pembagian Polinomial</td>
                        <td>Gunakan tanda kurung di pembilang dan penyebut</td>
                        <td>(x+1)/(x-2), (x^2-1)/(x-1)</td>
                    </tr>
                    <tr>
                        <td>Keamanan Parser</td>
                        <td>Parser recursive-descent sendiri tanpa eval/exec</td>
                        <td>Menolak abc, 1/2x, (x+1)/0</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )
