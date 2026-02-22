"""
Cosan 4Q25 Earnings Dashboard
──────────────────────────────
A control-center dashboard for evaluating Cosan's 4Q25 results against the
Capital Structure Normalization framework and the 4Q25 Earnings Watch List.

Run: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Cosan 4Q25 | Earnings Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* ── Card containers ─────────────────────────────────────────── */
  .mcard {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 18px 20px 14px;
    margin-bottom: 4px;
    position: relative;
  }
  .mcard-green  { border-left: 5px solid #16a34a; }
  .mcard-yellow { border-left: 5px solid #ca8a04; }
  .mcard-red    { border-left: 5px solid #dc2626; }
  .mcard-gray   { border-left: 5px solid #94a3b8; }

  /* ── Value display ───────────────────────────────────────────── */
  .mcard-label { font-size:0.72rem; text-transform:uppercase;
                 letter-spacing:0.07em; color:#64748b; font-weight:600; }
  .mcard-value { font-size:2.1rem; font-weight:800; color:#0f172a;
                 line-height:1.1; margin: 3px 0; }
  .mcard-baseline { font-size:0.8rem; color:#94a3b8; }

  /* ── Flag badges ─────────────────────────────────────────────── */
  .badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.04em;
  }
  .badge-green  { background:#dcfce7; color:#166534; }
  .badge-yellow { background:#fef9c3; color:#854d0e; }
  .badge-red    { background:#fee2e2; color:#991b1b; }
  .badge-gray   { background:#f1f5f9; color:#475569; }

  /* ── Source citation ─────────────────────────────────────────── */
  .src {
    display: inline-block;
    background: #eff6ff;
    color: #1d4ed8;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 0.72rem;
    font-family: monospace;
    margin-top: 6px;
  }

  /* ── Commentary block ────────────────────────────────────────── */
  .commentary {
    background: #f8fafc;
    border-left: 3px solid #cbd5e1;
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
    font-size: 0.875rem;
    line-height: 1.65;
    margin-top: 6px;
  }

  /* ── Highlighted quote (from transcript) ────────────────────── */
  .quote {
    background: #fffbeb;
    border-left: 4px solid #f59e0b;
    padding: 9px 13px;
    border-radius: 0 6px 6px 0;
    font-style: italic;
    font-size: 0.875rem;
  }

  /* ── Section headers ─────────────────────────────────────────── */
  .tier-hdr {
    font-size: 0.85rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    padding: 10px 0 8px;
    border-bottom: 2px solid #e2e8f0;
    margin-bottom: 18px;
    color: #1e293b;
  }

  /* ── Main header ─────────────────────────────────────────────── */
  .main-hdr {
    background: linear-gradient(135deg, #1e3a5f 0%, #0f4c4c 100%);
    padding: 22px 28px;
    border-radius: 12px;
    margin-bottom: 22px;
    color: white;
  }

  /* ── Checklist row ───────────────────────────────────────────── */
  .check-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 0;
    border-bottom: 1px solid #f1f5f9;
    font-size: 0.88rem;
  }

  /* ── Highlight box ───────────────────────────────────────────── */
  .hbox-green  { background:#f0fdf4; border:1px solid #bbf7d0;
                 border-radius:8px; padding:14px; }
  .hbox-red    { background:#fef2f2; border:1px solid #fecaca;
                 border-radius:8px; padding:14px; }
  .hbox-yellow { background:#fefce8; border:1px solid #fde68a;
                 border-radius:8px; padding:14px; }
  .hbox-gray   { background:#f8fafc; border:1px solid #e2e8f0;
                 border-radius:8px; padding:14px; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTS — HISTORICAL DATA  (sourced from Watch List & earnings releases)
# ══════════════════════════════════════════════════════════════════════════════

# All monetary values in R$ millions unless marked with _x (ratios)
HIST = {
    "4Q24": dict(
        holdco_net_debt=23500, holdco_gross_debt=None, dscr=1.1,
        quarterly_interest=None, cost_spread=None,
        compass_ebitda=None, rumo_ebitda=None, holdco_sga=None,
        divs_received_q=None,
    ),
    "1Q25": dict(
        holdco_net_debt=17500, holdco_gross_debt=None, dscr=1.2,
        quarterly_interest=793, cost_spread=0.91,
        compass_ebitda=None, rumo_ebitda=None, holdco_sga=None,
        divs_received_q=None,
    ),
    "2Q25": dict(
        holdco_net_debt=17500, holdco_gross_debt=None, dscr=1.2,
        quarterly_interest=580, cost_spread=0.88,
        compass_ebitda=None, rumo_ebitda=None, holdco_sga=None,
        divs_received_q=None,
    ),
    "3Q25": dict(
        holdco_net_debt=18200, holdco_gross_debt=21600, dscr=1.0,
        quarterly_interest=840, cost_spread=0.89,
        compass_ebitda=1350, rumo_ebitda=2300, holdco_sga=65,
        divs_received_q=48,
    ),
}

QUARTERS = ["4Q24", "1Q25", "2Q25", "3Q25", "4Q25"]

# ── 4Q25 targets from Watch List ──────────────────────────────────────────────
TARGETS = {
    # key: (green_threshold, red_threshold, direction, label, unit, 3Q25_baseline)
    "holdco_gross_debt":   (13000, 18000, "lower",  "HoldCo Gross Debt",          "R$mn", 21600),
    "holdco_net_debt":     (10000, 16000, "lower",  "HoldCo Net Debt",            "R$mn", 18200),
    "dscr":                (1.2,   1.0,   "higher", "Debt Service Coverage (DSCR)","x",    1.0),
    "quarterly_interest":  (600,   900,   "lower",  "Quarterly Interest Expense", "R$mn", 840),
    "cost_spread":         (0.85,  0.95,  "lower",  "CDI Spread (cost of debt)",  "%",    0.89),
    "divs_received_q":     (800,   300,   "higher", "Dividends Received (Q4)",    "R$mn", 48),
    "compass_ebitda":      (1400,  1100,  "higher", "Compass EBITDA",             "R$mn", 1350),
    "rumo_ebitda":         (2300,  2000,  "higher", "Rumo EBITDA",                "R$mn", 2300),
    "holdco_sga":          (55,    80,    "lower",  "HoldCo SG&A",               "R$mn", 65),
}

METRIC_KEYS = list(TARGETS.keys())


# ══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def get_flag(key: str, value) -> str:
    """Return 'green', 'yellow', 'red', or 'pending'."""
    if value is None:
        return "pending"
    green, red, direction, *_ = TARGETS[key]
    if direction == "lower":
        if value <= green: return "green"
        if value >= red:   return "red"
        return "yellow"
    else:
        if value >= green: return "green"
        if value <= red:   return "red"
        return "yellow"


def fmt(key: str, value) -> str:
    """Human-readable value string."""
    if value is None:
        return "—"
    _, _, _, _, unit, _ = TARGETS[key]
    if unit == "R$mn":
        return f"R${value/1000:.1f}bn" if value >= 1000 else f"R${value:.0f}mn"
    if unit == "x":
        return f"{value:.2f}x"
    if unit == "%":
        return f"CDI +{value:.2f}%"
    return str(value)


def badge_html(flag: str) -> str:
    labels = {
        "green":   ("🟢", "GREEN FLAG"),
        "yellow":  ("🟡", "WATCH"),
        "red":     ("🔴", "RED FLAG"),
        "pending": ("⚪", "AWAITING DATA"),
    }
    icon, text = labels[flag]
    return f'<span class="badge badge-{flag}">{icon} {text}</span>'


def src_html(text: str) -> str:
    return f'<span class="src">📄 {text}</span>'


def overall_health(data: dict):
    """Weighted score across all entered metrics."""
    scores = []
    for k in METRIC_KEYS:
        v = data.get(k)
        f = get_flag(k, v)
        if f == "green":   scores.append(1.0)
        elif f == "yellow": scores.append(0.5)
        elif f == "red":    scores.append(0.0)
    if not scores:
        return None, "pending"
    avg = sum(scores) / len(scores)
    if avg >= 0.7:  return avg, "green"
    if avg >= 0.35: return avg, "yellow"
    return avg, "red"


# ── Trend chart ──────────────────────────────────────────────────────────────

def trend_chart(key: str, data_4q25: dict, height: int = 190):
    """Mini trend chart with green/red target lines."""
    green, red, direction, label, unit, baseline = TARGETS[key]

    values = [HIST.get(q, {}).get(key) for q in QUARTERS[:-1]]
    values.append(data_4q25.get(key))

    xs = [q for q, v in zip(QUARTERS, values) if v is not None]
    ys = [v for v in values if v is not None]
    if not ys:
        return None

    last_flag = get_flag(key, values[-1]) if values[-1] is not None else "pending"
    pt_colors = ["#64748b"] * (len(ys) - 1) + [
        {"green": "#16a34a", "yellow": "#ca8a04", "red": "#dc2626", "pending": "#64748b"}[last_flag]
    ]

    fig = go.Figure()

    # Shaded green zone
    if direction == "lower":
        fig.add_hrect(y0=0, y1=green, fillcolor="rgba(22,163,74,0.06)", line_width=0)
    else:
        fig.add_hrect(y0=green, y1=green * 2.5, fillcolor="rgba(22,163,74,0.06)", line_width=0)

    fig.add_hline(y=green, line_dash="dot", line_color="#16a34a", line_width=1.5,
                  annotation_text="Target", annotation_position="right",
                  annotation_font_size=9, annotation_font_color="#16a34a")
    fig.add_hline(y=red, line_dash="dot", line_color="#dc2626", line_width=1.5,
                  annotation_text="Red", annotation_position="right",
                  annotation_font_size=9, annotation_font_color="#dc2626")

    fig.add_trace(go.Scatter(
        x=xs, y=ys,
        mode="lines+markers",
        line=dict(color="#3b82f6", width=2.5),
        marker=dict(size=9, color=pt_colors,
                    line=dict(width=2, color="white")),
        hovertemplate="%{x}: %{y:,.1f}<extra></extra>",
    ))

    fig.update_layout(
        height=height,
        margin=dict(l=0, r=55, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False,
                   tickfont=dict(size=10, color="#64748b")),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", zeroline=False,
                   tickfont=dict(size=10, color="#64748b")),
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# COMMENTARY  (conditional on actual value; investor-friendly explanations)
# ══════════════════════════════════════════════════════════════════════════════

def _c(text: str) -> str:
    return f'<div class="commentary">{text}</div>'


def commentary_gross_debt(v):
    B = 21600
    if v is None:
        return _c("""
<strong>Why this is the #1 metric to check first.</strong><br><br>
In October–November 2025 Cosan raised <strong>R$10.5 billion</strong> in a primary equity offering,
explicitly stating the proceeds would reduce HoldCo debt to "zero or close to zero."
The 3Q25 gross debt level was R$21.6bn.<br><br>
If management deployed all proceeds to debt retirement, gross debt should land in the
<strong>R$10–12bn range</strong>. Anything above R$18bn means the raise was used for
liquidity management rather than structural deleveraging — a significant red flag.<br><br>
<em>Where to find it: Earnings Release → Balance Sheet → "Loans and Borrowings" line;
Spreadsheet → LOANS AND BORROWINGS tab → total gross debt row</em>
""")
    chg = B - v
    pct = chg / B * 100
    flag = get_flag("holdco_gross_debt", v)
    if flag == "green":
        return _c(f"""
✅ <strong>Strong execution confirmed.</strong> Gross debt fell <strong>R${chg/1000:.1f}bn ({pct:.0f}%)</strong>
from the 3Q25 baseline of R$21.6bn.<br><br>
At ~14% CDI, retiring R${chg/1000:.1f}bn saves roughly
<strong>R${chg*0.14/4:.0f}mn per quarter</strong> in interest — money that flows back
to DSCR improvement. The thesis logic activates:<br>
<em>lower gross debt → lower quarterly interest → higher DSCR → lower refinancing anxiety → equity re-rates.</em>
""")
    elif flag == "yellow":
        remaining = 10500 - chg
        return _c(f"""
🟡 <strong>Partial progress — questions remain.</strong> R${chg/1000:.1f}bn retired so far,
but R${v/1000:.1f}bn in gross debt remains, well above the R$13bn green threshold.<br><br>
About <strong>R${max(0,remaining)/1000:.1f}bn of the R$10.5bn raise is unaccounted for</strong>.
Probe on the call: Did proceeds go to Raízen support? Is some capital held in cash pending deployment?
Are there high-cost bonds that cannot be redeemed early without penalty?
""")
    return _c(f"""
🔴 <strong>Disappointing.</strong> At R${v/1000:.1f}bn, gross debt has barely moved despite
a R$10.5bn equity raise. This is the bear case: the raise managed near-term liquidity
but didn't structurally deleverage the HoldCo.<br><br>
Critical questions: Where did the R$10.5bn go? Was it deployed to Raízen?
Are there call protections preventing debt retirement? The quarterly interest burden
will remain near the R$840mn 3Q25 peak until this is resolved.
""")


def commentary_net_debt(v):
    B = 18200
    if v is None:
        return _c("""
<strong>Net Debt = Gross Debt − Cash on Hand.</strong><br><br>
After a R$10.5bn raise, the net debt trajectory tells you two things:
(1) whether gross debt was retired, and (2) how much cash is sitting on the balance sheet.
A high cash balance with unchanged gross debt means liquidity improved but refinancing risk didn't.<br><br>
<em>Where to find it: Earnings Release → Balance Sheet; Spreadsheet → COSAN SA - IFRS tab</em>
""")
    chg = B - v
    flag = get_flag("holdco_net_debt", v)
    if flag == "green":
        return _c(f"""
✅ Net debt of <strong>R${v/1000:.1f}bn</strong> — down R${chg/1000:.1f}bn from 3Q25.
The HoldCo balance sheet is approaching territory where the debt profile looks
manageable even at elevated Selic rates. Compare to gross debt:
if gross debt fell by a similar amount, the raise genuinely retired debt;
if gross debt stayed high but cash is large, watch for future deployment.
""")
    elif flag == "yellow":
        return _c(f"""
🟡 Net debt of R${v/1000:.1f}bn — some improvement from R${B/1000:.1f}bn but not in green territory.
Check whether the gap between gross and net debt is widening
(large cash balance = raise proceeds held as cash, not yet deployed to debt retirement).
""")
    return _c(f"""
🔴 Net debt near or above the red flag level. Given the equity raise size,
this is unexpected. Check the gross debt and cash lines separately:
if cash is high but gross debt is unchanged, refinancing risk hasn't improved.
""")


def commentary_dscr(v):
    if v is None:
        return _c("""
<strong>The single most important ratio for the thesis.</strong><br><br>
DSCR = LTM Dividends Received by HoldCo ÷ LTM Interest Paid by HoldCo.<br><br>
It answers the key question: <em>"Can Cosan service its HoldCo debt purely from
the cash its subsidiaries send upstairs?"</em><br><br>
At <strong>1.0x in 3Q25</strong>, there was zero cushion — a small disruption in subsidiary
dividends and Cosan cannot cover interest from operating inflows alone.
The 4Q25 recovery thesis has two drivers:<br>
1. <strong>Seasonal dividend concentration</strong> — Q4 and Q1 are heavy distribution quarters<br>
2. <strong>Lower interest denominator</strong> — debt retirement reduces interest paid<br><br>
<em>Where to find it: Spreadsheet → DSCR tab (dedicated sheet showing the exact calculation)</em>
""")
    flag = get_flag("dscr", v)
    if flag == "green":
        return _c(f"""
✅ <strong>DSCR of {v:.2f}x — the thesis' most critical condition met.</strong><br><br>
This means HoldCo subsidiaries paid enough dividends to cover interest with a {(v-1.0)*100:.0f}% buffer.
The Q4 seasonal dividend concentration materialized, and reduced interest expense from
debt retirement is flowing through.<br><br>
A DSCR above 1.2x materially reduces the risk of emergency asset sales or
forced refinancings. This is precisely the "liquidity risk declining" condition the
re-rating framework requires — <em>equity can re-rate now, before full deleveraging is complete.</em>
""")
    elif flag == "yellow":
        return _c(f"""
🟡 DSCR of {v:.2f}x — stabilized but not recovered to the 1.2x target.
Coverage is better than the 3Q25 trough of 1.0x but still thin.
Watch whether this improves on the LTM basis as lower interest flows into
the trailing 12-month window over future quarters. Ask management for
the "normalized" DSCR assuming the capital raise was deployed for the full year.
""")
    return _c(f"""
🔴 <strong>DSCR of {v:.2f}x — at or below the 1.0x red line.</strong><br><br>
The HoldCo cannot cover its interest from subsidiary dividends alone.
Cosan is relying on balance sheet cash, asset sales, or refinancing
to meet obligations. Management owes a clear explanation:
which subsidiaries contributed, what the LTM interest trajectory is,
and what the concrete path to DSCR &gt;1.2x looks like.
""")


def commentary_quarterly_interest(v):
    B = 840
    if v is None:
        return _c("""
<strong>The direct measure of the capital raise's financial benefit each quarter.</strong><br><br>
3Q25 interest expense of R$840mn was nearly double 3Q24's R$453mn — the entire increase
driven by Selic elevation (not more debt). At ~14% CDI, retiring R$10bn of debt
saves roughly <strong>R$350mn per quarter</strong> in interest alone.<br><br>
The green flag threshold of R$600mn implies at least R$7–8bn of gross debt retirement
actually happened inside Q4. If you see R$840mn again, the proceeds weren't deployed fast enough.<br><br>
<em>Where to find it: Earnings Release → Cash Flow Statement → "Interest paid" line;
Spreadsheet → STATEMENT OF CASH FLOW tab</em>
""")
    chg = B - v
    flag = get_flag("quarterly_interest", v)
    if flag == "green":
        return _c(f"""
✅ <strong>R${v:.0f}mn quarterly interest — down R${chg:.0f}mn ({chg/B*100:.0f}%) from 3Q25's peak.</strong><br><br>
This is mechanical confirmation that debt was actually retired.
At ~14% CDI, this reduction implies roughly
<strong>R${chg*4/0.14/1000:.1f}bn of gross debt was eliminated</strong> before year-end.
The quarterly cash savings go directly to improving DSCR and free cash flow at the HoldCo.
""")
    elif flag == "yellow":
        return _c(f"""
🟡 Interest of R${v:.0f}mn — improving from R${B}mn but not yet at the R$600mn green threshold.
This is consistent with partial debt reduction (some proceeds deployed,
not the full R$10.5bn into high-cost instruments), or deployment late in Q4.
The trend direction matters: watch whether 1Q26 shows further step-down.
""")
    return _c(f"""
🔴 Interest expense near the 3Q25 peak despite the equity raise.
Possible explanations: deployment happened very late in December (limited quarterly impact),
new debt was issued alongside repayments (refinancing, not deleveraging),
or raise proceeds went to Raízen rather than HoldCo debt instruments.
""")


def commentary_cost_spread(v):
    if v is None:
        return _c("""
<strong>The CDI spread measures the premium Cosan pays over the benchmark rate.</strong><br><br>
This has been gradually improving through refinancing: CDI+0.91% (1Q25) → +0.88% (2Q25)
→ +0.89% (3Q25). But spread improvement alone cannot offset Selic elevation —
the absolute interest rate = Selic + Spread, and Selic dominates.<br><br>
This is a <em>secondary</em> metric. A CDI spread improvement validates refinancing execution
but doesn't materially change the thesis. What matters more is reducing the
total debt stock (the base on which this spread applies).<br><br>
<em>Where to find it: Spreadsheet → LOANS AND BORROWINGS tab → weighted average cost column</em>
""")
    flag = get_flag("cost_spread", v)
    if flag == "green":
        return _c(f"""
✅ CDI spread of +{v:.2f}% — the best in the series, confirming continued refinancing execution.
Management is replacing older, higher-spread instruments with cheaper debentures.
While absolute interest cost remains elevated due to Selic, Cosan controls its spread component.
""")
    return _c(f"""
CDI spread of +{v:.2f}% — within the recent CDI+0.88–0.91% range.
Spread improvement has been gradual and is not the primary thesis lever.
Focus more on the gross debt reduction and its impact on total interest expense.
""")


def commentary_divs_q(v):
    B = 48
    if v is None:
        return _c("""
<strong>Dividends received by HoldCo is the numerator of the DSCR.</strong><br><br>
In 3Q25, only <strong>R$48mn</strong> was received — nearly zero.
Management explicitly flagged Q4 and Q1 as the seasonal concentration quarters for distributions.<br><br>
Key contributors to watch:<br>
• <strong>Compass</strong> — most reliable; pays above the 50% payout ratio<br>
• <strong>Rumo</strong> — paid R$456mn in 2Q25; Q4 is Rumo's strongest quarter seasonally<br>
• <strong>Raízen</strong> — essentially R$0 since 1Q24 (only R$46mn total); the blocked channel<br><br>
<em>Where to find it: Spreadsheet → DIVIDENDS AND INTEREST tab; look at each sub's Q4 row</em>
""")
    flag = get_flag("divs_received_q", v)
    if flag == "green":
        return _c(f"""
✅ R${v:.0f}mn in Q4 dividends — the seasonal concentration delivered.
Check the sub-breakdown: which subsidiaries paid and how much.
Any Raízen contribution — even R$200mn — would be the first meaningful distribution
since early 2024 and signals capital structure normalization at the subsidiary level.
Strong dividend receipt directly lifts the DSCR numerator.
""")
    elif flag == "yellow":
        return _c(f"""
🟡 R${v:.0f}mn — improved from 3Q25's R${B}mn but below the R$800mn green threshold.
Partial seasonal concentration. Check which subs paid: Compass alone or Rumo as well?
The DSCR improvement from this quarter flows into the LTM calculation gradually.
""")
    return _c(f"""
🔴 Only R${v:.0f}mn in dividends — disappointing for a quarter management flagged as seasonally strong.
If even Q4 can only produce R${v:.0f}mn, the dividend drought is structural, not seasonal.
Check whether Compass paid (it should have) and whether Rumo's strong Q4 translated into a distribution.
Zero from Raízen continues to block a significant potential cash channel to the HoldCo.
""")


def commentary_compass_ebitda(v):
    B = 1350
    if v is None:
        return _c("""
<strong>Compass is the HoldCo's most reliable and predictable cash generator.</strong><br><br>
It operates regulated gas distribution (Comgás) plus the newer <strong>Edge strategy</strong>
(LNG arbitrage and energy trading). EBITDA grew 6–45% YoY across 1Q–3Q25.
Management described it as "resilient to the cycle" and "naturally tends to pay out good dividends."<br><br>
Compass paying above its 50% payout ratio is one of the most repeatable thesis assumptions.
Watch Edge margins specifically — they're the new variable-income component.<br><br>
<em>Where to find it: Spreadsheet → COMPASS tab; also COMGÁS sub-tab in 3Q25 version</em>
""")
    chg_pct = (v - B) / B * 100
    flag = get_flag("compass_ebitda", v)
    if flag == "green":
        return _c(f"""
✅ Compass EBITDA of R${v/1000:.2f}bn — {abs(chg_pct):.0f}% {'above' if chg_pct > 0 else 'below'} 3Q25.
The steady-state growth story continues. Strong Compass EBITDA directly supports a healthy Q4 dividend.
Look at the Edge (LNG) contribution breakdown to understand how much of EBITDA is variable vs. regulated.
""")
    return _c(f"""
Compass EBITDA of R${v/1000:.2f}bn — softer than expected. If Edge LNG margins compressed
due to global LNG price movements, that's a market-driven headwind rather than a structural issue.
The regulated Comgás piped-gas business should remain stable regardless.
""")


def commentary_rumo_ebitda(v):
    B = 2300
    if v is None:
        return _c("""
<strong>Rumo is Cosan's largest subsidiary by EBITDA and Q4 is seasonally its strongest quarter.</strong><br><br>
Southern Hemisphere grain harvest drives rail freight throughput in Q4.
EBITDA was R$2.3bn in 3Q25 (+4% YoY). Rumo also paid a R$456mn dividend in 2Q25,
and a Q4 repeat would be meaningful for HoldCo DSCR.<br><br>
Key operational metrics: RTK (revenue tonne-kilometre) volumes and tariff realisation.<br><br>
<em>Where to find it: Spreadsheet → RUMO tab</em>
""")
    chg_pct = (v - B) / B * 100
    flag = get_flag("rumo_ebitda", v)
    if flag == "green":
        return _c(f"""
✅ Rumo Q4 EBITDA of R${v/1000:.2f}bn — Q4 seasonality delivered.
A strong Rumo quarter supports another dividend payment.
After paying R$456mn in 2Q25, any Q4 distribution adds directly to HoldCo DSCR.
""")
    return _c(f"""
🟡/🔴 Rumo EBITDA of R${v/1000:.2f}bn is below expectations for a seasonally-strong quarter.
Check RTK volume data — if volumes fell short of plan, watch for tariff revision commentary.
If pricing is the driver, check whether Rumo's contract structure is protecting realised rates.
""")


def commentary_sga(v):
    B = 65
    if v is None:
        return _c("""
<strong>HoldCo SG&A measures management's cost discipline at the holding company level.</strong><br><br>
This has been one of the clearest execution wins across 2025:
R$114mn (3Q24) → R$65mn (3Q25), a 43% YoY reduction. Management targeted R$30mn in annual
savings through headcount reduction, ADR simplification, and office consolidation.<br><br>
This isn't the primary thesis driver, but it validates management credibility
on delivering what they promise. Also watch for any CFO transition costs
(Rodrigo Araújo departing, Bergman replacing).<br><br>
<em>Where to find it: Spreadsheet → CORPORATE tab → SG&A line</em>
""")
    chg_pct = (B - v) / B * 100
    flag = get_flag("holdco_sga", v)
    if flag == "green":
        return _c(f"""
✅ HoldCo SG&A of R${v:.0f}mn — {chg_pct:.0f}% below 3Q25.
An annualised run-rate below R$250mn confirms the structural savings management targeted.
Cost reduction program is on track and executing as promised.
""")
    return _c(f"""
HoldCo SG&A of R${v:.0f}mn — above the R$55mn green threshold.
Check for one-time items (restructuring charges, CFO transition costs, legal/ADR fees).
If it's recurring cost creep rather than one-time, the reduction program has stalled.
""")


COMMENTARY_FNS = {
    "holdco_gross_debt":  commentary_gross_debt,
    "holdco_net_debt":    commentary_net_debt,
    "dscr":               commentary_dscr,
    "quarterly_interest": commentary_quarterly_interest,
    "cost_spread":        commentary_cost_spread,
    "divs_received_q":    commentary_divs_q,
    "compass_ebitda":     commentary_compass_ebitda,
    "rumo_ebitda":        commentary_rumo_ebitda,
    "holdco_sga":         commentary_sga,
}


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════

_SS_DEFAULTS = {
    **{k: None for k in METRIC_KEYS},
    "raizen_announced":  False,
    "raizen_details":    "",
    "notable_notes":     "",
    "transcript_text":   "",
    **{f"call_q{i}": "" for i in range(1, 7)},
}

for k, v in _SS_DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — DATA ENTRY
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 📥 Enter 4Q25 Data")
    st.caption(
        "Enter the numbers you find in the 4Q25 Earnings Release and Spreadsheet. "
        "Leave a field at **0** (or unchecked) if data isn't available yet — "
        "the dashboard will show ⚪ Awaiting Data for that metric."
    )

    # ── Document upload (reference / optional extraction) ─────────────────
    with st.expander("📂 Upload 4Q25 Documents", expanded=False):
        st.info(
            "Upload files for reference. Spreadsheet upload will preview the DSCR and "
            "DIVIDENDS tabs so you can read off the numbers."
        )
        uploaded_xls = st.file_uploader(
            "Spreadsheet (XLSX / XLSM)", type=["xlsx", "xlsm"], key="up_xls"
        )
        uploaded_pdf = st.file_uploader(
            "Earnings Release (PDF)", type=["pdf"], key="up_pdf"
        )
        uploaded_tx = st.file_uploader(
            "Transcript (PDF)", type=["pdf"], key="up_tx"
        )

        if uploaded_xls is not None:
            try:
                xl = pd.ExcelFile(uploaded_xls)
                st.success(f"✅ Spreadsheet loaded — {len(xl.sheet_names)} sheets")
                preview_tabs = [s for s in xl.sheet_names if any(
                    kw in s.upper() for kw in ["DSCR", "DIVIDEND", "CORPORATE", "LOANS"]
                )]
                for tab in preview_tabs[:4]:
                    with st.expander(f"Preview: {tab}"):
                        try:
                            df_p = xl.parse(tab, header=None)
                            st.dataframe(df_p.head(30), use_container_width=True)
                        except Exception:
                            st.warning("Could not preview this tab.")
            except Exception as e:
                st.error(f"Could not read file: {e}")

        if uploaded_tx is not None:
            try:
                import pdfplumber
                with pdfplumber.open(uploaded_tx) as pdf:
                    text = "\n".join(p.extract_text() or "" for p in pdf.pages[:40])
                    st.session_state["transcript_text"] = text
                    st.success(f"✅ Transcript parsed ({len(text):,} chars)")
            except ImportError:
                try:
                    import pypdf
                    reader = pypdf.PdfReader(uploaded_tx)
                    text = "\n".join(p.extract_text() or "" for p in reader.pages[:40])
                    st.session_state["transcript_text"] = text
                    st.success(f"✅ Transcript parsed ({len(text):,} chars)")
                except ImportError:
                    st.warning("Install `pdfplumber` or `pypdf` to enable transcript parsing.")

    st.divider()

    # ── Numeric input helper ──────────────────────────────────────────────
    def _num(label: str, key: str, help_: str = "", step: float = 100.0, fmt: str = "%.0f"):
        enabled = st.checkbox(f"Enter **{label}**", value=(st.session_state[key] is not None),
                              key=f"chk_{key}")
        if enabled:
            cur = st.session_state[key]
            val = st.number_input(
                label, min_value=0.01,
                value=float(cur) if cur is not None else step,
                step=step, help=help_, format=fmt,
                key=f"num_{key}", label_visibility="collapsed",
            )
            st.session_state[key] = val
        else:
            st.session_state[key] = None

    # ── HoldCo Financials ─────────────────────────────────────────────────
    st.markdown("### 🏦 HoldCo Financials")
    _num("Gross Debt (R$mn)", "holdco_gross_debt",
         "3Q25 baseline: R$21,600mn. Should drop materially after R$10.5bn raise.")
    _num("Net Debt (R$mn)", "holdco_net_debt",
         "3Q25 baseline: R$18,200mn. Net = Gross Debt − Cash.")
    _num("Quarterly Interest Expense (R$mn)", "quarterly_interest",
         "3Q25: R$840mn (peak). Green flag: <R$600mn.")
    _num("CDI Spread (%)", "cost_spread",
         "3Q25: 0.89. Enter as decimal, e.g. 0.88 for CDI+0.88%.", step=0.01, fmt="%.2f")
    _num("DSCR", "dscr",
         "3Q25: 1.0x. Dividends Received LTM ÷ Interest Paid LTM. Green: ≥1.2x",
         step=0.01, fmt="%.2f")
    _num("Q4 Dividends Received (R$mn)", "divs_received_q",
         "3Q25: R$48mn. Q4 is seasonally strong — expect Compass + Rumo contributions.")

    st.divider()
    st.markdown("### 🏭 Subsidiaries")
    _num("Compass EBITDA (R$mn)", "compass_ebitda", "3Q25: R$1,350mn")
    _num("Rumo EBITDA (R$mn)", "rumo_ebitda", "3Q25: R$2,300mn")
    _num("HoldCo SG&A (R$mn)", "holdco_sga", "3Q25: R$65mn")

    st.divider()
    st.markdown("### 🔑 Qualitative")
    st.session_state["raizen_announced"] = st.checkbox(
        "Raízen capital structure resolution announced",
        value=st.session_state["raizen_announced"],
    )
    if st.session_state["raizen_announced"]:
        st.session_state["raizen_details"] = st.text_area(
            "What was announced?",
            value=st.session_state["raizen_details"],
            height=80, key="ta_raizen",
        )

    st.divider()
    st.caption("Monetary values in R$ millions. Uncheck a field to mark it as awaiting data.")


# ══════════════════════════════════════════════════════════════════════════════
# ASSEMBLE 4Q25 DATA
# ══════════════════════════════════════════════════════════════════════════════

d4 = {k: st.session_state[k] for k in METRIC_KEYS}
fields_in = sum(1 for v in d4.values() if v is not None)
health_score, health_flag = overall_health(d4)

H_COLOR = {"green": "#16a34a", "yellow": "#ca8a04",
           "red": "#dc2626", "pending": "#94a3b8"}[health_flag]
H_LABEL = {
    "green":   "THESIS TRACKING POSITIVELY",
    "yellow":  "MIXED SIGNALS — MONITOR CLOSELY",
    "red":     "THESIS UNDER PRESSURE",
    "pending": f"AWAITING DATA — {fields_in} / {len(METRIC_KEYS)} METRICS ENTERED",
}[health_flag]


# ══════════════════════════════════════════════════════════════════════════════
# MAIN HEADER
# ══════════════════════════════════════════════════════════════════════════════

filled_pct = int(fields_in / len(METRIC_KEYS) * 100)

st.markdown(f"""
<div class="main-hdr">
  <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px">
    <div>
      <div style="font-size:0.75rem; opacity:0.65; text-transform:uppercase; letter-spacing:0.1em">
        Brazil Equities · Capital Structure Normalization Thesis
      </div>
      <div style="font-size:1.7rem; font-weight:800; margin-top:5px">
        Cosan S.A. — 4Q25 Earnings Dashboard
      </div>
      <div style="font-size:0.85rem; opacity:0.75; margin-top:6px">
        R$10.5bn equity raise deployed Oct–Nov 2025 ·
        Evaluating against the 4Q25 Earnings Watch List
      </div>
    </div>
    <div style="text-align:center; background:rgba(255,255,255,0.13);
                padding:16px 24px; border-radius:10px; min-width:220px">
      <div style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.08em; opacity:0.8">
        Thesis Health
      </div>
      <div style="font-size:1.15rem; font-weight:800; color:{H_COLOR}; margin:6px 0">
        {H_LABEL}
      </div>
      <div style="background:rgba(255,255,255,0.15); border-radius:4px; height:6px; overflow:hidden; margin-top:4px">
        <div style="width:{filled_pct}%; background:{H_COLOR}; height:100%;
                    border-radius:4px; transition:width 0.4s"></div>
      </div>
      <div style="font-size:0.72rem; opacity:0.7; margin-top:4px">
        {fields_in} of {len(METRIC_KEYS)} metrics entered
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── How-to guide ──────────────────────────────────────────────────────────────
with st.expander("ℹ️ How to use this dashboard", expanded=(fields_in == 0)):
    st.markdown("""
**This dashboard is your earnings control center.** Here's how it works:

**Step 1 — Get the documents**
Download from Cosan's investor relations site (ri.cosan.com.br):
- **Earnings Release PDF** — the main quarterly results document (Portuguese/English)
- **Spreadsheets per Segment** — the detailed Excel file Cosan publishes alongside results
- **Teleconference Transcript** — the Q&A call transcript

**Step 2 — Enter the numbers** (sidebar on the left)
For each metric, check the box and type in the value.
The source notes under each chart tell you *exactly which tab and row* to look at.

**Step 3 — Read the dashboard**
- 🟢 **GREEN FLAG** = result beat the thesis target — positive signal
- 🟡 **WATCH** = in range but not a clean win — monitor
- 🔴 **RED FLAG** = result missed the target — concern for thesis
- ⚪ **AWAITING DATA** = you haven't entered this number yet

**Step 4 — Track the Q&A call**
Expand the "Management Call Questions" section and note what management says.
If you uploaded the transcript, the dashboard will search it for relevant passages automatically.

**The framework in one sentence:**
*Cosan equity re-rates when cash interest pressure declines, liquidity risk falls,
and refinancing anxiety dissipates — not when deleveraging is complete.*
""")

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# SCORECARD — AT A GLANCE
# ══════════════════════════════════════════════════════════════════════════════

with st.expander("📋 Full 4Q25 Scorecard — All Metrics at a Glance", expanded=True):
    rows = []
    meta = [
        ("holdco_gross_debt",  "HoldCo Gross Debt",          "R$21.6bn", "< R$13bn",    "> R$18bn"),
        ("holdco_net_debt",    "HoldCo Net Debt",            "R$18.2bn", "< R$10bn",    "> R$16bn"),
        ("dscr",               "DSCR",                       "1.0x",     "≥ 1.2x",      "< 1.0x"),
        ("quarterly_interest", "Quarterly Interest Expense", "R$840mn",  "< R$600mn",   "> R$900mn"),
        ("cost_spread",        "Cost of Debt (CDI+)",        "CDI+0.89%","CDI+0.85%",   "CDI+0.95%+"),
        ("divs_received_q",    "Dividends Received (Q4)",    "R$48mn",   "> R$800mn",   "< R$300mn"),
        ("compass_ebitda",     "Compass EBITDA",             "R$1.35bn", "> R$1.4bn",   "< R$1.1bn"),
        ("rumo_ebitda",        "Rumo EBITDA",                "R$2.3bn",  "> R$2.3bn",   "< R$2.0bn"),
        ("holdco_sga",         "HoldCo SG&A",                "R$65mn",   "< R$55mn",    "> R$80mn"),
    ]
    FLAG_ICONS = {
        "green": "🟢 GREEN FLAG", "yellow": "🟡 WATCH",
        "red": "🔴 RED FLAG", "pending": "⚪ Pending",
    }
    for key, label, baseline, green_flag, red_flag in meta:
        val = d4.get(key)
        rows.append({
            "Metric": label,
            "3Q25 Baseline": baseline,
            "Green Flag Target": green_flag,
            "Red Flag Trigger": red_flag,
            "4Q25 Actual": fmt(key, val),
            "Status": FLAG_ICONS[get_flag(key, val)],
        })
    raiz_status = "🟢 Announced" if st.session_state["raizen_announced"] else "⚪ Pending"
    rows.append({
        "Metric": "Raízen Capital Structure",
        "3Q25 Baseline": "No announcement",
        "Green Flag Target": "Definitive announcement",
        "Red Flag Trigger": "Further delays",
        "4Q25 Actual": st.session_state.get("raizen_details", "—") or "Not announced",
        "Status": raiz_status,
    })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# METRIC CARD RENDERER
# ══════════════════════════════════════════════════════════════════════════════

def metric_card(col, key: str, source: str, extra_html: str = ""):
    green, red, direction, label, unit, baseline = TARGETS[key]
    val = d4.get(key)
    flag = get_flag(key, val)
    chart_fig = trend_chart(key, d4)

    with col:
        st.markdown(f"""
<div class="mcard mcard-{flag}">
  <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px">
    <div>
      <div class="mcard-label">{label}</div>
      <div class="mcard-value">{fmt(key, val)}</div>
      <div class="mcard-baseline">3Q25 baseline: {fmt(key, baseline)}</div>
    </div>
    <div style="padding-top:2px">{badge_html(flag)}</div>
  </div>
  <div style="margin-top:8px">{src_html(source)}</div>
  {extra_html}
</div>
""", unsafe_allow_html=True)

        if chart_fig:
            st.plotly_chart(chart_fig, use_container_width=True,
                            config={"displayModeBar": False})

        with st.expander("Commentary & Context", expanded=(val is not None)):
            st.markdown(COMMENTARY_FNS[key](val), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TIER 1 — NON-NEGOTIABLES
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">🔴 TIER 1 — THE NON-NEGOTIABLES
  <span style="font-weight:400; text-transform:none; font-size:0.85rem; color:#64748b; margin-left:8px">
    Make-or-break for the thesis
  </span>
</div>""", unsafe_allow_html=True)

c1a, c1b = st.columns(2)
metric_card(c1a, "holdco_gross_debt",
            "LOANS AND BORROWINGS tab · Balance Sheet")
metric_card(c1b, "holdco_net_debt",
            "COSAN SA - IFRS tab · Balance Sheet")

c2a, c2b, c2c = st.columns(3)
metric_card(c2a, "dscr",
            "DSCR tab (dedicated sheet)")
metric_card(c2b, "quarterly_interest",
            "STATEMENT OF CASH FLOW tab")
metric_card(c2c, "cost_spread",
            "LOANS AND BORROWINGS tab · Weighted avg cost")

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# TIER 2 — CRITICAL MONITORS
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">🟡 TIER 2 — CRITICAL MONITORS
  <span style="font-weight:400; text-transform:none; font-size:0.85rem; color:#64748b; margin-left:8px">
    Thesis enablers
  </span>
</div>""", unsafe_allow_html=True)

c3a, c3b, c3c = st.columns(3)

# Raízen — qualitative
raiz_flag = "green" if st.session_state["raizen_announced"] else "pending"
with c3a:
    raiz_detail_html = ""
    if st.session_state["raizen_announced"] and st.session_state["raizen_details"]:
        raiz_detail_html = f"""
<div style="margin-top:8px; background:#f0fdf4; border-radius:6px;
            padding:8px 12px; font-size:0.85rem; color:#166534;">
  {st.session_state["raizen_details"]}
</div>"""
    announced_text = "✅ ANNOUNCED" if st.session_state["raizen_announced"] else "⏳ NO ANNOUNCEMENT YET"
    st.markdown(f"""
<div class="mcard mcard-{'green' if st.session_state['raizen_announced'] else 'gray'}">
  <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px">
    <div>
      <div class="mcard-label">Raízen Capital Structure</div>
      <div style="font-size:1.15rem; font-weight:800; color:#0f172a; margin:4px 0">
        {announced_text}
      </div>
      <div class="mcard-baseline">Mgmt said "6 months urgency" on 3Q25 call</div>
    </div>
    <div style="padding-top:2px">{badge_html(raiz_flag)}</div>
  </div>
  <div style="margin-top:8px">{src_html("Earnings Release · Raízen segment section")}</div>
  {raiz_detail_html}
</div>
""", unsafe_allow_html=True)
    with st.expander("Commentary & Context", expanded=True):
        if st.session_state["raizen_announced"]:
            st.markdown(f"""
<div class="commentary">
✅ <strong>Raízen resolution — a step-change for the thesis.</strong><br><br>
Raízen paid essentially <strong>R$0 in dividends to Cosan since 1Q24</strong>
(only R$46mn total vs R$794mn the prior year). The blocked Raízen dividend channel
has been the single biggest gap in DSCR numerator recovery.<br><br>
Any normalization of Raízen distributions adds directly to HoldCo cash inflows.
Even R$200–400mn per quarter from Raízen would lift DSCR by 0.1–0.2x on an LTM basis.<br><br>
Details entered: <em>{st.session_state.get("raizen_details") or "see announcement"}</em>
</div>
""", unsafe_allow_html=True)
        else:
            st.markdown("""
<div class="commentary">
⏳ <strong>Still waiting — and the clock is ticking.</strong><br><br>
Management used the word "urgency" in the 3Q25 call and framed resolution
as "six months rather than two years" — placing the deadline squarely around this earnings release.<br><br>
<strong>What the resolution must be:</strong> one of (1) strategic partner taking a stake in Raízen,
(2) asset divestment (energy assets, crushing capacity),
or (3) a capital raise at the Raízen subsidiary level.<br><br>
<strong>Why it matters so much:</strong> Until Raízen's leverage is fixed, the subsidiary
cannot upstream dividends to Cosan. Cosan is currently running the HoldCo almost
entirely on Compass + Rumo distributions. Raízen unlocks a third major income channel.<br><br>
<strong>What to listen for on the call:</strong> Any update on Shell discussions,
asset sale process, or concrete timeline. Even a "term sheet being negotiated"
changes the market narrative significantly.
</div>
""", unsafe_allow_html=True)

metric_card(c3b, "divs_received_q",
            "DIVIDENDS AND INTEREST tab · Q4 row")
metric_card(c3c, "holdco_sga",
            "CORPORATE tab · SG&A line")

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# TIER 3 — SUBSIDIARY SCORECARD
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">🟢 TIER 3 — SUBSIDIARY OPERATING SCORECARD
  <span style="font-weight:400; text-transform:none; font-size:0.85rem; color:#64748b; margin-left:8px">
    Dividend capacity to HoldCo — secondary thesis drivers
  </span>
</div>""", unsafe_allow_html=True)

c4a, c4b, c4c = st.columns(3)
metric_card(c4a, "compass_ebitda", "COMPASS tab · EBITDA line")
metric_card(c4b, "rumo_ebitda",    "RUMO tab · EBITDA line")

with c4c:
    st.markdown("""
<div class="mcard mcard-gray">
  <div class="mcard-label">Moove &amp; Radar</div>
  <div style="font-size:1.05rem; font-weight:700; color:#0f172a; margin:5px 0">
    Recovery + Optionality
  </div>
  <div class="mcard-baseline">Secondary monitors — watch for surprises</div>
  <div style="margin-top:8px">{}</div>
</div>
""".format(src_html("MOOVE + RADAR tabs · Segment sections")), unsafe_allow_html=True)

    with st.expander("Moove — Fire Recovery Status"):
        st.markdown("""
<div class="commentary">
<strong>Recovering from the February 2025 Ilha do Governador refinery fire.</strong><br><br>
• R$500mn in insurance proceeds received by October 2025<br>
• EBITDA down 7% YoY in 3Q25 — but volumes grew 13% QoQ, showing operational recovery<br>
• 2Q25 margin of 22.5% was inflated by insurance; the real recovery shows in 4Q25<br><br>
<strong>4Q25 watch:</strong> EBITDA margin recovering toward pre-fire ~14%.
Any margin above 16% on strong volumes signals full operational normalisation.<br><br>
<em>Source: Spreadsheet → MOOVE tab; Earnings Release → Moove segment</em>
</div>
""", unsafe_allow_html=True)

    with st.expander("Radar — Asset Monetization Optionality"):
        st.markdown("""
<div class="commentary">
<strong>Radar (farmland) is the HoldCo's hidden deleveraging accelerant.</strong><br><br>
• Modest recurring earnings: R$106mn EBITDA in 3Q25<br>
• Management flagged Radar as the primary asset monetization candidate —
  "selling a more considerable share of Cosan's stake at the portfolio level"<br>
• A portfolio-level Radar sale or partnership would bring in a significant lump sum
  that could accelerate HoldCo deleveraging beyond what the equity raise already did<br><br>
<strong>4Q25 watch:</strong> Any announcement of a Radar portfolio transaction.
This is not consensus expectation — it would be a positive surprise.
Listen for language like "discussions with potential partners" or "process launched."<br><br>
<em>Source: Spreadsheet → RADAR tab; Earnings Release → Radar segment</em>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# MACRO OVERLAY
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">🌐 MACRO OVERLAY — The Selic Wildcard</div>""",
            unsafe_allow_html=True)

cm1, cm2, cm3 = st.columns(3)

with cm1:
    st.markdown("**🇧🇷 Selic Rate Sensitivity**")
    selic = st.number_input(
        "Current Selic (%)", min_value=5.0, max_value=30.0,
        value=14.75, step=0.25, format="%.2f", key="selic_input",
    )
    gd_now = d4.get("holdco_gross_debt") or 21600
    q_cost = gd_now * (selic / 100) / 4
    per_100bp = gd_now * 0.01 / 4
    st.markdown(f"""
<div class="hbox-gray" style="margin-top:8px">
  At <strong>{selic}% Selic</strong> on R${gd_now/1000:.1f}bn gross debt:<br>
  ≈ <strong>R${q_cost:.0f}mn/quarter</strong> in cash interest<br>
  Every 100bps = <strong>±R${per_100bp:.0f}mn/quarter</strong><br><br>
  <em>Cosan is effectively long a Brazil rate-cut story.
  Each 100bps Selic cut saves ~R${per_100bp:.0f}mn quarterly.</em>
</div>
""", unsafe_allow_html=True)

with cm2:
    st.markdown("**💱 BRL/USD Impact on Perpetual Bonds**")
    st.markdown("""
<div class="commentary">
Cosan has <strong>USD-denominated perpetual bonds</strong>.
BRL depreciation inflates the R$-equivalent mark-to-market cost of these instruments —
it increases the nominal debt figure in BRL reporting even without any new borrowing.<br><br>
3Q25 saw Real depreciation that pushed the USD bond mark higher.
Watch for Q4 BRL movement commentary and any updates on hedging strategy.<br><br>
<em>Source: Earnings Release → Notes on Financial Instruments / Derivatives</em>
</div>
""", unsafe_allow_html=True)

with cm3:
    st.markdown("**📈 Credit Market Access**")
    st.markdown("""
<div class="commentary">
Cosan has been accessing the Brazilian debenture market at <strong>CDI+0.88–0.91%</strong>
through 2025 — a signal that even at elevated leverage, the market trusts Cosan's credit.<br><br>
<strong>4Q25 watch:</strong><br>
• Any new debenture issuances? At what spread?<br>
• Continued access at CDI+&lt;0.90% validates confidence<br>
• Any acceleration in spread — CDI+0.95%+ — signals credit deterioration<br><br>
<em>Source: Spreadsheet → LOANS AND BORROWINGS tab → new issuances</em>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# MANAGEMENT Q&A TRACKER
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">❓ MANAGEMENT CALL — Key Questions Tracker</div>""",
            unsafe_allow_html=True)
st.caption(
    "These are the six questions from the Watch List. Note management's answers "
    "or key quotes here. If you uploaded the transcript, the dashboard will surface "
    "relevant passages automatically."
)

CALL_QS = [
    ("Q1 — Debt Deployment",
     "How much of the R$10.5bn in equity raise proceeds has been deployed to retire "
     "HoldCo debt as of December 31? Which specific instruments were redeemed?",
     ["proceeds", "deployed", "redeem", "retire", "instrument", "billion"],
     "call_q1"),
    ("Q2 — DSCR Trajectory",
     "The coverage ratio hit 1.0x in 3Q25. What's the normalized DSCR post-capital raise, "
     "and how should we think about the trajectory into FY26?",
     ["dscr", "coverage", "ratio", "normalized", "trajectory", "2026"],
     "call_q2"),
    ("Q3 — Raízen Timeline",
     "You indicated 'six months' urgency on a Raízen capital structure solution in the 3Q25 call. "
     "Where do those discussions stand, and should we expect an announcement concurrent with "
     "or shortly after 4Q25 results?",
     ["raízen", "raizen", "shell", "urgency", "months", "partner", "capital structure"],
     "call_q3"),
    ("Q4 — Compass Payout Policy",
     "Compass has been your most reliable cash generator. Is the 50% payout ratio a floor or "
     "a ceiling going into 2026, and does the Edge strategy change the distribution policy conversation?",
     ["compass", "payout", "dividend", "50%", "edge", "distribution"],
     "call_q4"),
    ("Q5 — Selic Sensitivity",
     "With Selic at current levels, what is the quarterly interest burden sensitivity to a 100bps move? "
     "And what is your fixed vs. floating debt mix post-raise?",
     ["selic", "interest", "sensitivity", "100bps", "floating", "fixed", "rate"],
     "call_q5"),
    ("Q6 — Radar Monetization",
     "You've described Radar as a monetization candidate at the portfolio level. "
     "Is a sale of a meaningful stake in Radar's partnership actively being marketed?",
     ["radar", "monetize", "farm", "stake", "portfolio", "sale"],
     "call_q6"),
]

tx = st.session_state.get("transcript_text", "")

for q_title, q_text, keywords, q_key in CALL_QS:
    with st.expander(q_title):
        st.markdown(f'<div class="quote">{q_text}</div>', unsafe_allow_html=True)
        st.markdown("")
        st.session_state[q_key] = st.text_area(
            "Management's response / key quotes from transcript:",
            value=st.session_state.get(q_key, ""),
            height=90, key=f"ta_{q_key}",
        )
        # Transcript search
        if len(tx) > 200:
            passages = []
            lines = tx.split("\n")
            for i, line in enumerate(lines):
                line_l = line.lower()
                if any(kw.lower() in line_l for kw in keywords) and len(line.strip()) > 40:
                    passage = " ".join(lines[max(0, i-1): min(len(lines), i+4)]).strip()
                    if passage and passage not in passages:
                        passages.append(passage)
                    if len(passages) >= 3:
                        break
            if passages:
                st.markdown("**🔍 Relevant passages found in transcript:**")
                for p in passages:
                    st.markdown(f'<div class="quote">{p}</div>', unsafe_allow_html=True)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# NOTABLE OBSERVATIONS + BOTTOM LINE CHECKLIST
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""<div class="tier-hdr">📌 NOTABLE OBSERVATIONS & BOTTOM LINE</div>""",
            unsafe_allow_html=True)

col_obs, col_chk = st.columns([3, 2])

with col_obs:
    st.markdown("**Auto-generated observations** (updates as you enter data):")

    obs = []

    # Capital raise deployment
    gd = d4.get("holdco_gross_debt")
    if gd is not None:
        deployed = 21600 - gd
        remaining = 10500 - deployed
        if deployed >= 8000:
            obs.append(("green", f"**Capital raise deployed aggressively:** R${deployed/1000:.1f}bn of "
                                  f"debt retired from the 3Q25 baseline. If raise was R$10.5bn, "
                                  f"~R${max(0,remaining)/1000:.1f}bn is either held in cash or unaccounted for."))
        elif deployed > 0:
            obs.append(("yellow", f"**Partial capital raise deployment:** R${deployed/1000:.1f}bn retired. "
                                    f"R${max(0,remaining)/1000:.1f}bn of the raise hasn't reduced gross debt. "
                                    f"Probe where it went on the call."))
        else:
            obs.append(("red", "**Gross debt unchanged or higher despite R$10.5bn raise.** This is the "
                                "bear case — proceeds managed liquidity without structurally deleveraging."))

    # Implied cash
    nd = d4.get("holdco_net_debt")
    if gd is not None and nd is not None:
        cash = gd - nd
        obs.append(("gray" if cash >= 2000 else "yellow",
                    f"**Implied cash balance:** R${cash/1000:.1f}bn "
                    f"(Gross Debt R${gd/1000:.1f}bn − Net Debt R${nd/1000:.1f}bn). "
                    f"{'Healthy liquidity buffer.' if cash >= 2000 else 'Low cash — watch near-term liquidity.'}"))

    # DSCR
    dscr_v = d4.get("dscr")
    if dscr_v is not None:
        if dscr_v >= 1.2:
            obs.append(("green", f"**DSCR recovered to {dscr_v:.2f}x** — above the 1.2x threshold. "
                                  "Seasonal Q4 dividends and reduced interest expense both working as projected."))
        elif dscr_v < 1.0:
            obs.append(("red", f"**DSCR at {dscr_v:.2f}x** — below 1.0x. HoldCo cannot cover "
                                "interest from subsidiary dividends alone. Most critical concern."))

    # Interest step-down
    qi = d4.get("quarterly_interest")
    if qi is not None:
        if qi < 600:
            debt_impl = (840 - qi) * 4 / 0.14 / 1000
            obs.append(("green", f"**Interest step-down confirmed:** R${qi:.0f}mn vs R$840mn in 3Q25. "
                                   f"Implies ~R${debt_impl:.1f}bn of high-cost debt was retired."))
        elif qi >= 800:
            obs.append(("red", f"**Interest expense still elevated at R${qi:.0f}mn** — near the 3Q25 peak. "
                                "Capital raise proceeds weren't deployed fast enough into high-cost debt."))

    # Raízen
    if not st.session_state["raizen_announced"]:
        obs.append(("yellow", "**Raízen still unresolved.** Management's 6-month urgency window from "
                               "the 3Q25 call expires now. Continued silence is a thesis headwind and "
                               "keeps the dividend channel to Cosan blocked."))
    else:
        obs.append(("green", "**Raízen resolution announced** — unlocks a third major dividend channel "
                               "to the HoldCo. First step toward DSCR normalization."))

    if not obs:
        obs.append(("gray", "Enter data using the sidebar to generate automated observations."))

    obs_css = {"green": "hbox-green", "yellow": "hbox-yellow",
               "red": "hbox-red", "gray": "hbox-gray"}

    for flag, text in obs:
        st.markdown(f'<div class="{obs_css[flag]}" style="margin-bottom:10px">{text}</div>',
                    unsafe_allow_html=True)

    st.markdown("**Your own notes:**")
    st.session_state["notable_notes"] = st.text_area(
        "Add your observations:",
        value=st.session_state["notable_notes"],
        height=130, key="ta_notes", label_visibility="collapsed",
    )

with col_chk:
    st.markdown("**Bottom Line — The 4 Thesis Conditions**")
    st.caption("The framework says equity re-rates when ALL four of these are moving in the right direction.")

    checks = [
        ("Gross debt < R$13bn", get_flag("holdco_gross_debt", d4["holdco_gross_debt"]) == "green",
         d4["holdco_gross_debt"] is not None),
        ("DSCR ≥ 1.2x", get_flag("dscr", d4["dscr"]) == "green",
         d4["dscr"] is not None),
        ("Interest expense < R$600mn/quarter", get_flag("quarterly_interest", d4["quarterly_interest"]) == "green",
         d4["quarterly_interest"] is not None),
        ("Raízen resolution in progress", st.session_state["raizen_announced"],
         True),
    ]

    for label, passed, has_data in checks:
        if not has_data:
            icon = "⚪"
        elif passed:
            icon = "✅"
        else:
            icon = "❌"
        st.markdown(f"**{icon}** {label}")

    st.markdown("---")
    all_green = all(c[1] for c in checks if c[2])
    any_red = any(not c[1] and c[2] for c in checks)

    if all(c[2] for c in checks):
        if all_green:
            st.markdown("""
<div class="hbox-green">
<strong>All 4 thesis conditions met.</strong><br>
The framework: liquidity risk ↓, refinancing anxiety ↓, cash interest pressure ↓
→ <strong>equity re-rates before full deleveraging is complete.</strong>
That's the moment.
</div>
""", unsafe_allow_html=True)
        elif any_red:
            st.markdown("""
<div class="hbox-red">
<strong>One or more thesis conditions failed.</strong><br>
Review the red flags above. The key risk: if proceeds went to Raízen support
rather than HoldCo debt, or if DSCR fails to recover, the capital raise
bought time rather than changing the equity story.
</div>
""", unsafe_allow_html=True)
        else:
            st.markdown("""
<div class="hbox-yellow">
<strong>Mixed — some conditions met, some need more time.</strong><br>
The thesis isn't broken, but it's not fully confirmed either.
Watch the LTM DSCR and interest trajectory over the next 1–2 quarters.
</div>
""", unsafe_allow_html=True)
    else:
        st.info(f"Enter data for all metrics to evaluate thesis conditions ({fields_in}/{len(METRIC_KEYS)} entered).")

    st.markdown("---")
    st.markdown("**What would break the thesis:**")
    st.markdown("""
<div class="hbox-red" style="font-size:0.85rem">
• Proceeds deployed to Raízen rather than HoldCo debt retirement<br>
• DSCR stuck below 1.0x despite lower interest expense<br>
• Raízen deadlock with Shell extends through 2026 with zero dividends<br>
• Selic stays at 14%+ for multiple additional quarters
</div>
""", unsafe_allow_html=True)


st.markdown("---")
st.caption(
    "Built on: *Cosan 4Q25 Earnings Watch List* · *Cosan Capital Structure Framework* · "
    "Historical data from 1Q25–3Q25 earnings releases. "
    "All monetary values in R$ millions unless noted. "
    "Not investment advice."
)
