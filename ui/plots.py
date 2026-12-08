"""Pembuatan grafik Matplotlib dengan palet cokelat-putih solid tanpa gradasi."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from core.derivative import DerivativeResult
from core.latex import format_fraction_plain, format_root_plain, root_to_float
from core.piecewise import PiecewiseResult

# Palet solid wajib (hanya warna dalam spesifikasi)
C_WHITE = "#FFFFFF"
C_CREAM = "#F6EFE6"
C_SAND = "#E8DAC8"
C_CARAMEL = "#B07A4F"
C_BROWN_MED = "#7A4E2D"
C_BROWN_DARK = "#4B2E1C"
C_ESPRESSO = "#2A1A10"


def _configure_axes(ax: plt.Axes, title: str) -> None:
    ax.set_facecolor(C_WHITE)
    ax.grid(True, color=C_SAND, linestyle="-", linewidth=0.8, alpha=1.0)
    ax.axhline(0, color=C_CARAMEL, linewidth=1.0, zorder=1)
    ax.axvline(0, color=C_CARAMEL, linewidth=1.0, zorder=1)
    for spine in ax.spines.values():
        spine.set_color(C_BROWN_MED)
        spine.set_linewidth(1.1)
    ax.tick_params(colors=C_ESPRESSO, labelsize=9)
    ax.set_xlabel("x", color=C_ESPRESSO, fontsize=10, fontweight="bold")
    ax.set_ylabel("y", color=C_ESPRESSO, fontsize=10, fontweight="bold")
    ax.set_title(title, color=C_BROWN_DARK, fontsize=11, fontweight="bold", pad=10, loc="left")


def _build_intervals(
    x_min: float, x_max: float, breaks: list[float], eps: float = 0.03
) -> list[tuple[float, float]]:
    sorted_breaks = sorted(b for b in breaks if x_min < b < x_max)
    intervals: list[tuple[float, float]] = []
    cur = x_min
    for b in sorted_breaks:
        if b - eps > cur:
            intervals.append((cur, b - eps))
        cur = b + eps
    if x_max > cur:
        intervals.append((cur, x_max))
    return intervals


def plot_derivative_figure(res: DerivativeResult) -> plt.Figure:
    """Menggambar grafik f(x) dan f'(x), menangani asimtot dan lubang dengan tepat."""
    roots_f = [root_to_float(r) for r in res.undefined_roots]
    asymptotes_f = [root_to_float(r) for r in res.asymptote_roots]
    holes_f = [root_to_float(r) for r in res.hole_roots]

    if roots_f:
        center = sum(roots_f) / len(roots_f)
        span = max(5.0, (max(roots_f) - min(roots_f)) + 4.5)
        x_min, x_max = center - span, center + span
    else:
        x_min, x_max = -5.0, 5.0

    intervals = _build_intervals(x_min, x_max, roots_f, eps=0.04)

    fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=160)
    fig.patch.set_facecolor(C_WHITE)
    _configure_axes(ax, f"Grafik f(x) dan f'(x) untuk {res.raw_input}")

    all_y: list[float] = []
    f_segments: list[tuple[np.ndarray, np.ndarray]] = []
    df_segments: list[tuple[np.ndarray, np.ndarray]] = []

    for a_i, b_i in intervals:
        xs = np.linspace(a_i, b_i, 320)
        yf = np.array([res.evaluate_f_float(float(x)) or np.nan for x in xs], dtype=float)
        ydf = np.array([res.evaluate_df_float(float(x)) or np.nan for x in xs], dtype=float)
        f_segments.append((xs, yf))
        df_segments.append((xs, ydf))
        valid_f = yf[np.isfinite(yf)]
        valid_df = ydf[np.isfinite(ydf)]
        if valid_f.size:
            all_y.extend(valid_f.tolist())
        if valid_df.size:
            all_y.extend(valid_df.tolist())

    if all_y:
        arr = np.array(all_y)
        q10, q90 = np.percentile(arr, [8, 92])
        pad = max(2.5, (q90 - q10) * 0.45)
        y_low = max(-35.0, float(q10 - pad))
        y_high = min(35.0, float(q90 + pad))
        if y_high - y_low < 4.0:
            mid = 0.5 * (y_low + y_high)
            y_low, y_high = mid - 3.0, mid + 3.0
    else:
        y_low, y_high = -10.0, 10.0

    clip_limit = max(abs(y_low), abs(y_high)) * 2.2

    labeled_f = False
    labeled_df = False
    for xs, yf in f_segments:
        yf_plot = np.where(np.abs(yf) <= clip_limit, yf, np.nan)
        ax.plot(
            xs,
            yf_plot,
            color=C_BROWN_DARK,
            linewidth=2.3,
            linestyle="-",
            label="f(x)" if not labeled_f else None,
            zorder=3,
        )
        labeled_f = True

    for xs, ydf in df_segments:
        ydf_plot = np.where(np.abs(ydf) <= clip_limit, ydf, np.nan)
        ax.plot(
            xs,
            ydf_plot,
            color=C_BROWN_MED,
            linewidth=1.9,
            linestyle="--",
            label="f'(x)" if not labeled_df else None,
            zorder=3,
        )
        labeled_df = True

    # Garis putus-putus asimtot vertikal
    labeled_asym = False
    for r_obj in res.asymptote_roots:
        r_val = root_to_float(r_obj)
        ax.axvline(
            r_val,
            color=C_CARAMEL,
            linestyle=":",
            linewidth=1.7,
            label=f"Asimtot (x = {format_root_plain(r_obj)})" if not labeled_asym else None,
            zorder=2,
        )
        labeled_asym = True

    # Titik lubang (bulatan kosong) jika ada faktor persekutuan yang tercoret
    labeled_hole = False
    for r_obj in res.hole_roots:
        r_val = root_to_float(r_obj)
        # Estimasi nilai limit dengan rata-rata kiri & kanan sangat dekat
        left_y = res.evaluate_f_float(r_val - 1e-4)
        right_y = res.evaluate_f_float(r_val + 1e-4)
        if left_y is not None and right_y is not None:
            hole_y = 0.5 * (left_y + right_y)
            ax.scatter(
                [r_val],
                [hole_y],
                s=64,
                facecolors=C_WHITE,
                edgecolors=C_BROWN_DARK,
                linewidths=2.0,
                zorder=6,
                label=f"Lubang f(x) di x = {format_root_plain(r_obj)}" if not labeled_hole else None,
            )
            labeled_hole = True

        left_dy = res.evaluate_df_float(r_val - 1e-4)
        right_dy = res.evaluate_df_float(r_val + 1e-4)
        if left_dy is not None and right_dy is not None:
            hole_dy = 0.5 * (left_dy + right_dy)
            ax.scatter(
                [r_val],
                [hole_dy],
                s=52,
                facecolors=C_WHITE,
                edgecolors=C_BROWN_MED,
                linewidths=1.8,
                zorder=6,
            )

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_low, y_high)
    leg = ax.legend(
        loc="best",
        frameon=True,
        facecolor=C_WHITE,
        edgecolor=C_BROWN_MED,
        framealpha=1.0,
        fontsize=9,
    )
    for text in leg.get_texts():
        text.set_color(C_ESPRESSO)

    fig.tight_layout()
    return fig


def plot_piecewise_figure(res: PiecewiseResult) -> plt.Figure:
    """Menggambar kedua cabang fungsi potongan, titik penuh/kosong di x = a, dan garis singgung satu sisi."""
    a_f = float(res.a)
    span = 3.5
    x_min, x_max = a_f - span, a_f + span

    xs_left = np.linspace(x_min, a_f - 1e-4, 240)
    xs_right = np.linspace(a_f, x_max, 240)
    ys_left = np.array([res.f1.evaluate_float(float(x)) for x in xs_left], dtype=float)
    ys_right = np.array([res.f2.evaluate_float(float(x)) for x in xs_right], dtype=float)

    fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=160)
    fig.patch.set_facecolor(C_WHITE)
    _configure_axes(
        ax, f"Grafik Fungsi Potongan di Sekitar x = {format_fraction_plain(res.a)}"
    )

    ax.axvline(
        a_f,
        color=C_SAND,
        linestyle="--",
        linewidth=1.5,
        label=f"Batas x = {format_fraction_plain(res.a)}",
        zorder=1,
    )

    ax.plot(
        xs_left,
        ys_left,
        color=C_BROWN_DARK,
        linewidth=2.4,
        linestyle="-",
        label="Cabang kiri (x < a)",
        zorder=3,
    )
    ax.plot(
        xs_right,
        ys_right,
        color=C_BROWN_MED,
        linewidth=2.4,
        linestyle="-",
        label="Cabang kanan (x ≥ a)",
        zorder=3,
    )

    # Garis singgung satu sisi jika kontinu (memperjelas patahan atau kelancaran)
    fa_f = float(res.fa)
    ll_f = float(res.left_limit)
    if res.is_continuous:
        t_len = 1.4
        m_left = float(res.branch_left_deriv)
        m_right = float(res.branch_right_deriv)
        tx_l = np.array([a_f - t_len, a_f])
        ty_l = fa_f + m_left * (tx_l - a_f)
        tx_r = np.array([a_f, a_f + t_len])
        ty_r = fa_f + m_right * (tx_r - a_f)
        ax.plot(
            tx_l,
            ty_l,
            color=C_CARAMEL,
            linestyle="--",
            linewidth=1.7,
            label="Garis singgung kiri/kanan" if not res.is_differentiable else "Garis singgung di a",
            zorder=4,
        )
        ax.plot(
            tx_r,
            ty_r,
            color=C_CARAMEL,
            linestyle="--",
            linewidth=1.7,
            zorder=4,
        )

    # Titik penuh untuk f(a) = f2(a)
    ax.scatter(
        [a_f],
        [fa_f],
        s=70,
        facecolors=C_BROWN_DARK,
        edgecolors=C_BROWN_DARK,
        linewidths=1.8,
        zorder=6,
        label="Nilai fungsi f(a)",
    )

    # Titik kosong untuk limit kiri jika tidak kontinu
    if not res.is_continuous:
        ax.scatter(
            [a_f],
            [ll_f],
            s=70,
            facecolors=C_WHITE,
            edgecolors=C_BROWN_DARK,
            linewidths=2.0,
            zorder=6,
            label="Limit kiri (tidak termasuk f)",
        )

    all_y = np.concatenate([ys_left, ys_right, np.array([fa_f, ll_f])])
    y_min = float(np.min(all_y))
    y_max = float(np.max(all_y))
    pad = max(1.5, (y_max - y_min) * 0.18)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min - pad, y_max + pad)

    leg = ax.legend(
        loc="best",
        frameon=True,
        facecolor=C_WHITE,
        edgecolor=C_BROWN_MED,
        framealpha=1.0,
        fontsize=8.5,
    )
    for text in leg.get_texts():
        text.set_color(C_ESPRESSO)

    fig.tight_layout()
    return fig
