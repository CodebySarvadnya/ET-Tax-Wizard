import re
import io
import datetime

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from fpdf import FPDF

from engine.compare import compare_tax_regimes
from llm_ollama.pdf_parser import parse_form_16
from llm_ollama.explain2 import generate_explanation


# ══════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="ET Tax Wizard — AI Money Mentor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ══════════════════════════════════════════════════════════════════
#  MASTER CSS
# ══════════════════════════════════════════════════════════════════

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;600;700&family=Outfit:wght@300;400;500;600&display=swap');

:root {
  --et-red:      #c0392b;
  --et-red-dark: #922b21;
  --et-red-pale: #fdf3f2;
  --et-gold:     #b7860b;
  --et-gold-pale:#fdf8ee;
  --green:       #1a7a4a;
  --green-pale:  #edf7f2;
  --blue:        #1a5fa8;
  --blue-pale:   #edf4fc;
  --ink:         #1c1c1e;
  --ink-2:       #3d3d3f;
  --ink-3:       #6b6b6e;
  --ink-4:       #aeaeb2;
  --line:        #e8e6e1;
  --bg:          #f7f5f0;
  --surface:     #ffffff;
  --radius:      14px;
  --radius-sm:   8px;
}

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Outfit', sans-serif !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: #1c1c1e !important;
  border-right: none !important;
  min-width: 230px !important;
  max-width: 230px !important;
}
[data-testid="stSidebar"] > div:first-child {
  padding: 0 !important;
  display: flex;
  flex-direction: column;
  height: 100vh;
}
.nav-brand {
  padding: 28px 22px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.07);
}
.nav-brand-name {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 1.28rem; font-weight: 700; color: #c0392b;
  line-height: 1.1; letter-spacing: -0.2px;
}
.nav-brand-sub {
  font-size: 0.6rem; color: rgba(255,255,255,0.3);
  text-transform: uppercase; letter-spacing: 1.8px; margin-top: 5px;
}
.nav-section-label {
  font-size: 0.58rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 2px; color: rgba(255,255,255,0.25);
  padding: 18px 22px 6px;
}
.nav-status {
  margin: 10px 14px; padding: 13px 15px;
  background: rgba(26,122,74,0.1); border: 1px solid rgba(26,122,74,0.2);
  border-radius: 9px; font-size: 0.74rem; color: rgba(255,255,255,0.6); line-height: 1.7;
}
.nav-status-empty {
  margin: 10px 14px; padding: 13px 15px;
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
  border-radius: 9px; font-size: 0.72rem; color: rgba(255,255,255,0.25); line-height: 1.6;
}
.nav-footer {
  padding: 16px 22px; border-top: 1px solid rgba(255,255,255,0.07);
  font-size: 0.65rem; color: rgba(255,255,255,0.2); line-height: 1.8; margin-top: auto;
}
[data-testid="stSidebar"] .stButton { margin-bottom: 1px !important; }
[data-testid="stSidebar"] .stButton > button {
  background: transparent !important; border: none !important;
  border-left: 3px solid transparent !important; border-radius: 0 !important;
  color: rgba(255,255,255,0.45) !important; font-size: 0.82rem !important;
  font-weight: 400 !important; text-align: left !important;
  padding: 10px 20px 10px 19px !important; width: 100% !important;
  transition: all 0.15s ease !important; box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background: rgba(255,255,255,0.05) !important;
  color: rgba(255,255,255,0.82) !important;
  border-left-color: rgba(255,255,255,0.18) !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background: rgba(192,57,43,0.15) !important;
  border-left-color: #c0392b !important;
  color: #ffffff !important; font-weight: 600 !important;
}

/* ── Top bar ── */
.topbar {
  background: var(--surface); border-bottom: 1px solid var(--line);
  padding: 0 40px; height: 58px;
  display: flex; align-items: center; justify-content: space-between;
  position: sticky; top: 0; z-index: 100;
}
.topbar-left  { display: flex; align-items: center; gap: 14px; }
.topbar-title { font-family: 'Cormorant Garamond', serif; font-size: 1.08rem; font-weight: 700; color: var(--ink); letter-spacing: -0.1px; }
.topbar-divider { width: 1px; height: 18px; background: var(--line); }
.topbar-breadcrumb { font-size: 0.72rem; color: var(--ink-4); }
.topbar-chips { display: flex; gap: 7px; align-items: center; }
.chip { font-size: 0.6rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.9px; padding: 4px 10px; border-radius: 20px; }
.chip-red   { color: var(--et-red); background: var(--et-red-pale); border: 1px solid rgba(192,57,43,0.18); }
.chip-gray  { color: var(--ink-3);  background: var(--bg);          border: 1px solid var(--line); }
.chip-green { color: var(--green);  background: var(--green-pale);  border: 1px solid rgba(26,122,74,0.18); }

/* ── Page layout ── */
.page-content { padding: 36px 44px 72px; max-width: 1400px; margin: 0 auto; }
.page-hero { margin-bottom: 32px; padding-bottom: 26px; border-bottom: 1px solid var(--line); }
.page-hero-eyebrow {
  font-size: 0.6rem; font-weight: 700; letter-spacing: 2.2px;
  text-transform: uppercase; color: var(--et-red); margin-bottom: 8px;
}
.page-hero-title {
  font-family: 'Cormorant Garamond', serif; font-size: 2.4rem; font-weight: 700;
  color: var(--ink); line-height: 1.08; margin-bottom: 10px; letter-spacing: -0.5px;
}
.page-hero-sub { font-size: 0.87rem; color: var(--ink-3); line-height: 1.7; max-width: 620px; }

/* ── Input cards ── */
.input-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 0 0 4px;
  margin-bottom: 20px; position: relative; overflow: hidden;
}
.input-card::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0;
  height: 3px; background: var(--et-red);
  border-radius: var(--radius) var(--radius) 0 0;
}
.input-card.gold::before  { background: var(--et-gold); }
.input-card.green::before { background: var(--green); }
.input-card.blue::before  { background: var(--blue); }
.card-header { padding: 18px 22px 14px; border-bottom: 1px solid var(--line); margin-bottom: 2px; }
.card-label {
  font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 1.9px; color: var(--ink-4);
  display: flex; align-items: center; gap: 7px;
}
.card-body { padding: 16px 22px 18px; }

.flat-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 20px 24px; margin-bottom: 16px;
}

/* ── Result hero ── */
.result-hero {
  background: var(--ink); border-radius: var(--radius);
  padding: 30px 36px; margin-bottom: 24px; position: relative; overflow: hidden;
}
.result-hero::before {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(135deg, rgba(192,57,43,0.12) 0%, transparent 60%);
  pointer-events: none;
}
.result-hero::after {
  content: 'Rs'; position: absolute; right: 30px; top: 50%;
  transform: translateY(-50%);
  font-family: 'Cormorant Garamond', serif; font-size: 9rem; font-weight: 700;
  color: rgba(255,255,255,0.035); line-height: 1; pointer-events: none;
}
.result-hero-eyebrow {
  font-size: 0.6rem; font-weight: 700; letter-spacing: 2.2px;
  text-transform: uppercase; color: rgba(255,255,255,0.35); margin-bottom: 10px;
}
.result-hero-winner {
  font-family: 'Cormorant Garamond', serif; font-size: 2rem; font-weight: 700;
  color: #fff; margin-bottom: 8px; letter-spacing: -0.3px;
}
.result-hero-saving { font-size: 0.88rem; color: rgba(255,255,255,0.55); line-height: 1.65; }
.result-hero-saving strong { color: #6ee79f; }

/* ── Metric strip ── */
.metric-strip { display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; margin-bottom: 28px; }
.mcard {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius-sm); padding: 18px 20px 16px;
  transition: box-shadow 0.15s ease;
}
.mcard:hover { box-shadow: 0 3px 12px rgba(0,0,0,0.06); }
.mcard-label { font-size: 0.6rem; font-weight: 700; text-transform: uppercase; letter-spacing: 1.2px; color: var(--ink-4); margin-bottom: 8px; }
.mcard-value { font-family: 'Cormorant Garamond', serif; font-size: 1.65rem; font-weight: 700; color: var(--ink); line-height: 1; margin-bottom: 8px; }
.mcard-value.green { color: var(--green); }
.mcard-value.red   { color: var(--et-red); }
.mcard-value.gold  { color: var(--et-gold); }
.mcard-badge { display: inline-block; font-size: 0.62rem; font-weight: 700; padding: 3px 9px; border-radius: 20px; }
.mcard-badge.green { background: var(--green-pale); color: var(--green); }
.mcard-badge.red   { background: var(--et-red-pale); color: var(--et-red); }
.mcard-badge.gold  { background: var(--et-gold-pale); color: var(--et-gold); }

/* ── Section titles ── */
.sec-title { font-family: 'Cormorant Garamond', serif; font-size: 1.3rem; font-weight: 700; color: var(--ink); margin-bottom: 2px; letter-spacing: -0.2px; }
.sec-sub   { font-size: 0.76rem; color: var(--ink-3); margin-bottom: 18px; line-height: 1.55; }

/* ── Alert boxes ── */
.alert { border-radius: var(--radius-sm); padding: 14px 18px; margin-bottom: 12px; display: flex; gap: 12px; align-items: flex-start; }
.alert-green { background: var(--green-pale); border-left: 4px solid var(--green); }
.alert-red   { background: var(--et-red-pale); border-left: 4px solid var(--et-red); }
.alert-gold  { background: var(--et-gold-pale); border-left: 4px solid var(--et-gold); }
.alert-blue  { background: var(--blue-pale);    border-left: 4px solid var(--blue); }
.alert-icon  { font-size: 1rem; margin-top: 1px; flex-shrink: 0; }
.alert-body  { font-size: 0.8rem; line-height: 1.65; color: var(--ink-2); }
.alert-body strong { font-weight: 600; }

/* ── Missed deductions ── */
.missed-list { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); overflow: hidden; }
.missed-row { display: flex; align-items: flex-start; gap: 14px; padding: 15px 20px; border-bottom: 1px solid var(--line); transition: background 0.12s ease; }
.missed-row:last-child { border-bottom: none; }
.missed-row:hover { background: var(--bg); }
.missed-tag { font-size: 0.6rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; background: var(--et-gold-pale); color: var(--et-gold); padding: 4px 8px; border-radius: 5px; white-space: nowrap; flex-shrink: 0; margin-top: 1px; }
.missed-hint { font-size: 0.8rem; color: var(--ink-2); line-height: 1.55; flex: 1; }
.missed-saving { font-size: 0.76rem; font-weight: 700; color: var(--green); white-space: nowrap; flex-shrink: 0; }

/* ── Deduction bars ── */
.ded-bar-wrap { margin-bottom: 14px; }
.ded-bar-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.ded-bar-label { font-size: 0.78rem; color: var(--ink-2); font-weight: 500; }
.ded-bar-vals  { font-size: 0.73rem; color: var(--ink-3); }
.ded-bar-track { height: 6px; background: var(--bg); border-radius: 3px; overflow: hidden; border: 1px solid var(--line); }
.ded-bar-fill  { height: 100%; border-radius: 3px; background: var(--green); transition: width 0.6s ease; }
.ded-bar-fill.warn { background: var(--et-gold); }
.ded-bar-fill.zero { background: var(--line); }

/* ── AI card ── */
.ai-card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); overflow: hidden; box-shadow: 0 2px 16px rgba(0,0,0,0.05); }
.ai-card-header { background: var(--ink); padding: 18px 24px; display: flex; align-items: center; gap: 14px; }
.ai-avatar { width: 38px; height: 38px; border-radius: 50%; background: var(--et-red); display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700; color: #fff; flex-shrink: 0; }
.ai-header-name { font-size: 0.9rem; font-weight: 600; color: #fff; }
.ai-header-sub  { font-size: 0.67rem; color: rgba(255,255,255,0.35); margin-top: 3px; }
.ai-card-body   { padding: 26px 28px; font-size: 0.84rem; line-height: 1.85; color: var(--ink-2); }

/* ── Threshold stat cards ── */
.thresh-stat { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-sm); padding: 20px 22px; text-align: center; }
.thresh-stat-val { font-family: 'Cormorant Garamond', serif; font-size: 1.85rem; font-weight: 700; color: var(--ink); line-height: 1; }
.thresh-stat-lbl { font-size: 0.65rem; color: var(--ink-4); margin-top: 6px; text-transform: uppercase; letter-spacing: 1.1px; font-weight: 600; }

/* ── Summary grid (PDF preview) ── */
.summary-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; margin-bottom: 20px; }
.summary-cell-label { font-size: 0.6rem; color: var(--ink-4); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px; font-weight: 600; }
.summary-cell-val { font-size: 1.08rem; font-weight: 700; color: var(--ink); }
.summary-cell-val.green { color: var(--green); }

/* ── Form widget overrides ── */
.stNumberInput > label, .stSelectbox > label, .stCheckbox > label, .stSlider > label {
  font-size: 0.76rem !important; font-weight: 500 !important; color: var(--ink-2) !important; margin-bottom: 3px !important;
}
.stNumberInput input {
  border-radius: var(--radius-sm) !important; border: 1px solid var(--line) !important;
  background: var(--bg) !important; font-size: 0.86rem !important;
  font-family: 'Outfit', sans-serif !important; padding: 8px 12px !important; color: var(--ink) !important;
}
.stNumberInput input:focus {
  border-color: var(--et-red) !important; box-shadow: 0 0 0 3px rgba(192,57,43,0.08) !important; background: white !important;
}
.stSelectbox > div > div {
  border-radius: var(--radius-sm) !important; border: 1px solid var(--line) !important;
  background: var(--bg) !important; font-size: 0.85rem !important;
}
.stButton > button {
  font-family: 'Outfit', sans-serif !important; font-weight: 600 !important;
  border-radius: var(--radius-sm) !important; font-size: 0.84rem !important; transition: all 0.15s ease !important;
}
.stButton > button[kind="primary"] {
  background: var(--et-red) !important; border-color: var(--et-red) !important;
  color: white !important; box-shadow: 0 2px 8px rgba(192,57,43,0.25) !important;
}
.stButton > button[kind="primary"]:hover {
  background: var(--et-red-dark) !important; box-shadow: 0 4px 14px rgba(192,57,43,0.32) !important;
  transform: translateY(-1px) !important;
}
.stTabs [data-baseweb="tab-list"] { background: transparent !important; border-bottom: 2px solid var(--line) !important; gap: 0 !important; padding: 0 !important; }
.stTabs [data-baseweb="tab"] { font-family: 'Outfit', sans-serif !important; font-size: 0.8rem !important; font-weight: 500 !important; color: var(--ink-3) !important; padding: 10px 18px !important; border-radius: 6px 6px 0 0 !important; border-bottom: 2px solid transparent !important; margin-bottom: -2px !important; }
.stTabs [aria-selected="true"] { color: var(--et-red) !important; border-bottom-color: var(--et-red) !important; font-weight: 600 !important; }
[data-testid="stExpander"] { border: 1px solid var(--line) !important; border-radius: var(--radius-sm) !important; background: var(--surface) !important; }
[data-testid="stExpander"] summary { font-size: 0.82rem !important; font-weight: 500 !important; color: var(--ink-2) !important; padding: 12px 16px !important; }
div[data-testid="metric-container"] { background: var(--surface) !important; border: 1px solid var(--line) !important; border-radius: var(--radius-sm) !important; padding: 16px 18px !important; }
div[data-testid="metric-container"] label { font-size: 0.72rem !important; color: var(--ink-4) !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.8px !important; }
div[data-testid="metric-container"] [data-testid="stMetricValue"] { font-family: 'Cormorant Garamond', serif !important; font-size: 1.55rem !important; font-weight: 700 !important; color: var(--ink) !important; }
[data-testid="stFileUploader"] { border: 1.5px dashed var(--line) !important; border-radius: var(--radius-sm) !important; background: var(--bg) !important; padding: 8px !important; }
hr { border: none; border-top: 1px solid var(--line); margin: 24px 0; }
[data-testid="stPlotlyChart"] { border: 1px solid var(--line) !important; border-radius: var(--radius-sm) !important; overflow: hidden !important; background: white !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════════════════

DEFAULTS = {
    "basic_salary": 800_000,  "hra_received": 200_000,   "special_allowance": 100_000,
    "other_allowances": 50_000, "lta": 30_000,           "monthly_rent": 20_000,
    "is_metro": True,          "professional_tax": 2_400, "epf_employee": 72_000,
    "declared_80c": 0,         "extra_80c": 78_000,       "self_80d": 0,
    "parents_80d": 0,          "age": 30,                 "parents_senior": False,
    "employee_nps": 0,         "employer_nps": 0,         "home_loan_interest": 0,
    "savings_interest": 0,     "is_rented": True,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Clamp values that have hard limits so PDF-extracted or stale data never crashes widgets.
st.session_state.professional_tax = max(0, min(int(st.session_state.professional_tax), 2_500))
st.session_state.age              = max(18, min(int(st.session_state.age), 80))

for key, default in [
    ("tax_result",   None),
    ("ai_report",    None),
    ("risk_profile", "Medium"),
    ("surplus",      15_000),
    ("active_page",  "input"),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ══════════════════════════════════════════════════════════════════
#  SIDEBAR — NAVIGATION
# ══════════════════════════════════════════════════════════════════

PAGES = [
    ("input",     "📋", "Enter Tax Details"),
    ("analysis",  "📊", "Tax Analysis"),
    ("whatif",    "🔬", "What-If Simulator"),
    ("threshold", "📐", "Regime Threshold"),
    ("ai",        "🤖", "AI CA Mentor"),
    ("report",    "📄", "Download PDF"),
]

with st.sidebar:
    st.markdown("""
    <div class="nav-brand">
      <div class="nav-brand-name">The Economic Times</div>
      <div class="nav-brand-sub">Tax Wizard · AI Money Mentor</div>
    </div>
    <div class="nav-section-label">Navigation</div>
    """, unsafe_allow_html=True)

    for page_id, icon, label in PAGES:
        is_active = st.session_state.active_page == page_id
        if st.button(f"{icon}  {label}", key=f"nav_{page_id}",
                     use_container_width=True,
                     type="primary" if is_active else "secondary"):
            st.session_state.active_page = page_id
            st.rerun()

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    if st.session_state.tax_result is not None:
        res = st.session_state.tax_result
        st.markdown(f"""
        <div class="nav-status">
          <span style="font-size:0.58rem;text-transform:uppercase;letter-spacing:1.2px;
                       color:rgba(255,255,255,0.28);font-weight:600">Last Result</span><br>
          &#10003; <strong style="color:rgba(255,255,255,0.75)">{res['better_regime']}</strong> wins<br>
          Saves <strong style="color:#6ee79f">Rs. {res['tax_saving_by_choosing_better']:,.0f}</strong>/yr
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="nav-status-empty">
          No calculation yet.<br>
          Start with <em>Enter Tax Details</em>.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="nav-footer">
      &#128274; Fully local &middot; Zero data transmitted<br>
      FY 2024-25 &middot; 87A Rebate included<br>
      Powered by Ollama (on-device AI)<br>
      ~ SSS 
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════

def rupee(n: float) -> str:
    return f"Rs. {int(n):,}"

def rupee_sym(n: float) -> str:
    """For on-screen HTML only — uses the rupee symbol."""
    return f"&#8377;{int(n):,}"

def ded_bar(label: str, used: float, limit: float) -> None:
    pct = min(int(used / limit * 100), 100) if limit > 0 else 0
    fill_cls = "zero" if pct == 0 else ("warn" if pct < 50 else "")
    clr = "var(--green)" if pct >= 100 else ("var(--et-gold)" if pct > 0 else "var(--et-red)")
    st.markdown(f"""
    <div class="ded-bar-wrap">
      <div class="ded-bar-top">
        <span class="ded-bar-label">{label}</span>
        <span class="ded-bar-vals">{rupee_sym(used)} / {rupee_sym(limit)}
          &nbsp;<strong style="color:{clr}">{pct}%</strong></span>
      </div>
      <div class="ded-bar-track">
        <div class="ded-bar-fill {fill_cls}" style="width:{pct}%"></div>
      </div>
    </div>""", unsafe_allow_html=True)

def build_user_data() -> dict:
    d = {k: st.session_state[k] for k in DEFAULTS}
    d["is_rented"] = st.session_state.monthly_rent > 0
    return d

def alert(kind: str, icon: str, body: str) -> None:
    st.markdown(f"""<div class="alert alert-{kind}">
      <div class="alert-icon">{icon}</div>
      <div class="alert-body">{body}</div>
    </div>""", unsafe_allow_html=True)

def section_divider() -> None:
    st.markdown("<hr>", unsafe_allow_html=True)


# ── PDF helper ─────────────────────────────────────────────────────
# Maps every character that can't be encoded in latin-1 to a safe ASCII
# equivalent. This covers the full range of characters that Ollama LLMs
# and the deductions engine commonly produce (rupee sign, em/en dashes,
# curly quotes, bullet points, etc.).

_UNICODE_MAP = str.maketrans({
    "\u20b9": "Rs.",  # ₹  rupee sign
    "\u2014": "--",   # —  em dash
    "\u2013": "-",    # –  en dash
    "\u2018": "'",    # '  left single quote
    "\u2019": "'",    # '  right single quote
    "\u201c": '"',    # "  left double quote
    "\u201d": '"',    # "  right double quote
    "\u2022": "*",    # •  bullet
    "\u2026": "...",  # …  ellipsis
    "\u00a0": " ",    # non-breaking space
    "\u2212": "-",    # −  minus sign
    "\u00d7": "x",    # ×  multiplication
    "\u00e9": "e",    # é
    "\u00e8": "e",    # è
    "\u00e0": "a",    # à
    "\u00fc": "u",    # ü
    "\u00f6": "o",    # ö
    "\u00e4": "a",    # ä
})

def _safe(text: str) -> str:
    """Transliterate unicode to latin-1-safe ASCII for fpdf."""
    text = text.translate(_UNICODE_MAP)
    # Replace any remaining non-latin-1 characters with '?'
    return text.encode("latin-1", errors="replace").decode("latin-1")

def _clean_ai(text: str) -> str:
    """Strip markdown formatting and make safe for PDF."""
    text = re.sub(r"#{1,6}\s*", "", text)   # headings
    text = re.sub(r"\*{1,2}(.*?)\*{1,2}", r"\1", text)  # bold/italic
    text = re.sub(r"`{1,3}(.*?)`{1,3}", r"\1", text)    # code
    return _safe(text)


# ══════════════════════════════════════════════════════════════════
#  TOP BAR
# ══════════════════════════════════════════════════════════════════

active     = st.session_state.active_page
page_title = next(p[2] for p in PAGES if p[0] == active)
page_icon  = next(p[1] for p in PAGES if p[0] == active)

st.markdown(f"""
<div class="topbar">
  <div class="topbar-left">
    <div class="topbar-title">ET Tax Wizard</div>
    <div class="topbar-divider"></div>
    <div class="topbar-breadcrumb">{page_icon} {page_title}</div>
  </div>
  <div class="topbar-chips">
    <div class="chip chip-gray">FY 2024-25</div>
    <div class="chip chip-red">AI-Powered</div>
    <div class="chip chip-green">Local &amp; Private</div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="page-content">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
#  PAGE: ENTER TAX DETAILS
# ══════════════════════════════════════════════════════════════════

if active == "input":

    st.markdown("""
    <div class="page-hero">
      <div class="page-hero-eyebrow">Step 1 of 2 &middot; Getting Started</div>
      <div class="page-hero-title">Enter Your Salary Details</div>
      <div class="page-hero-sub">Fill in your annual income and investment figures below, or upload your Form 16 to auto-fill everything instantly using on-device AI.</div>
    </div>""", unsafe_allow_html=True)

    # Form 16 upload
    st.markdown("""
    <div class="input-card gold">
      <div class="card-header">
        <div class="card-label">&#128196;&nbsp; Auto-Fill from Form 16 &nbsp;
          <span style="font-size:0.58rem;background:var(--et-gold-pale);color:var(--et-gold);
                       padding:2px 7px;border-radius:10px;letter-spacing:0.5px">OPTIONAL</span>
        </div>
      </div>
      <div class="card-body" style="padding-bottom:10px">
    """, unsafe_allow_html=True)

    u1, u2 = st.columns([3, 1], gap="medium")
    with u1:
        uploaded_file = st.file_uploader(
            "Upload Form 16 PDF", type=["pdf"], label_visibility="collapsed",
            help="Your Form 16 Part B contains salary breakdown and deductions",
        )
    with u2:
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        if uploaded_file and st.button("✨ Extract with AI", type="primary", use_container_width=True):
            with st.spinner("Reading via Ollama…"):
                extracted = parse_form_16(uploaded_file)
            if extracted:
                for k, v in extracted.items():
                    if k in st.session_state:
                        st.session_state[k] = v
                # Re-clamp after extraction
                st.session_state.professional_tax = max(0, min(int(st.session_state.professional_tax), 2_500))
                st.session_state.age              = max(18, min(int(st.session_state.age), 80))
                st.session_state.tax_result = None
                st.session_state.ai_report  = None
                st.success("✅ Data extracted! Review the fields below before calculating.")
            else:
                st.error("Could not parse PDF — please fill in the fields manually.")

    st.markdown("</div></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        # Income
        st.markdown("""
        <div class="input-card">
          <div class="card-header"><div class="card-label">&#128188;&nbsp; Income Breakdown</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        st.number_input("Basic Salary (Annual Rs.)",      step=10_000, key="basic_salary",      min_value=0)
        st.number_input("HRA Received (Annual Rs.)",      step=5_000,  key="hra_received",       min_value=0)
        st.number_input("Special Allowance (Annual Rs.)", step=5_000,  key="special_allowance",  min_value=0)
        st.number_input("Other Allowances (Annual Rs.)",  step=5_000,  key="other_allowances",   min_value=0)
        st.number_input("LTA (Annual Rs.)",               step=5_000,  key="lta",                min_value=0)
        st.markdown("</div></div>", unsafe_allow_html=True)

        # HRA & Rent
        st.markdown("""
        <div class="input-card blue">
          <div class="card-header"><div class="card-label">&#127968;&nbsp; HRA &amp; Rent Details</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        st.number_input("Monthly Rent Paid (Rs.)", step=1_000, key="monthly_rent", min_value=0,
                        help="Enter 0 if you live in own house or employer-provided accommodation")
        city_sel = st.selectbox("City Type", ["Metro", "Non-Metro"],
                                index=0 if st.session_state.is_metro else 1, key="_city",
                                help="Metro cities: Mumbai, Delhi, Kolkata, Chennai")
        st.session_state.is_metro = (city_sel == "Metro")
        st.number_input("Professional Tax (Annual Rs.)", step=100, key="professional_tax", min_value=0,
                        help="Capped at Rs. 2,500/year by law — engine enforces this automatically")
        st.markdown("</div></div>", unsafe_allow_html=True)

    with col_r:
        # Deductions
        st.markdown("""
        <div class="input-card green">
          <div class="card-header"><div class="card-label">&#128200;&nbsp; Deductions &mdash; Chapter VI-A</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        st.number_input("EPF Employee Contribution (Rs.)",     step=1_000, key="epf_employee",       min_value=0)
        st.number_input("Other 80C - Employer-Declared (Rs.)", step=1_000, key="declared_80c",        min_value=0)
        st.number_input("Extra 80C - PPF / ELSS / LIC (Rs.)", step=1_000, key="extra_80c",           min_value=0,
                        help="Investments you made over and above EPF")
        st.number_input("80D Self + Family (Rs.)",             step=1_000, key="self_80d",            min_value=0,
                        help="Health insurance premium for yourself and family")
        st.number_input("80D Parents (Rs.)",                   step=1_000, key="parents_80d",         min_value=0)
        st.number_input("NPS Employee 80CCD(1B) (Rs.)",        step=1_000, key="employee_nps",        min_value=0,
                        help="Voluntary NPS contribution — extra Rs. 50,000 over 80C")
        st.number_input("NPS Employer 80CCD(2) (Rs.)",         step=1_000, key="employer_nps",        min_value=0)
        st.number_input("Home Loan Interest Sec 24(b) (Rs.)",  step=5_000, key="home_loan_interest",  min_value=0,
                        help="Annual interest paid on home loan for self-occupied property")
        st.number_input("Savings Interest 80TTA (Rs.)",        step=1_000, key="savings_interest",    min_value=0)
        st.markdown("</div></div>", unsafe_allow_html=True)

        # Profile
        st.markdown("""
        <div class="input-card">
          <div class="card-header"><div class="card-label">&#128100;&nbsp; Your Profile</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        st.number_input("Your Age", min_value=18, max_value=80, key="age",
                        help="Age affects 80D and 80TTB limits")
        st.checkbox("Parents are Senior Citizens (60+)", key="parents_senior")
        risk_sel = st.selectbox("Risk Profile for Investment Plan", ["Low", "Medium", "High"],
                                index=["Low", "Medium", "High"].index(st.session_state.risk_profile),
                                key="_risk",
                                help="Used by AI CA to recommend suitable investments")
        st.session_state.risk_profile = risk_sel
        st.number_input("Monthly Surplus for Investments (Rs.)", step=1_000, key="surplus", min_value=0,
                        help="How much you can invest per month after expenses")
        st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.2, 2, 1.2])
    with c2:
        if st.button("🚀  Calculate My Tax & Analyse", type="primary", use_container_width=True):
            with st.spinner("Running tax engine…"):
                st.session_state.tax_result = compare_tax_regimes(build_user_data())
            st.session_state.ai_report = None
            st.session_state.active_page = "analysis"
            st.rerun()
        st.markdown("""
        <div style="text-align:center;margin-top:10px;font-size:0.68rem;color:var(--ink-4)">
          &#128274; All calculations run locally &middot; Nothing is stored or transmitted
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
#  PAGE: TAX ANALYSIS
# ══════════════════════════════════════════════════════════════════

elif active == "analysis":

    if st.session_state.tax_result is None:
        alert("blue", "ℹ️", "No data yet. Go to <strong>Enter Tax Details</strong> first.")
        st.stop()

    res    = st.session_state.tax_result
    old    = res["old_regime"]
    new    = res["new_regime"]
    better = res["better_regime"]
    saving = res["tax_saving_by_choosing_better"]

    st.markdown(f"""
    <div class="result-hero">
      <div class="result-hero-eyebrow">Regime Recommendation &middot; FY 2024-25</div>
      <div class="result-hero-winner">&#10022; {better} Wins For You</div>
      <div class="result-hero-saving">
        You save <strong>Rs. {saving:,.0f}</strong> per year &mdash; that is
        <strong>Rs. {int(saving/12):,}</strong> back in your pocket every month.
        {f'<br>Plus another <strong>Rs. {int(res["total_potential_saving"]):,}</strong> available through unclaimed deductions.' if res["total_potential_saving"] > 0 else ''}
      </div>
    </div>""", unsafe_allow_html=True)

    old_badge = "green" if better == "Old Regime" else "red"
    new_badge = "green" if better == "New Regime" else "red"
    old_label = "Winner" if better == "Old Regime" else "Higher tax"
    new_label = "Winner" if better == "New Regime" else "Higher tax"

    st.markdown(f"""
    <div class="metric-strip">
      <div class="mcard">
        <div class="mcard-label">Old Regime Tax</div>
        <div class="mcard-value {old_badge}">{rupee_sym(old['final_tax'])}</div>
        <div class="mcard-badge {old_badge}">{old_label}</div>
      </div>
      <div class="mcard">
        <div class="mcard-label">New Regime Tax</div>
        <div class="mcard-value {new_badge}">{rupee_sym(new['final_tax'])}</div>
        <div class="mcard-badge {new_badge}">{new_label}</div>
      </div>
      <div class="mcard">
        <div class="mcard-label">Annual Saving</div>
        <div class="mcard-value green">{rupee_sym(saving)}</div>
        <div class="mcard-badge green">Choosing {better}</div>
      </div>
      <div class="mcard">
        <div class="mcard-label">Extra Claimable</div>
        <div class="mcard-value gold">{rupee_sym(res['total_potential_saving'])}</div>
        <div class="mcard-badge gold">Missed deductions</div>
      </div>
    </div>""", unsafe_allow_html=True)

    ch1, ch2 = st.columns(2, gap="large")

    with ch1:
        st.markdown('<div class="sec-title">Tax Comparison</div>'
                    '<div class="sec-sub">Side-by-side liability under both regimes</div>',
                    unsafe_allow_html=True)
        bar_df = pd.DataFrame({
            "Regime": ["Old Regime", "New Regime"],
            "Tax (Rs.)": [old["final_tax"], new["final_tax"]],
        })
        fig_bar = px.bar(bar_df, x="Regime", y="Tax (Rs.)", color="Regime",
                         color_discrete_map={"Old Regime": "#e57373", "New Regime": "#66bb6a"},
                         text_auto=",.0f")
        fig_bar.update_traces(textposition="outside", marker_line_width=0, width=0.45)
        fig_bar.update_layout(showlegend=False, height=300,
                              margin=dict(t=30, b=10, l=0, r=0),
                              plot_bgcolor="white", paper_bgcolor="white",
                              font=dict(family="Outfit", size=12),
                              yaxis=dict(showgrid=True, gridcolor="#f0ede6", title="", tickformat=","),
                              xaxis=dict(title=""))
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

    with ch2:
        st.markdown('<div class="sec-title">Income Waterfall</div>'
                    '<div class="sec-sub">How gross salary becomes taxable income (Old Regime)</div>',
                    unsafe_allow_html=True)
        gross   = old["gross_salary"]
        hra_ex  = old["hra"]["hra_exemption"]
        std_d   = old["standard_deduction"]
        total_d = old["deductions"]["total_deductions"]
        taxable = old["net_taxable_income"]
        wf_fig = go.Figure(go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=["Gross", "HRA Exempt.", "Std. Ded.", "Chap VI-A", "Taxable"],
            y=[gross, -hra_ex, -std_d, -total_d, taxable],
            connector={"line": {"color": "#e8e6e1", "width": 1}},
            decreasing={"marker": {"color": "#66bb6a", "line": {"width": 0}}},
            increasing={"marker": {"color": "#ef5350", "line": {"width": 0}}},
            totals={"marker": {"color": "#1a5fa8", "line": {"width": 0}}},
            textposition="outside",
            text=[rupee(gross), f"-{rupee(hra_ex)}", f"-{rupee(std_d)}", f"-{rupee(total_d)}", rupee(taxable)],
        ))
        wf_fig.update_layout(height=300, showlegend=False,
                             margin=dict(t=30, b=10, l=0, r=0),
                             plot_bgcolor="white", paper_bgcolor="white",
                             font=dict(family="Outfit", size=11),
                             yaxis=dict(showgrid=True, gridcolor="#f0ede6", title="", tickformat=","),
                             xaxis=dict(title=""))
        st.plotly_chart(wf_fig, use_container_width=True, config={"displayModeBar": False})

    section_divider()

    d1, d2 = st.columns(2, gap="large")
    ded = old["deductions"]

    with d1:
        st.markdown('<div class="sec-title">Deduction Utilisation</div>'
                    '<div class="sec-sub">How much of each annual allowance you have claimed</div>',
                    unsafe_allow_html=True)
        ded_bar("80C  (EPF + PPF + ELSS + LIC)",  ded["80c"]["allowed_80c_deduction"],  150_000)
        ded_bar("80D  Health Insurance - Self",     ded["80d"]["allowed_80d_self"],        25_000)
        ded_bar("80D  Health Insurance - Parents",  ded["80d"]["allowed_80d_parents"],     50_000)
        ded_bar("NPS  80CCD(1B) Voluntary",         ded["nps"]["allowed_80ccd1b"],         50_000)
        ded_bar("Home Loan Interest Sec 24(b)",     ded["home_loan"],                     200_000)
        ded_bar("80TTA / 80TTB  Savings Interest",  ded["80tta_ttb"]["allowed_deduction"], 50_000)

    with d2:
        st.markdown('<div class="sec-title">Missed Deductions</div>'
                    '<div class="sec-sub">Unclaimed deductions - your money left on the table</div>',
                    unsafe_allow_html=True)
        if not res["missed_deductions"]:
            alert("green", "✅", "<strong>Fully optimised!</strong> You have claimed all major deductions.")
        else:
            st.markdown('<div class="missed-list">', unsafe_allow_html=True)
            for m in res["missed_deductions"]:
                sv = (f'<span class="missed-saving">Save {rupee_sym(m["potential_saving"])}</span>'
                      if m.get("potential_saving") else "")
                st.markdown(
                    f'<div class="missed-row">'
                    f'<span class="missed-tag">{m["section"]}</span>'
                    f'<span class="missed-hint">{m["hint"]}</span>'
                    f'{sv}</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
            if res["total_potential_saving"] > 0:
                st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
                alert("gold", "💡",
                      f'You are leaving <strong>{rupee_sym(int(res["total_potential_saving"]))}</strong> '
                      f'of tax savings unclaimed this year.')

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    with st.expander("🔍 View Raw Engine Output (JSON)"):
        st.json(res)


# ══════════════════════════════════════════════════════════════════
#  PAGE: WHAT-IF SIMULATOR
# ══════════════════════════════════════════════════════════════════

elif active == "whatif":

    if st.session_state.tax_result is None:
        alert("blue", "ℹ️", "Calculate taxes first from <strong>Enter Tax Details</strong>.")
        st.stop()

    st.markdown("""
    <div class="page-hero">
      <div class="page-hero-eyebrow">Interactive Tool</div>
      <div class="page-hero-title">What-If Tax Simulator</div>
      <div class="page-hero-sub">Drag the sliders to instantly see how additional investments reduce your tax in real time.</div>
    </div>""", unsafe_allow_html=True)

    res     = st.session_state.tax_result
    old_tax = res["old_regime"]["final_tax"]
    new_tax = res["new_regime"]["final_tax"]
    base    = build_user_data()

    sl_col, res_col = st.columns([1, 1], gap="large")

    with sl_col:
        st.markdown("""
        <div class="input-card green">
          <div class="card-header"><div class="card-label">&#127898;&nbsp; Adjust Investments</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        sim_80c  = st.slider("80C Investments (Rs.)", 0, 150_000,
                             min(int(base["epf_employee"] + base["declared_80c"] + base["extra_80c"]), 150_000),
                             5_000)
        sim_80d  = st.slider("80D Health Insurance - Self (Rs.)", 0, 50_000,
                             int(base["self_80d"]), 1_000)
        sim_nps  = st.slider("NPS 80CCD(1B) Voluntary (Rs.)", 0, 50_000,
                             int(base["employee_nps"]), 1_000)
        sim_home = st.slider("Home Loan Interest Sec 24(b) (Rs.)", 0, 200_000,
                             int(base["home_loan_interest"]), 5_000)
        st.markdown("</div></div>", unsafe_allow_html=True)

        total_sim = sim_80c + sim_80d + sim_nps + sim_home
        st.markdown(f"""
        <div class="flat-card" style="text-align:center;margin-top:4px">
          <div style="font-size:0.6rem;color:var(--ink-4);text-transform:uppercase;
                      letter-spacing:1.2px;margin-bottom:6px;font-weight:600">Total Simulated Deductions</div>
          <div style="font-family:'Cormorant Garamond',serif;font-size:2rem;font-weight:700;
                      color:var(--ink);line-height:1">{rupee_sym(total_sim)}</div>
        </div>""", unsafe_allow_html=True)

    sim_data = dict(base)
    sim_data.update({"epf_employee": 0, "declared_80c": 0, "extra_80c": sim_80c,
                     "self_80d": sim_80d, "employee_nps": sim_nps, "home_loan_interest": sim_home})
    sim_res = compare_tax_regimes(sim_data)
    sim_old = sim_res["old_regime"]["final_tax"]
    sim_new = sim_res["new_regime"]["final_tax"]
    d_old   = old_tax - sim_old
    d_new   = new_tax - sim_new

    with res_col:
        st.markdown("""
        <div class="input-card">
          <div class="card-header"><div class="card-label">&#128202;&nbsp; Live Tax Preview</div></div>
          <div class="card-body">
        """, unsafe_allow_html=True)
        m1, m2 = st.columns(2)
        m1.metric("Old Regime (simulated)", rupee(sim_old),
                  delta=f"-{rupee(d_old)}" if d_old > 0 else "No change",
                  delta_color="normal")
        m2.metric("New Regime (simulated)", rupee(sim_new),
                  delta=f"-{rupee(d_new)}" if d_new > 0 else "No change",
                  delta_color="normal")
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        if d_old > 0:
            alert("green", "✅",
                  f'These changes save an extra <strong>Rs. {int(d_old):,}</strong>/year '
                  f'in Old Regime (Rs. {int(d_old/12):,}/month).')
        else:
            alert("blue", "ℹ️", "Your current deductions are already optimal for Old Regime.")
        st.markdown("</div></div>", unsafe_allow_html=True)

    section_divider()
    st.markdown('<div class="sec-title">Before vs After</div>'
                '<div class="sec-sub">Current vs simulated tax under both regimes</div>',
                unsafe_allow_html=True)

    ba_df = pd.DataFrame({
        "Scenario": ["Current\n(Old)", "Simulated\n(Old)", "Current\n(New)", "Simulated\n(New)"],
        "Tax (Rs.)": [old_tax, sim_old, new_tax, sim_new],
        "Type": ["Current", "Optimised", "Current", "Optimised"],
    })
    fig2 = px.bar(ba_df, x="Scenario", y="Tax (Rs.)", color="Type",
                  color_discrete_map={"Current": "#ef5350", "Optimised": "#42a5f5"},
                  text_auto=",.0f")
    fig2.update_traces(textposition="outside", marker_line_width=0)
    fig2.update_layout(height=340, showlegend=True,
                       plot_bgcolor="white", paper_bgcolor="white",
                       margin=dict(t=30, b=10),
                       font=dict(family="Outfit", size=12),
                       yaxis=dict(showgrid=True, gridcolor="#f0ede6", tickformat=",", title=""),
                       xaxis=dict(title=""),
                       legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})


# ══════════════════════════════════════════════════════════════════
#  PAGE: REGIME THRESHOLD
# ══════════════════════════════════════════════════════════════════

elif active == "threshold":

    if st.session_state.tax_result is None:
        alert("blue", "ℹ️", "Calculate taxes first.")
        st.stop()

    st.markdown("""
    <div class="page-hero">
      <div class="page-hero-eyebrow">Strategic Tool</div>
      <div class="page-hero-title">Regime Switch Threshold</div>
      <div class="page-hero-sub">The exact deduction amount where Old Regime becomes better than New Regime - your personal crossover point.</div>
    </div>""", unsafe_allow_html=True)

    res   = st.session_state.tax_result
    tinfo = res["regime_switch_threshold"]
    base  = build_user_data()

    steps = list(range(0, 350_001, 8_000))
    old_taxes, new_taxes = [], []
    for d in steps:
        td = dict(base)
        td.update({"epf_employee": 0, "declared_80c": 0,
                   "extra_80c": min(d, 150_000),
                   "self_80d": min(max(d - 150_000, 0), 50_000),
                   "employee_nps": min(max(d - 200_000, 0), 50_000),
                   "home_loan_interest": 0})
        r = compare_tax_regimes(td)
        old_taxes.append(r["old_regime"]["final_tax"])
        new_taxes.append(r["new_regime"]["final_tax"])

    breakeven   = tinfo["breakeven_deduction"]
    current_ded = (min(base["epf_employee"] + base["declared_80c"] + base["extra_80c"], 150_000)
                   + base["self_80d"] + base["employee_nps"] + base["home_loan_interest"])

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=steps, y=old_taxes, name="Old Regime",
                              line=dict(color="#e57373", width=2.5)))
    fig3.add_trace(go.Scatter(x=steps, y=new_taxes, name="New Regime",
                              line=dict(color="#66bb6a", width=2.5)))
    fig3.add_vline(x=breakeven, line_dash="dash", line_color="#1a5fa8", line_width=1.5,
                   annotation_text=f"  Breakeven {rupee(breakeven)}",
                   annotation_font=dict(color="#1a5fa8", size=11))
    fig3.add_vline(x=current_ded, line_dash="dot", line_color="#b7860b", line_width=1.5,
                   annotation_text=f"  Your deductions {rupee(current_ded)}",
                   annotation_font=dict(color="#b7860b", size=11),
                   annotation_position="bottom right")
    fig3.update_layout(height=400, plot_bgcolor="white", paper_bgcolor="white",
                       font=dict(family="Outfit", size=12),
                       xaxis=dict(title="Total Deductions (Rs.)", showgrid=True, gridcolor="#f0ede6", tickformat=","),
                       yaxis=dict(title="Tax Payable (Rs.)", showgrid=True, gridcolor="#f0ede6", tickformat=","),
                       legend=dict(orientation="h", y=-0.16, x=0.5, xanchor="center"),
                       margin=dict(t=30, b=50, l=0, r=0))
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    t1, t2, t3 = st.columns(3, gap="large")
    gap_val = max(breakeven - current_ded, 0)
    color   = "var(--green)" if gap_val == 0 else "var(--et-red)"

    t1.markdown(f'<div class="thresh-stat"><div class="thresh-stat-val">{rupee_sym(breakeven)}</div>'
                f'<div class="thresh-stat-lbl">Breakeven Point</div></div>', unsafe_allow_html=True)
    t2.markdown(f'<div class="thresh-stat"><div class="thresh-stat-val">{rupee_sym(current_ded)}</div>'
                f'<div class="thresh-stat-lbl">Your Deductions</div></div>', unsafe_allow_html=True)
    t3.markdown(f'<div class="thresh-stat"><div class="thresh-stat-val" style="color:{color}">'
                f'{rupee_sym(gap_val) if gap_val > 0 else "&mdash;"}</div>'
                f'<div class="thresh-stat-lbl">Gap to Old Regime Win</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    if current_ded >= breakeven:
        alert("green", "✅",
              f'<strong>Old Regime is right for you.</strong> Your deductions ({rupee_sym(current_ded)}) '
              f'exceed the breakeven ({rupee_sym(breakeven)}). Keep investing to maintain this advantage.')
    else:
        alert("red", "⚠️",
              f'<strong>New Regime is currently better.</strong> You need {rupee_sym(int(gap_val))} more '
              f'in deductions to tip the scales. Use the What-If Simulator to explore how.')


# ══════════════════════════════════════════════════════════════════
#  PAGE: AI CA MENTOR
# ══════════════════════════════════════════════════════════════════

elif active == "ai":

    if st.session_state.tax_result is None:
        alert("blue", "ℹ️", "Calculate taxes first, then come back here for your personalised CA report.")
        st.stop()

    st.markdown("""
    <div class="page-hero">
      <div class="page-hero-eyebrow">Local AI &middot; Powered by Ollama</div>
      <div class="page-hero-title">Your Personal CA Mentor</div>
      <div class="page-hero-sub">An AI Chartered Accountant explains your tax position, identifies every missed opportunity, and builds a personalised investment plan &mdash; all running on your machine. Zero data transmitted.</div>
    </div>""", unsafe_allow_html=True)

    user_profile = {
        "risk_profile":    st.session_state.risk_profile,
        "monthly_surplus": st.session_state.surplus,
    }

    if st.session_state.ai_report is None:
        ai_l, ai_r = st.columns([5, 2], gap="large")
        with ai_l:
            alert("blue", "🤖",
                  f'Ready to generate your report. &nbsp;<strong>Risk profile:</strong> {st.session_state.risk_profile}'
                  f' &nbsp;&middot;&nbsp; <strong>Monthly surplus:</strong> {rupee_sym(st.session_state.surplus)}<br>'
                  f'<em style="color:var(--ink-3)">First run may take 30-60 seconds while the model loads.</em>')
        with ai_r:
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            if st.button("Generate CA Report 📝", type="primary", use_container_width=True):
                with st.spinner("AI CA is reviewing your numbers…"):
                    st.session_state.ai_report = generate_explanation(
                        st.session_state.tax_result, user_profile)
                st.rerun()
    else:
        _, regen_col = st.columns([5, 1])
        with regen_col:
            if st.button("♻️ Regenerate", use_container_width=True):
                st.session_state.ai_report = None
                st.rerun()

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        st.markdown("""
        <div class="ai-card">
          <div class="ai-card-header">
            <div class="ai-avatar">CA</div>
            <div>
              <div class="ai-header-name">AI Chartered Accountant</div>
              <div class="ai-header-sub">Personalised analysis &middot; Local Ollama model &middot; Zero data transmitted</div>
            </div>
          </div>
          <div class="ai-card-body">
        """, unsafe_allow_html=True)
        st.markdown(st.session_state.ai_report)
        st.markdown("</div></div>", unsafe_allow_html=True)

        st.markdown("""
        <div style="margin-top:12px;font-size:0.67rem;color:var(--ink-4);padding:0 4px">
          &#9888;&#65039; Disclaimer: AI-generated for the ET Hackathon. Not registered investment advice.
          Consult a SEBI-registered CA for official guidance.
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
#  PAGE: DOWNLOAD PDF REPORT
# ══════════════════════════════════════════════════════════════════

elif active == "report":

    if st.session_state.tax_result is None:
        alert("blue", "ℹ️", "Calculate taxes first, then generate your report.")
        st.stop()

    st.markdown("""
    <div class="page-hero">
      <div class="page-hero-eyebrow">Exportable Document</div>
      <div class="page-hero-title">Download Your Tax Report</div>
      <div class="page-hero-sub">A professional PDF summary you can share with your CA, keep for your records, or refer to at any time.</div>
    </div>""", unsafe_allow_html=True)

    res = st.session_state.tax_result
    old = res["old_regime"]
    new = res["new_regime"]

    prev, gap_col, btn = st.columns([3, 0.15, 1.2])

    with prev:
        ai_note       = "AI CA report included" if st.session_state.ai_report else "Generate AI report first for full analysis"
        ai_note_color = "var(--green)" if st.session_state.ai_report else "var(--ink-4)"
        st.markdown(f"""
        <div class="flat-card">
          <div style="font-size:0.6rem;color:var(--ink-4);text-transform:uppercase;
                      letter-spacing:1.5px;margin-bottom:12px;font-weight:700">Report Preview</div>
          <div style="font-family:'Cormorant Garamond',serif;font-size:1.7rem;font-weight:700;
                      color:var(--ink);margin-bottom:18px;letter-spacing:-0.2px">
            FY 2024-25 &middot; Tax Summary Report
          </div>
          <div class="summary-grid">
            <div>
              <div class="summary-cell-label">Best Regime</div>
              <div class="summary-cell-val green">{res['better_regime']}</div>
            </div>
            <div>
              <div class="summary-cell-label">Old Regime Tax</div>
              <div class="summary-cell-val">{rupee_sym(old['final_tax'])}</div>
            </div>
            <div>
              <div class="summary-cell-label">New Regime Tax</div>
              <div class="summary-cell-val">{rupee_sym(new['final_tax'])}</div>
            </div>
          </div>
          <div style="font-size:0.76rem;color:var(--ink-3);line-height:1.7;
                      border-top:1px solid var(--line);padding-top:14px">
            &#10003; Regime comparison &nbsp;&middot;&nbsp; Deduction breakdown &nbsp;&middot;&nbsp;
            Missed deductions &nbsp;&middot;&nbsp; What-if scenario &nbsp;&middot;&nbsp;
            <span style="color:{ai_note_color}">{ai_note}</span>
          </div>
        </div>""", unsafe_allow_html=True)

    with btn:
        st.markdown("<div style='height:90px'></div>", unsafe_allow_html=True)
        gen = st.button("📥 Generate & Download PDF", type="primary", use_container_width=True)

    if gen:
        # ── Build PDF ──────────────────────────────────────────────
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_margins(15, 15, 15)

        # Title
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(192, 57, 43)
        pdf.cell(0, 10, _safe("The Economic Times -- AI Tax Wizard"), ln=True, align="C")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6,
                 _safe(f"FY 2024-25  |  Generated: {datetime.date.today().strftime('%d %B %Y')}"),
                 ln=True, align="C")
        pdf.ln(4)

        # Recommendation banner
        pdf.set_fill_color(234, 250, 241)
        pdf.set_text_color(26, 122, 74)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 9,
                 _safe(f"  Best Regime: {res['better_regime']}  |  "
                       f"Annual Saving: Rs. {res['tax_saving_by_choosing_better']:,.0f}"),
                 ln=True, fill=True)
        pdf.ln(4)

        # Tax comparison table
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Tax Comparison", ln=True)
        pdf.set_fill_color(245, 245, 245)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(80, 6, "Item",       border=1, fill=True)
        pdf.cell(50, 6, "Old Regime", border=1, fill=True, align="C")
        pdf.cell(50, 6, "New Regime", border=1, fill=True, align="C")
        pdf.ln()
        pdf.set_font("Helvetica", "", 9)
        for lbl, ov, nv in [
            ("Gross Salary",           old["gross_salary"],                   new["gross_salary"]),
            ("HRA Exemption",          old["hra"]["hra_exemption"],           0),
            ("Standard Deduction",     old["standard_deduction"],             new["standard_deduction"]),
            ("Total Deductions",       old["deductions"]["total_deductions"], new.get("employer_nps_deduction", 0)),
            ("Net Taxable Income",     old["net_taxable_income"],             new["net_taxable_income"]),
            ("Tax before Rebate",      old["tax_before_rebate"],              new["tax_before_rebate"]),
            ("87A Rebate",             old["tax_before_rebate"] - old["tax_after_rebate"],
                                       new["tax_before_rebate"] - new["tax_after_rebate"]),
            ("Final Tax (with Cess)",  old["final_tax"],                      new["final_tax"]),
        ]:
            pdf.cell(80, 5.5, _safe(lbl), border=1)
            pdf.cell(50, 5.5, f"Rs. {ov:,.0f}", border=1, align="R")
            pdf.cell(50, 5.5, f"Rs. {nv:,.0f}", border=1, align="R")
            pdf.ln()
        pdf.ln(5)

        # Missed deductions
        if res["missed_deductions"]:
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(192, 57, 43)
            pdf.cell(0, 7, "Missed Deductions -- Action Required", ln=True)
            pdf.set_text_color(30, 30, 30)
            pdf.set_font("Helvetica", "", 9)
            for m in res["missed_deductions"]:
                pdf.multi_cell(0, 5.5, _safe(f"[{m['section']}]  {m['hint']}"))
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(26, 122, 74)
            pdf.cell(0, 7,
                     _safe(f"Total Potential Saving: Rs. {res['total_potential_saving']:,.0f}"),
                     ln=True)
            pdf.ln(3)

        # What-if scenario
        wi = res.get("what_if_optimised", {})
        if wi:
            pdf.set_text_color(30, 30, 30)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 7, "Optimised Scenario (What-If)", ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.cell(0, 5.5,
                     _safe(f"Optimised Tax (all deductions maxed): Rs. {wi.get('optimised_tax', 0):,.0f}"),
                     ln=True)
            pdf.cell(0, 5.5,
                     _safe(f"Additional Saving vs Current:         Rs. {wi.get('additional_saving', 0):,.0f}"),
                     ln=True)

        # AI CA report (new page)
        if st.session_state.ai_report:
            pdf.add_page()
            pdf.set_text_color(30, 30, 30)
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, "AI CA Report", ln=True)
            pdf.set_font("Helvetica", "", 8.5)
            cleaned = _clean_ai(st.session_state.ai_report)
            pdf.multi_cell(0, 5, cleaned)

        # Footer
        pdf.set_y(-18)
        pdf.set_font("Helvetica", "I", 7)
        pdf.set_text_color(160, 160, 160)
        pdf.cell(0, 5,
                 "Disclaimer: AI-generated tax summary for ET Hackathon. Not registered financial advice.",
                 align="C")

        # Output as bytes
        try:
            pdf_bytes = pdf.output(dest="S").encode("latin-1")
            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_bytes,
                file_name=f"ET_TaxWizard_{datetime.date.today()}.pdf",
                mime="application/pdf",
            )
            st.success("Your PDF is ready! Click Download above.")
        except Exception as e:
            st.error(f"PDF Generation failed: {e}")

st.markdown('</div>', unsafe_allow_html=True)
