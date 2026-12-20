"""Colour palette, global CSS and the shared Plotly look (professional dark navy theme)."""
import streamlit as st

PALETTES = {
    "dark": dict(bg="#0B1120", sidebar="#111827", card="#172033", card2="#1E293B", border="#26324A",
                 text="#F8FAFC", muted="#94A3B8", shadow="0 4px 18px rgba(0,0,0,.28)",
                 grid="rgba(148,163,184,.14)", heat=["#172033", "#3730A3", "#6366F1", "#38BDF8"]),
}
PRIMARY, SECONDARY, SUCCESS, WARN, DANGER = "#6366F1", "#38BDF8", "#22C55E", "#F59E0B", "#EF4444"
COLORWAY = [PRIMARY, SECONDARY, SUCCESS, WARN, "#F472B6", "#A78BFA", "#14B8A6", "#FB7185"]


def current() -> str:
    return "dark"   # dark navy theme only (see README: a light toggle cannot theme all Streamlit widgets cleanly)


def pal() -> dict:
    return PALETTES[current()]


def inject_css():
    p = pal()
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root {{ --bg:{p['bg']}; --sidebar:{p['sidebar']}; --card:{p['card']}; --card2:{p['card2']}; --border:{p['border']};
        --text:{p['text']}; --muted:{p['muted']}; --primary:{PRIMARY}; --secondary:{SECONDARY}; --success:{SUCCESS};
        --shadow:{p['shadow']}; }}
html, body, [class*="css"], .stApp {{ font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif; }}
.stApp {{
     background:
       radial-gradient(900px 520px at 88% -12%, rgba(99,102,241,.16), transparent 68%),
       radial-gradient(760px 480px at 6% 112%, rgba(56,189,248,.07), transparent 62%),
       var(--bg);
     color:var(--text);
}}
* {{ scrollbar-width:thin; scrollbar-color:var(--border) transparent; }}
::selection {{ background:rgba(99,102,241,.35); }}
header[data-testid="stHeader"] {{ background:transparent; }}
#MainMenu, footer, .stDeployButton, [data-testid="stAppDeployButton"] {{ visibility:hidden; display:none; }}
.block-container {{ padding-top:1.6rem; padding-bottom:3rem; max-width:1500px; }}
h1,h2,h3,h4,h5,p,label,span,li,div {{ color:inherit; }}
h1,h2,h3 {{ letter-spacing:-0.02em; font-weight:700; }}
a {{ color:var(--secondary); }}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{ background:var(--sidebar); border-right:1px solid var(--border); }}
section[data-testid="stSidebar"] > div {{ padding-top:.4rem; }}
.brand {{ display:flex; align-items:center; gap:.7rem; padding:.3rem .2rem 1rem .2rem; }}
.brand .logo {{ width:38px; height:38px; border-radius:11px; display:flex; align-items:center; justify-content:center;
               background:linear-gradient(135deg,{PRIMARY},{SECONDARY}); font-size:1.15rem; }}
.brand .t1 {{ font-weight:700; font-size:1rem; line-height:1.1; }}
.brand .t2 {{ font-size:.72rem; color:var(--muted); }}
.side-label {{ font-size:.68rem; font-weight:600; letter-spacing:.09em; text-transform:uppercase; color:var(--muted);
              margin:1.1rem 0 .35rem .2rem; }}
section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap:.1rem; }}
section[data-testid="stSidebar"] label[data-baseweb="radio"], section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {{
     padding:.5rem .75rem; border-radius:10px; width:100%; cursor:pointer; transition:background .15s, transform .15s; margin:0; }}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover, section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover {{
     background:var(--card2); transform:translateX(2px); }}
/* hide the round radio dot (works for both older and newer Streamlit markup) */
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child,
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child {{ display:none; }}
section[data-testid="stSidebar"] label:has(input:checked), section[data-testid="stSidebar"] label[data-selected="true"] {{
     background:linear-gradient(90deg,rgba(99,102,241,.28),rgba(99,102,241,.06)); box-shadow:inset 3px 0 0 {PRIMARY}; }}
section[data-testid="stSidebar"] div[role="radiogroup"] p {{ font-size:.92rem; font-weight:500; }}

/* ---------- inputs (work in both themes) ---------- */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, div[data-baseweb="base-input"],
.stNumberInput input, .stTextInput input, .stDateInput input {{
     background:var(--card2) !important; color:var(--text) !important; border-color:var(--border) !important; border-radius:10px; }}
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {{ background:var(--card) !important; color:var(--text) !important; }}
span[data-baseweb="tag"] {{ background:rgba(99,102,241,.25) !important; color:var(--text) !important; border-radius:7px; }}
.stButton > button, .stDownloadButton > button {{ border-radius:10px; border:1px solid var(--border); background:var(--card2);
     color:var(--text); font-weight:600; transition:all .15s; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ border-color:{PRIMARY}; color:{PRIMARY}; transform:translateY(-1px); }}
.stButton > button[kind="primary"], .stFormSubmitButton > button {{ background:linear-gradient(135deg,{PRIMARY},#4F46E5);
     color:#fff !important; border:none; padding:.7rem 1rem; font-size:1rem; box-shadow:0 6px 18px rgba(99,102,241,.4); }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {{ filter:brightness(1.1); color:#fff !important; }}
button[data-baseweb="tab"] {{ font-weight:600; }}
[data-testid="stTabs"] [aria-selected="true"] {{ color:{PRIMARY}; }}

/* ---------- cards ---------- */
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]) {{ }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background:var(--card); border:1px solid var(--border) !important;
     border-radius:16px; box-shadow:var(--shadow); padding:.35rem .5rem; transition:border-color .2s; }}
[data-testid="stVerticalBlockBorderWrapper"]:hover {{ border-color:rgba(99,102,241,.55) !important; }}
[data-testid="stForm"] {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:1.3rem; box-shadow:var(--shadow); }}
[data-testid="stExpander"] {{ background:var(--card); border:1px solid var(--border); border-radius:14px; }}
[data-testid="stAlert"] {{ border-radius:12px; }}

.page-header {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:1rem; align-items:flex-end; margin-bottom:1.1rem; }}
.page-header h1 {{ margin:0; font-size:1.9rem; }}
.page-header .sub {{ color:var(--muted); font-size:.95rem; margin-top:.25rem; }}
.meta-pill {{ display:inline-block; background:var(--card2); border:1px solid var(--border); border-radius:999px;
             padding:.22rem .7rem; font-size:.74rem; color:var(--muted); margin:.15rem .25rem 0 0; white-space:normal; }}
.meta-pill b {{ color:var(--text); font-weight:600; }}
.chip {{ display:inline-block; background:rgba(99,102,241,.16); color:{PRIMARY}; border-radius:999px; padding:.18rem .65rem;
        font-size:.74rem; font-weight:600; margin:.15rem .25rem 0 0; }}
.section-title {{ font-size:1.05rem; font-weight:700; margin:1.4rem 0 .5rem 0; display:flex; align-items:center; gap:.55rem; }}
.section-title::before {{ content:""; width:4px; height:1.05em; border-radius:999px;
             background:linear-gradient(180deg,{PRIMARY},{SECONDARY}); flex:0 0 auto; }}
.section-sub {{ color:var(--muted); font-size:.86rem; margin:-.35rem 0 .7rem 0; }}

.kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:.9rem; margin:.4rem 0 1.1rem 0; }}
.kpi {{ background:linear-gradient(145deg,rgba(99,102,241,.10),rgba(23,32,51,0) 46%),var(--card);
       border:1px solid var(--border); border-radius:16px; padding:1rem 1.1rem; box-shadow:var(--shadow);
       transition:transform .18s, border-color .18s; min-width:0; overflow-wrap:anywhere; }}
.kpi:hover {{ transform:translateY(-3px); border-color:rgba(99,102,241,.6); }}
.kpi .top {{ display:flex; justify-content:space-between; align-items:center; }}
.kpi .lbl {{ font-size:.78rem; color:var(--muted); font-weight:500; }}
.kpi .ico {{ width:34px; height:34px; border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:1rem; }}
.kpi .val {{ font-size:1.85rem; font-weight:800; letter-spacing:-0.03em; margin:.35rem 0 .1rem 0; line-height:1.1; }}
.kpi .note {{ font-size:.74rem; color:var(--muted); }}

.result-card {{ background:linear-gradient(145deg,rgba(99,102,241,.10),rgba(23,32,51,0) 46%),var(--card);
     border:1px solid var(--border); border-radius:18px; padding:1.4rem 1.5rem; box-shadow:var(--shadow); height:100%; }}
.result-card .lbl {{ font-size:.82rem; color:var(--muted); font-weight:600; text-transform:uppercase; letter-spacing:.06em; }}
.result-card .big {{ font-size:3rem; font-weight:800; letter-spacing:-0.04em; line-height:1.1; margin:.35rem 0; }}
.badge {{ display:inline-block; padding:.25rem .8rem; border-radius:999px; font-size:.8rem; font-weight:700; }}
.badge.hi {{ background:rgba(34,197,94,.18); color:{SUCCESS}; }}
.badge.lo {{ background:rgba(245,158,11,.18); color:{WARN}; }}
.callout {{ border-left:4px solid {PRIMARY}; background:var(--card); border-radius:0 14px 14px 0; padding:.9rem 1.1rem; margin:.6rem 0; font-size:.92rem; }}
.callout.warn {{ border-left-color:{WARN}; }}
.callout.ok {{ border-left-color:{SUCCESS}; }}
.member {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:1.2rem; text-align:center; box-shadow:var(--shadow); }}
.member .av {{ width:56px; height:56px; border-radius:50%; margin:0 auto .6rem auto; display:flex; align-items:center; justify-content:center;
              font-weight:700; font-size:1.2rem; color:#fff; background:linear-gradient(135deg,{PRIMARY},{SECONDARY}); }}
.tech {{ display:inline-block; background:var(--card2); border:1px solid var(--border); border-radius:10px; padding:.35rem .8rem; margin:.2rem; font-size:.85rem; font-weight:500; }}
.empty {{ text-align:center; padding:3rem 1rem; color:var(--muted); }}

/* ---------- responsive ---------- */
@media (max-width: 992px) {{ .block-container {{ padding-left:1rem; padding-right:1rem; }} .page-header h1 {{ font-size:1.55rem; }} }}
@media (max-width: 640px) {{
     .block-container {{ padding-top:1.1rem; padding-left:.85rem; padding-right:.85rem; }}
     .kpi-grid {{ gap:.65rem; }}
     .kpi {{ padding:.85rem .9rem; }}
     .kpi .val {{ font-size:1.5rem; }}
     .result-card {{ padding:1.15rem; }}
     .result-card .big {{ font-size:2.3rem; }}
     .page-header {{ gap:.6rem; }}
     .page-header h1 {{ font-size:1.35rem; }}
     .meta-pill {{ font-size:.7rem; }}
}}
</style>""", unsafe_allow_html=True)


def plotly_layout() -> dict:
    p = pal()
    return dict(template="plotly_dark" if current() == "dark" else "plotly_white",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, Segoe UI, sans-serif", color=p["text"], size=12),
                colorway=COLORWAY, margin=dict(l=10, r=10, t=46, b=10),
                title=dict(font=dict(size=14, color=p["text"]), x=0.01),
                hoverlabel=dict(bgcolor=p["card2"], bordercolor=p["border"], font=dict(color=p["text"])),
                legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
