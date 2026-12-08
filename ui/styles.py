"""Gaya CSS kustom palet cokelat-putih solid dan pemuatan font lokal offline."""

from __future__ import annotations

import base64
from pathlib import Path
import streamlit as st

_FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"


@st.cache_data(show_spinner=False)
def _load_font_face_css() -> str:
    """Membaca berkas font lokal di assets/fonts dan mengubahnya menjadi @font-face."""
    font_specs = [
        ("LoraLocal", "Lora.ttf", "100 900"),
        ("IBMPlexSansLocal", "IBMPlexSans.ttf", "100 700"),
        ("JetBrainsMonoLocal", "JetBrainsMono.ttf", "100 800"),
    ]
    blocks: list[str] = []
    for family, filename, weight_range in font_specs:
        path = _FONTS_DIR / filename
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            blocks.append(
                f"""
@font-face {{
    font-family: '{family}';
    src: url('data:font/ttf;base64,{encoded}') format('truetype');
    font-weight: {weight_range};
    font-style: normal;
    font-display: swap;
}}
"""
            )
    return "\n".join(blocks)


def inject_custom_styles() -> None:
    """Menyuntikkan CSS palet cokelat-putih solid ke halaman Streamlit."""
    font_css = _load_font_face_css()
    css = f"""
<style>
{font_css}

:root {{
    --paper-white: #FFFFFF;
    --cream-bg: #F6EFE6;
    --sand-bg: #E8DAC8;
    --caramel: #B07A4F;
    --brown-med: #7A4E2D;
    --brown-dark: #4B2E1C;
    --espresso: #2A1A10;
    --font-serif: 'LoraLocal', Georgia, 'Times New Roman', serif;
    --font-sans: 'IBMPlexSansLocal', 'Segoe UI', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrainsMonoLocal', 'Consolas', 'Courier New', monospace;
}}

/* Sembunyikan elemen bawaan Streamlit */
#MainMenu,
header[data-testid="stHeader"],
footer,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stDeployButton {{
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
}}

/* Latar halaman dan lebar kolom baca ilmiah */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background-color: #F6EFE6 !important;
    color: #2A1A10 !important;
    font-family: var(--font-sans) !important;
}}

[data-testid="stMainBlockContainer"] {{
    max-width: 960px !important;
    padding: 24px 24px 56px 24px !important;
    margin: 0 auto !important;
}}

/* Scrollbar kustom */
::-webkit-scrollbar {{
    width: 8px;
    height: 8px;
}}
::-webkit-scrollbar-track {{
    background: #E8DAC8;
}}
::-webkit-scrollbar-thumb {{
    background: #B07A4F;
    border-radius: 2px;
}}
::-webkit-scrollbar-thumb:hover {{
    background: #7A4E2D;
}}

/* Tipografi umum */
h1, h2, h3, .paper-title {{
    font-family: var(--font-serif) !important;
    color: #4B2E1C !important;
    letter-spacing: -0.01em;
}}

p, li, span, label, div {{
    color: #2A1A10;
}}

/* Header aplikasi */
.paper-header {{
    background-color: #FFFFFF;
    border: 2px solid #4B2E1C;
    border-radius: 2px;
    padding: 18px 22px;
    margin-bottom: 20px;
    box-shadow: 4px 4px 0 #E8DAC8;
}}
.paper-header-kicker {{
    font-family: var(--font-mono);
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #7A4E2D;
    margin-bottom: 4px;
}}
.paper-header h1 {{
    font-family: var(--font-serif) !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    margin: 0 0 6px 0 !important;
    line-height: 1.25 !important;
    color: #4B2E1C !important;
}}
.paper-header-sub {{
    font-size: 0.96rem;
    color: #2A1A10;
    margin: 0;
    line-height: 1.45;
}}

/* Tabs */
[data-baseweb="tab-list"] {{
    background-color: #E8DAC8 !important;
    border: 1.5px solid #7A4E2D !important;
    border-radius: 2px !important;
    padding: 4px !important;
    gap: 4px !important;
    margin-bottom: 16px !important;
}}
[data-baseweb="tab"] {{
    background-color: transparent !important;
    color: #4B2E1C !important;
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    font-size: 0.94rem !important;
    border-radius: 2px !important;
    padding: 8px 16px !important;
    border: 1px solid transparent !important;
}}
[data-baseweb="tab"]:hover {{
    background-color: #F6EFE6 !important;
    color: #2A1A10 !important;
}}
[data-baseweb="tab"][aria-selected="true"] {{
    background-color: #FFFFFF !important;
    color: #4B2E1C !important;
    border: 1px solid #4B2E1C !important;
}}
[data-baseweb="tab-highlight"] {{
    background-color: #4B2E1C !important;
    height: 3px !important;
}}
[data-baseweb="tab-border"] {{
    background-color: transparent !important;
}}

/* Form & Input */
[data-testid="stForm"] {{
    background-color: #FFFFFF !important;
    border: 1.5px solid #7A4E2D !important;
    border-radius: 2px !important;
    padding: 18px 20px !important;
    box-shadow: 3px 3px 0 #E8DAC8 !important;
}}

[data-testid="stTextInput"] label p {{
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    color: #4B2E1C !important;
}}

[data-testid="stTextInput"] input {{
    background-color: #FFFFFF !important;
    color: #2A1A10 !important;
    font-family: var(--font-mono) !important;
    font-size: 0.98rem !important;
    border: 1.5px solid #7A4E2D !important;
    border-radius: 2px !important;
    padding: 9px 12px !important;
    caret-color: #4B2E1C !important;
}}
[data-testid="stTextInput"] input:focus {{
    border-color: #4B2E1C !important;
    box-shadow: 0 0 0 2px #E8DAC8 !important;
    outline: none !important;
}}
[data-testid="stTextInput"] div[data-baseweb="input"],
[data-testid="stTextInput"] div[data-baseweb="base-input"] {{
    background-color: #FFFFFF !important;
    border: none !important;
    border-radius: 2px !important;
}}

/* Tombol utama & sekunder */
[data-testid="stFormSubmitButton"] button,
button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {{
    background-color: #4B2E1C !important;
    color: #FFFFFF !important;
    border: 1.5px solid #4B2E1C !important;
    border-radius: 2px !important;
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    padding: 8px 18px !important;
    box-shadow: 2px 2px 0 #B07A4F !important;
}}
[data-testid="stFormSubmitButton"] button *,
button[data-testid="stBaseButton-primary"] *,
button[data-testid="stBaseButton-primaryFormSubmit"] * {{
    color: #FFFFFF !important;
}}
[data-testid="stFormSubmitButton"] button:hover,
button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
    background-color: #7A4E2D !important;
    border-color: #4B2E1C !important;
}}

.stButton > button,
button[data-testid="stBaseButton-secondary"] {{
    background-color: #FFFFFF !important;
    color: #4B2E1C !important;
    border: 1.5px solid #7A4E2D !important;
    border-radius: 2px !important;
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 6px 12px !important;
}}
.stButton > button *,
button[data-testid="stBaseButton-secondary"] * {{
    color: #4B2E1C !important;
}}
.stButton > button:hover,
button[data-testid="stBaseButton-secondary"]:hover {{
    background-color: #E8DAC8 !important;
    border-color: #4B2E1C !important;
    color: #2A1A10 !important;
}}
.stButton > button:focus,
[data-testid="stFormSubmitButton"] button:focus {{
    outline: 2px solid #4B2E1C !important;
    outline-offset: 2px !important;
}}

/* Expander & Code */
[data-testid="stExpander"] {{
    background-color: #FFFFFF !important;
    border: 1.5px solid #7A4E2D !important;
    border-radius: 2px !important;
}}
[data-testid="stExpander"] summary {{
    background-color: #F6EFE6 !important;
    color: #4B2E1C !important;
    font-weight: 600 !important;
}}
[data-testid="stExpander"] summary:hover {{
    background-color: #E8DAC8 !important;
}}
[data-testid="stCode"], pre, code {{
    background-color: #F6EFE6 !important;
    color: #2A1A10 !important;
    font-family: var(--font-mono) !important;
    border: 1px solid #B07A4F !important;
    border-radius: 2px !important;
}}

/* Kartu, Pratinjau, Langkah, Hasil Akhir, Alert */
.section-label {{
    font-family: var(--font-serif);
    font-size: 1.15rem;
    font-weight: 700;
    color: #4B2E1C;
    border-bottom: 2px solid #4B2E1C;
    padding-bottom: 4px;
    margin: 22px 0 12px 0;
}}

.preview-box {{
    background-color: #FFFFFF;
    border: 1px solid #7A4E2D;
    border-left: 4px solid #B07A4F;
    border-radius: 2px;
    padding: 10px 14px;
    margin: 10px 0 14px 0;
}}
.preview-caption {{
    font-family: var(--font-mono);
    font-size: 0.78rem;
    font-weight: 600;
    color: #7A4E2D;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 4px;
}}

.rule-pill {{
    display: inline-block;
    background-color: #4B2E1C;
    color: #FFFFFF !important;
    font-family: var(--font-mono);
    font-size: 0.82rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 2px;
    margin-bottom: 8px;
}}

.status-badge-filled {{
    display: inline-block;
    background-color: #4B2E1C;
    color: #FFFFFF !important;
    border: 2px solid #4B2E1C;
    font-weight: 700;
    font-size: 0.88rem;
    padding: 4px 12px;
    border-radius: 2px;
}}
.status-badge-outline {{
    display: inline-block;
    background-color: #FFFFFF;
    color: #4B2E1C !important;
    border: 2px solid #4B2E1C;
    font-weight: 700;
    font-size: 0.88rem;
    padding: 4px 12px;
    border-radius: 2px;
}}

.step-card {{
    background-color: #FFFFFF;
    border: 1px solid #E8DAC8;
    border-left: 4px solid #4B2E1C;
    border-radius: 2px;
    padding: 12px 16px;
    margin-bottom: 10px;
}}
.step-header {{
    font-size: 0.92rem;
    font-weight: 700;
    color: #4B2E1C;
    margin-bottom: 4px;
}}
.step-num {{
    display: inline-block;
    background-color: #E8DAC8;
    color: #4B2E1C;
    font-family: var(--font-mono);
    font-size: 0.78rem;
    font-weight: 700;
    padding: 1px 7px;
    border: 1px solid #B07A4F;
    border-radius: 2px;
    margin-right: 8px;
}}

.final-box {{
    background-color: #FFFFFF;
    border: 2px solid #4B2E1C;
    border-radius: 2px;
    padding: 16px 20px;
    margin: 16px 0;
    box-shadow: 4px 4px 0 #4B2E1C;
}}
.final-box-title {{
    font-family: var(--font-serif);
    font-size: 1.02rem;
    font-weight: 700;
    color: #4B2E1C;
    border-bottom: 1px solid #E8DAC8;
    padding-bottom: 6px;
    margin-bottom: 10px;
}}

.alert-box {{
    background-color: #FFFFFF;
    border: 2px solid #4B2E1C;
    border-left: 6px solid #4B2E1C;
    border-radius: 2px;
    padding: 12px 16px;
    margin: 12px 0;
    box-shadow: 3px 3px 0 #E8DAC8;
}}
.alert-box-soft {{
    background-color: #F6EFE6;
    border: 1.5px solid #7A4E2D;
    border-left: 5px solid #7A4E2D;
    border-radius: 2px;
    padding: 11px 15px;
    margin: 10px 0;
}}
.alert-title {{
    font-weight: 700;
    color: #4B2E1C;
    margin-bottom: 4px;
    font-size: 0.95rem;
}}

.empty-state {{
    background-color: #FFFFFF;
    border: 1.5px dashed #7A4E2D;
    border-radius: 2px;
    padding: 20px;
    text-align: left;
    margin-top: 12px;
}}

.metric-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
    gap: 10px;
    margin: 12px 0;
}}
.metric-cell {{
    background-color: #FFFFFF;
    border: 1.5px solid #7A4E2D;
    border-radius: 2px;
    padding: 10px 12px;
}}
.metric-cell-label {{
    font-size: 0.78rem;
    font-weight: 600;
    color: #7A4E2D;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin-bottom: 4px;
}}
.metric-cell-val {{
    font-family: var(--font-mono);
    font-size: 1.08rem;
    font-weight: 700;
    color: #2A1A10;
}}

/* Tabel responsif */
.table-scroll {{
    width: 100%;
    overflow-x: auto;
    border: 1.5px solid #7A4E2D;
    border-radius: 2px;
    background-color: #FFFFFF;
    margin: 8px 0 14px 0;
}}
.paper-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
    background-color: #FFFFFF;
}}
.paper-table th {{
    background-color: #E8DAC8;
    color: #4B2E1C;
    font-weight: 700;
    text-align: left;
    padding: 8px 12px;
    border-bottom: 1.5px solid #7A4E2D;
    white-space: nowrap;
}}
.paper-table td {{
    padding: 7px 12px;
    border-bottom: 1px solid #E8DAC8;
    color: #2A1A10;
    font-family: var(--font-mono);
    white-space: nowrap;
}}
.paper-table tr:last-child td {{
    border-bottom: none;
}}

/* Rumus LaTeX tidak meluber */
.katex-display {{
    overflow-x: auto !important;
    overflow-y: hidden !important;
    max-width: 100% !important;
    padding: 6px 2px !important;
    margin: 6px 0 !important;
}}
.katex {{
    color: #2A1A10 !important;
}}

/* Responsif ponsel 390px */
@media (max-width: 640px) {{
    [data-testid="stMainBlockContainer"] {{
        padding: 14px 12px 36px 12px !important;
    }}
    .paper-header {{
        padding: 14px 14px;
    }}
    .paper-header h1 {{
        font-size: 1.38rem !important;
    }}
    [data-baseweb="tab"] {{
        padding: 7px 10px !important;
        font-size: 0.85rem !important;
    }}
    [data-testid="stForm"] {{
        padding: 14px 12px !important;
    }}
    .final-box {{
        padding: 12px 14px;
    }}
}}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)
