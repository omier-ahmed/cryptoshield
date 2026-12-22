"""Shared look-and-feel for every page: the "Intaglio" design system.

Palette (see also .streamlit/config.toml):
    ink      #0F1B2D  page background, like dark security paper
    surface  #16243A  raised panels
    rule     #2A3B57  borders and hairlines
    paper    #EDE6D6  body text
    brass    #C9A35B  accent: actions, focus, the engraved line-work
    status   verified #5FB3A1 · caution #E8A33D · rejected #D9695F · note #8FB2E0
"""
from __future__ import annotations

import html
import re
from contextlib import contextmanager
from pathlib import Path

import streamlit as st

from core.errors import IntegrityError, InvalidInputError, InvalidKeyError, ShieldError
from ui import guilloche

ASSETS = Path(__file__).resolve().parents[1] / "assets"

INK, SURFACE, RULE, PAPER, MUTED = "#0F1B2D", "#16243A", "#2A3B57", "#EDE6D6", "#9AA3B2"
BRASS, BRASS_LIGHT = "#C9A35B", "#E2C489"
OK, WARN, BAD, INFO = "#5FB3A1", "#E8A33D", "#D9695F", "#8FB2E0"
SERIES = [BRASS, INFO, OK, WARN, "#B29BD8", BAD]  # chart order

CSS = """
<style>
:root{
  --ink:#0F1B2D; --ink-deep:#0B1524; --surface:#16243A; --surface-2:#1B2B45;
  --rule:#2A3B57; --rule-soft:#1E2D45; --paper:#EDE6D6; --muted:#9AA3B2; --faint:#6F7C90;
  --brass:#C9A35B; --brass-light:#E2C489; --brass-ink:#1A1408;
  --ok:#5FB3A1; --warn:#E8A33D; --bad:#D9695F; --info:#8FB2E0;
  --mono:"JetBrains Mono", Consolas, monospace;
}

/* ---------- canvas ---------- */
.stApp{background:
   radial-gradient(1200px 500px at 85% -10%, rgba(201,163,91,.07), transparent 60%),
   var(--ink);}
.block-container{padding-top:1.6rem !important; padding-bottom:4rem !important; max-width:1180px;}
header[data-testid="stHeader"]{background:transparent;}
::selection{background:rgba(201,163,91,.35); color:var(--paper);}

/* ---------- type ---------- */
h1{letter-spacing:-.035em !important; line-height:1.02 !important;}
h2,h3{letter-spacing:-.02em !important;}
.stMarkdown p, .stMarkdown li{line-height:1.6;}
.stMarkdown p, .stMarkdown li, .stCaption{max-width:78ch;}
.stMarkdown code{font-size:.86em; padding:.1em .35em; border-radius:4px;
  background:var(--ink-deep); color:var(--brass-light); border:1px solid var(--rule-soft);}
[data-testid="stCaptionContainer"]{color:var(--muted) !important;}
hr{border-color:var(--rule-soft) !important;}

/* ---------- page header ---------- */
.cs-head{position:relative; margin:0 0 .2rem;}
.cs-sub code{font-family:var(--mono); font-size:.86em; color:var(--brass-light);}
.cs-band{display:block; width:100%; height:28px; margin-bottom:1.1rem;
  -webkit-mask-image:linear-gradient(90deg,#000 0%,#000 55%,transparent 100%);
          mask-image:linear-gradient(90deg,#000 0%,#000 55%,transparent 100%);}
.cs-crumb{font-size:.85rem; color:var(--brass); font-weight:550; margin:0 0 .35rem;}
.cs-crumb span{color:var(--faint); margin:0 .45rem;}
.cs-title{font-size:2.6rem; font-weight:720; letter-spacing:-.035em; line-height:1.05;
  color:var(--paper); margin:0;}
.cs-sub{color:var(--muted); font-size:1.05rem; line-height:1.55; max-width:68ch; margin:.6rem 0 0;}

/* ---------- section heading inside a page ---------- */
.cs-section{display:flex; align-items:baseline; gap:.8rem; margin:1.6rem 0 .1rem;
  padding-bottom:.55rem; border-bottom:1px solid var(--rule-soft);}
.cs-section h3{margin:0 !important; padding:0 !important; font-size:1.25rem !important;}
.cs-section .cs-step{font-family:var(--mono); font-size:.8rem; color:var(--brass);
  border:1px solid rgba(201,163,91,.45); border-radius:4px; padding:.05rem .4rem;}
.cs-section .cs-note{color:var(--faint); font-size:.88rem; margin-left:auto;}

/* ---------- seals (badges) ---------- */
.cs-seals{display:flex; flex-wrap:wrap; gap:.45rem; margin:.3rem 0 .8rem;}
.cs-seal{display:inline-flex; align-items:center; gap:.45rem; padding:.28rem .7rem .28rem .6rem;
  border-radius:999px; font-size:.82rem; font-weight:550; line-height:1.2;
  border:1px solid; background:rgba(255,255,255,.015);}
.cs-seal::before{content:""; width:.45rem; height:.45rem; border-radius:50%; background:currentColor;
  box-shadow:0 0 0 3px color-mix(in srgb, currentColor 18%, transparent);}
.cs-ok  {color:var(--ok);   border-color:color-mix(in srgb,var(--ok) 40%,transparent);}
.cs-warn{color:var(--warn); border-color:color-mix(in srgb,var(--warn) 40%,transparent);}
.cs-bad {color:var(--bad);  border-color:color-mix(in srgb,var(--bad) 45%,transparent);}
.cs-info{color:var(--info); border-color:color-mix(in srgb,var(--info) 40%,transparent);}

/* ---------- verdict stamp ---------- */
.cs-verdict{display:inline-block; font-size:1.9rem; font-weight:750; letter-spacing:-.02em;
  padding:.2rem .9rem .25rem; margin:.2rem 0 .5rem; border:2px solid currentColor; border-radius:6px;
  transform:rotate(-2deg); box-shadow:inset 0 0 0 3px var(--ink), inset 0 0 0 4px currentColor;}
@media (prefers-reduced-motion:no-preference){
  .cs-verdict{animation:cs-stamp .28s cubic-bezier(.2,1.4,.4,1) both;}
  @keyframes cs-stamp{from{transform:rotate(-2deg) scale(1.35); opacity:0} to{transform:rotate(-2deg) scale(1); opacity:1}}
}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"]{border-right:1px solid var(--rule-soft);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{border-radius:5px; margin:1px 0;
  border-left:2px solid transparent; padding-left:.6rem;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover{background:rgba(201,163,91,.07);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{
  background:linear-gradient(90deg, rgba(201,163,91,.16), rgba(201,163,91,.03));
  border-left-color:var(--brass);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] span{color:var(--paper) !important;}
section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"]{color:var(--faint) !important;
  font-size:.78rem !important; font-weight:600 !important; margin-top:.6rem;}
.cs-side-note{font-size:.8rem; color:var(--faint); line-height:1.5;}
.cs-side-note b{color:var(--muted); font-weight:600;}

/* ---------- buttons ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button{
  font-weight:600; letter-spacing:.005em; transition:background .15s, border-color .15s, transform .05s;}
.stButton button:active, .stDownloadButton button:active{transform:translateY(1px);}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"]{
  background:var(--brass); border-color:var(--brass); color:var(--brass-ink);
  box-shadow:0 1px 0 rgba(255,255,255,.25) inset, 0 6px 18px -8px rgba(201,163,91,.6);}
.stButton button[kind="primary"]:hover{background:var(--brass-light); border-color:var(--brass-light); color:var(--brass-ink);}
.stButton button[kind="primary"] *{color:var(--brass-ink) !important;}
.stButton button[kind="secondary"], .stDownloadButton button[kind="secondary"]{
  background:transparent; border-color:var(--rule);}
.stButton button[kind="secondary"]:hover, .stDownloadButton button[kind="secondary"]:hover{
  border-color:var(--brass); color:var(--brass-light);}
button:focus-visible, a:focus-visible, [role="tab"]:focus-visible{
  outline:2px solid var(--brass-light) !important; outline-offset:2px;}

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div{
  background:var(--ink-deep) !important; border-color:var(--rule) !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within{
  border-color:var(--brass) !important; box-shadow:0 0 0 3px rgba(201,163,91,.15);}
textarea, input{caret-color:var(--brass-light);}
/* ciphertext inputs only (by widget key); ordinary messages stay in the text face */
.st-key-bf_ct textarea, .st-key-fa_t textarea, .st-key-v_ct textarea{font-family:var(--mono); font-size:.88rem; line-height:1.6;}
[data-testid="stWidgetLabel"] p{font-weight:550; color:#D5CDBB;}
[data-testid="stFileUploaderDropzone"]{background:var(--ink-deep); border:1px dashed var(--rule);}

/* ---------- tabs: engraved underline ---------- */
.stTabs [data-baseweb="tab-list"]{gap:1.6rem; border-bottom:1px solid var(--rule-soft);}
.stTabs [data-baseweb="tab"]{padding:.55rem 0; font-weight:600; color:var(--muted);}
.stTabs [data-baseweb="tab"][aria-selected="true"]{color:var(--paper);}
.stTabs [data-baseweb="tab-highlight"]{background:var(--brass); height:2px;}
.stTabs [data-baseweb="tab-border"]{display:none;}

/* ---------- code / ciphertext ---------- */
div[data-testid="stCode"] pre{white-space:pre-wrap !important; word-break:break-all;
  border:1px solid var(--rule-soft); border-left:2px solid var(--brass); background:var(--ink-deep) !important;}
div[data-testid="stCode"] code{font-size:.84rem !important; line-height:1.6 !important;}

/* ---------- metrics as a ledger strip ---------- */
[data-testid="stMetric"]{padding:.2rem 0 .2rem 1rem; border-left:1px solid var(--rule);}
[data-testid="stMetricLabel"] p{color:var(--muted) !important; font-size:.85rem !important;}
[data-testid="stMetricValue"]{letter-spacing:-.03em;}

/* ---------- panels ---------- */
[data-testid="stExpander"] details{border:1px solid var(--rule-soft) !important; border-radius:6px;
  background:linear-gradient(180deg, rgba(27,43,69,.55), rgba(22,36,58,.25));}
[data-testid="stExpander"] summary{font-weight:600;}
[data-testid="stExpander"] summary:hover{color:var(--brass-light);}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]){border-color:var(--rule-soft);}
[data-testid="stAlert"]{border-radius:6px;}
[data-testid="stAlertContainer"]{border:1px solid rgba(255,255,255,.05);}
.stProgress > div > div > div > div{background:var(--brass);}
[data-testid="stDataFrame"]{border:1px solid var(--rule-soft); border-radius:6px;}

/* ---------- dashboard hero ---------- */
.cs-hero{display:grid; grid-template-columns:minmax(0,1.25fr) minmax(0,.9fr); gap:2.5rem;
  align-items:center; margin:.4rem 0 .6rem;}
.cs-hero h1.cs-wordmark{font-size:clamp(3rem, 7vw, 5.4rem); font-weight:780; letter-spacing:-.055em;
  line-height:.92; margin:0; padding:0; color:var(--paper);}
.cs-cipherline{font-family:var(--mono); font-size:.95rem; color:var(--faint); margin:.9rem 0 1.3rem;
  display:flex; gap:.7rem; align-items:center; flex-wrap:wrap;}
.cs-cipherline .k{color:var(--brass); border:1px solid rgba(201,163,91,.4); border-radius:4px; padding:0 .4rem;}
.cs-cipherline .ct{color:var(--brass-light); letter-spacing:.12em;}
.cs-hero p.lede{font-size:1.15rem; line-height:1.6; color:#CFC7B5; max-width:52ch; margin:0 0 1.1rem;}
.cs-hero .cs-seals{max-width:560px;}
.cs-rosette{width:100%; max-width:380px; display:block; margin-left:auto;}
@media (prefers-reduced-motion:no-preference){
  .cs-rosette{animation:cs-turn 140s linear infinite;}
  @keyframes cs-turn{to{transform:rotate(360deg)}}
}
@media (max-width:820px){ .cs-hero{grid-template-columns:1fr;} .cs-rosette{max-width:240px; margin:0 auto;} }

/* ---------- ledger (dashboard stats) ---------- */
.cs-ledger{display:grid; grid-template-columns:repeat(4,1fr); border-top:1px solid var(--rule);
  border-bottom:1px solid var(--rule); margin:0 0 .6rem;}
.cs-ledger div{padding:1rem 1.1rem; border-left:1px solid var(--rule-soft);}
.cs-ledger div:first-child{border-left:0; padding-left:0;}
.cs-ledger b{display:block; font-size:2.1rem; font-weight:700; letter-spacing:-.04em; line-height:1.1;
  margin-bottom:.25rem; color:var(--paper);}
.cs-ledger span{font-size:.86rem; color:var(--muted);}
@media (max-width:820px){
  .block-container{padding-top:3.6rem !important;}
  .cs-ledger{grid-template-columns:repeat(2,1fr);}
  .cs-ledger div:nth-child(odd){border-left:0; padding-left:0;}
  .cs-mod{grid-template-columns:2.4rem 1fr;} .cs-mod-desc{grid-column:2;}
}

/* ---------- module index ---------- */
.cs-index-group{color:var(--faint); font-size:.85rem; font-weight:600; margin:1.3rem 0 .1rem;}
.cs-index-group:first-child{margin-top:0;}
.cs-mod{display:grid; grid-template-columns:2.4rem minmax(0,15rem) minmax(0,1fr); gap:1rem; align-items:center;
  padding:.85rem .6rem; border-bottom:1px solid var(--rule-soft); text-decoration:none !important;
  color:inherit !important; border-radius:4px; transition:background .15s;}
.cs-mod:hover{background:rgba(201,163,91,.06);}
.cs-mod:hover .cs-mod-name{color:var(--brass-light);}
.cs-mod .ico{font-family:"Material Symbols Rounded"; font-size:1.35rem; color:var(--brass);
  width:2.4rem; height:2.4rem; display:grid; place-items:center; border:1px solid var(--rule); border-radius:50%;}
.cs-mod-name{font-weight:650; font-size:1.02rem; color:var(--paper);}
.cs-mod-desc{color:var(--muted); font-size:.93rem; line-height:1.45;}

/* ---------- demo route (a real sequence, so numbered) ---------- */
.cs-route{list-style:none; padding:0; margin:.4rem 0 0; counter-reset:step; position:relative;}
.cs-route li{position:relative; padding:0 0 1.05rem 2.8rem; counter-increment:step; color:#CFC7B5; line-height:1.55;}
.cs-route li::before{content:counter(step); position:absolute; left:0; top:-.05rem; width:1.75rem; height:1.75rem;
  border-radius:50%; border:1px solid var(--brass); color:var(--brass); font-size:.82rem; font-weight:650;
  display:grid; place-items:center; background:var(--ink);}
.cs-route li::after{content:""; position:absolute; left:.87rem; top:1.75rem; bottom:.1rem; width:1px; background:var(--rule);}
.cs-route li:last-child::after{display:none;}
.cs-route b{color:var(--paper); font-weight:650;}
.cs-route code{font-family:var(--mono); font-size:.85em; color:var(--brass-light);}
</style>
"""

KIND_BY_LABEL = {"Weak": "bad", "Medium": "warn", "Strong": "ok",
                 "Legitimate": "ok", "Spam": "warn", "Phishing": "bad", "Suspicious": "warn"}
COLOR_BY_KIND = {"ok": OK, "warn": WARN, "bad": BAD, "info": INFO}


def inject_css() -> None:
    """Called once per run from app.py, before the page script."""
    st.html(CSS)


def page(section: str, title: str, subtitle: str = "") -> None:
    """Standard page header: guilloché rule, breadcrumb, title, subtitle."""
    sub = re.sub(r"`([^`]+)`", r"<code>\1</code>", subtitle)  # app-controlled text, inline code only
    sub = f'<p class="cs-sub">{sub}</p>' if subtitle else ""
    st.html(
        f'<div class="cs-head">{guilloche.band()}'
        f'<p class="cs-crumb">CryptoShield<span>/</span>{section}</p>'
        f'<h1 class="cs-title">{title}</h1>{sub}</div>'
    )


def section(title: str, step: str | None = None, note: str = "") -> None:
    """Heading for a block inside a page. `step` only when the blocks really are a sequence."""
    s = f'<span class="cs-step">{step}</span>' if step else ""
    n = f'<span class="cs-note">{note}</span>' if note else ""
    st.html(f'<div class="cs-section">{s}<h3>{title}</h3>{n}</div>')


def badge(text: str, kind: str = "info") -> str:
    """Seal HTML. `text` is escaped, so model output and flags are safe to show."""
    return f'<span class="cs-seal cs-{kind}">{html.escape(text)}</span>'


def badges(*items: tuple[str, str]) -> None:
    st.html('<div class="cs-seals">' + "".join(badge(t, k) for t, k in items) + "</div>")


def verdict(label: str, caption: str = "") -> None:
    """A rubber-stamp result: Weak / Strong / Phishing ..."""
    color = COLOR_BY_KIND.get(KIND_BY_LABEL.get(label, "warn"), WARN)
    st.html(f'<div class="cs-verdict" style="color:{color}">{html.escape(label)}</div>')
    if caption:
        st.caption(caption)


@contextmanager
def guarded(action: str = "Operation"):
    """Turn validation/crypto errors into friendly messages. Never show tracebacks."""
    try:
        yield
    except IntegrityError as e:
        st.error(f"**Integrity check failed.** {e}", icon=":material/gpp_bad:")
    except InvalidKeyError as e:
        st.error(f"**Invalid key.** {e}", icon=":material/key_off:")
    except (InvalidInputError, ValueError) as e:
        st.error(f"**Invalid input.** {e}", icon=":material/error:")
    except ShieldError as e:
        st.error(f"**{action} failed.** {e}", icon=":material/error:")
    except Exception:  # unexpected: hide internals from the user
        st.error(f"**{action} failed** because of an unexpected error. Check your inputs and try again.",
                 icon=":material/error:")


def how_it_works(body_md: str, expanded: bool = False) -> None:
    with st.expander("How it works", expanded=expanded, icon=":material/menu_book:"):
        st.markdown(body_md)


# ---------------------------------------------------------------- charts
def style_axes(fig, ax, title: str | None = None) -> None:
    """Make a matplotlib figure match the app: ink background, hairline grid, paper text."""
    fig.patch.set_facecolor(INK)
    ax.set_facecolor(INK)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    for side, s in ax.spines.items():
        s.set_visible(side == "bottom")
        s.set_color(RULE)
    ax.grid(axis="y", color="#1E2D45", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    if title:
        ax.set_title(title, color=PAPER, loc="left", fontsize=11, fontweight="semibold", pad=12)


def style_legend(ax) -> None:
    """Legend sits above the plot area, right-aligned, so it never covers data."""
    leg = ax.legend(frameon=False, labelcolor=PAPER, fontsize=9, loc="lower right",
                    bbox_to_anchor=(1.0, 1.0), ncol=4, handlelength=1.4, columnspacing=1.2)
    if leg:
        leg.set_title(None)
