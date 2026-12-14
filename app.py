"""Executive marketing dashboard built with Streamlit, Pandas, and Plotly."""

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_FILE = "campaign_metrics.csv"
NAVY = "#14243A"
TEAL = "#16A6A1"


@st.cache_data
def load_data(file_name):
    """Load the CSV once and return a friendly error if it cannot be read."""
    try:
        return pd.read_csv(file_name), None
    except FileNotFoundError:
        return None, f"Could not find '{file_name}'. Put it in the project folder."
    except pd.errors.EmptyDataError:
        return None, f"'{file_name}' is empty, so there is no data to display."
    except pd.errors.ParserError as error:
        return None, f"Pandas could not read '{file_name}' as a CSV: {error}"
    except Exception as error:
        return None, f"Could not load '{file_name}': {error}"


def numeric_total(frame, column):
    """Add a column's numeric values, returning missing if there are none."""
    if column not in frame.columns:
        return None
    return pd.to_numeric(frame[column], errors="coerce").sum(min_count=1)


def safe_divide(numerator, denominator):
    """Divide values while treating zero denominators as missing."""
    return numerator.div(denominator.where(denominator != 0))


def money(value):
    """Format a value as dollars, or a dash when unavailable."""
    return "—" if value is None or pd.isna(value) else f"${value:,.2f}"


def count(value):
    """Format a whole-number total, or a dash when unavailable."""
    return "—" if value is None or pd.isna(value) else f"{value:,.0f}"


def kpi_card(label, value, icon, note):
    """Draw a consistently styled KPI card using the supplied real value."""
    st.markdown(
        f"""
        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-label">{label}</span>
          <span class="kpi-icon">{icon}</span></div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_layout(figure, y_title, currency=False, ratio=False):
    """Apply the same clean colors, gridlines, and sizing to every chart."""
    figure.update_layout(
        template="plotly_white", height=315,
        margin=dict(l=12, r=12, t=54, b=12),
        font=dict(family="Arial, sans-serif", color=NAVY, size=12),
        title=dict(x=0.02, xanchor="left", font=dict(size=15, color=NAVY)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    )
    figure.update_xaxes(showgrid=False, title_text="")
    figure.update_yaxes(title_text=y_title, showgrid=True,
                        gridcolor="#E8EDF3", zerolinecolor="#D7DEE8")
    if currency:
        figure.update_yaxes(tickprefix="$", tickformat=",.2f")
    if ratio:
        figure.update_yaxes(ticksuffix="×", tickformat=".2f")
    return figure


def show_bar_chart(frame, value_column, title, currency=False, ratio=False):
    """Create a platform bar chart when its required data is available."""
    chart_data = frame[["Platform", value_column]].copy()
    chart_data[value_column] = pd.to_numeric(chart_data[value_column], errors="coerce")
    chart_data = chart_data.dropna(subset=["Platform", value_column])
    if chart_data.empty:
        st.info(f"{title} is unavailable because there are no valid values to chart.")
        return
    summary = chart_data.groupby("Platform", as_index=False)[value_column].sum()
    figure = px.bar(
        summary, x="Platform", y=value_column,
        text_auto=".2f" if ratio else True, title=title,
        labels={value_column: title, "Platform": "Platform"},
        color_discrete_sequence=[TEAL if ratio else NAVY],
        hover_data={value_column: ":,.2f"},
    )
    figure.update_traces(marker_line_width=0, textposition="outside")
    st.plotly_chart(chart_layout(figure, title, currency, ratio),
                    use_container_width=True, config={"displayModeBar": False})


# Custom CSS creates the branded header, compact cards, and dark filter sidebar.
st.set_page_config(page_title="ADPULSE ANALYTICS | Executive Overview",
                   page_icon="📊", layout="wide", initial_sidebar_state="expanded")
st.markdown(
    """
    <style>
    :root { --navy:#14243A; --teal:#16A6A1; --ink:#1C2B3A; --muted:#718096; --line:#E4EAF1; }
    .stApp { background:#F4F7FA; color:var(--ink); }
    .block-container { max-width:1500px; padding-top:1.5rem; padding-bottom:2.5rem; }
    [data-testid="stHeader"] { background:transparent; }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child { background:var(--navy); }
    [data-testid="stSidebar"] * { color:#F3F7FC; }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color:#C5D0DE; font-size:.82rem; font-weight:600; }
    [data-testid="stSidebar"] [data-baseweb="select"] > div { background:#20334C; border-color:#42546A; border-radius:9px; }
    /* Keep selected multiselect chips readable against their light background. */
    [data-testid="stSidebar"] [data-baseweb="tag"] { background:#DDF4F2; }
    [data-testid="stSidebar"] [data-baseweb="tag"] span { color:#14243A !important; }
    /* The date range control is white, so its value must use dark text. */
    [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] input {
        background:#FFFFFF !important; color:#14243A !important;
        -webkit-text-fill-color:#14243A !important; opacity:1 !important;
    }
    [data-testid="stSidebar"] [data-testid="stDateInput"] svg { fill:#42546A; }
    /* Typed multiselect search text sits on navy; selected chips stay dark on teal. */
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        color:#F3F7FC !important; -webkit-text-fill-color:#F3F7FC !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] [class*="singleValue"] { color:#F3F7FC !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] button {
        color:#14243A !important; background:#FFFFFF !important;
        border:1px solid #D5DEE8; border-radius:9px;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#C5D0DE; }
    .brand-header { display:flex; justify-content:space-between; align-items:center; gap:1rem;
        background:linear-gradient(115deg,#14243A 0%,#203B5D 100%); color:white;
        border-radius:18px; padding:1.45rem 1.8rem; margin:0 0 1.2rem;
        box-shadow:0 10px 26px rgba(20,36,58,.12); }
    .brand-name { color:#75D7D1; font-size:.76rem; font-weight:800; letter-spacing:.16em; margin-bottom:.45rem; }
    .brand-title { color:white; font-size:1.9rem; font-weight:750; letter-spacing:-.035em; line-height:1.15; }
    .brand-subtitle { color:#C5D0DE; margin-top:.35rem; font-size:.98rem; }
    .date-pill { border:1px solid rgba(255,255,255,.2); background:rgba(255,255,255,.08);
        color:#F5FAFF; border-radius:999px; padding:.65rem .95rem; font-size:.83rem; white-space:nowrap; }
    .section-heading { color:var(--navy); font-weight:750; font-size:1.12rem; margin:1.25rem 0 .75rem; }
    .section-caption { color:var(--muted); margin-top:-.5rem; margin-bottom:.85rem; font-size:.86rem; }
    .kpi-card { background:white; border:1px solid var(--line); border-radius:14px; padding:.95rem 1rem .85rem;
        min-height:122px; box-shadow:0 4px 14px rgba(20,36,58,.045); }
    .kpi-top { display:flex; justify-content:space-between; align-items:center; gap:.35rem; }
    .kpi-label { color:#65758A; font-size:.76rem; font-weight:650; }
    .kpi-icon { display:flex; align-items:center; justify-content:center; width:28px; height:28px;
        border-radius:9px; background:#EAF7F6; color:var(--teal); font-size:.98rem; }
    .kpi-value { color:var(--navy); font-size:clamp(1.25rem,1.6vw,1.7rem); line-height:1.2;
        font-weight:760; margin-top:.65rem; white-space:nowrap; }
    .kpi-note { color:#91A0B1; font-size:.68rem; margin-top:.25rem; }
    div[data-testid="stPlotlyChart"] { background:white; border:1px solid var(--line); border-radius:14px;
        padding:.3rem .35rem .05rem; box-shadow:0 4px 14px rgba(20,36,58,.04); }
    div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; }
    @media (max-width:800px) {
        .block-container { padding-left:1rem; padding-right:1rem; }
        .brand-header { align-items:flex-start; flex-direction:column; padding:1.2rem; }
        .brand-title { font-size:1.55rem; } .date-pill { white-space:normal; }
        .kpi-card { min-height:110px; }
    }
    </style>
    """, unsafe_allow_html=True,
)


data, load_error = load_data(DATA_FILE)
if load_error:
    st.error(load_error)
    st.stop()

data.columns = data.columns.astype(str).str.strip()
if data.empty:
    st.warning("The CSV has column headers but no data rows to display.")
    st.stop()

# Parse dates for filtering, but retain rows with invalid dates and explain them.
invalid_date_count = 0
if "Date" in data.columns:
    source_dates = data["Date"].copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    invalid_date_count = int((source_dates.notna() & data["Date"].isna()).sum())
    if invalid_date_count:
        st.warning(f"{invalid_date_count} row(s) have an unreadable date and cannot "
                   "appear in date-filtered results or time-series charts.")

# Keep the existing date, platform, and campaign filters connected to all sections.
st.sidebar.markdown("<div class='brand-name'>FILTERS</div>", unsafe_allow_html=True)
reset_clicked = st.sidebar.button("Reset filters", use_container_width=True)
filtered_data = data.copy()
selected_date_label = "All available dates"
if "Date" in data.columns and data["Date"].notna().any():
    first_date, last_date = data["Date"].min().date(), data["Date"].max().date()
    date_key = "filter_date_range"
    if reset_clicked:
        st.session_state[date_key] = (first_date, last_date)
    selected_dates = st.sidebar.date_input(
        "Date range", value=(first_date, last_date), min_value=first_date,
        max_value=last_date, key=date_key,
    )
    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
        selected_date_label = f"{start_date:%b %d, %Y} – {end_date:%b %d, %Y}"
        date_values = filtered_data["Date"].dt.date
        filtered_data = filtered_data[
            date_values.between(start_date, end_date) & filtered_data["Date"].notna()
        ]
else:
    st.sidebar.info("Date range filter unavailable: no valid Date column was found.")

for filter_column in ["Platform", "Campaign"]:
    if filter_column not in filtered_data.columns:
        st.sidebar.info(f"{filter_column} filter unavailable: column not found.")
        continue
    choices = sorted(
        filtered_data[filter_column].dropna().astype(str)
        .loc[lambda values: values.str.strip().ne("")].unique().tolist()
    )
    if not choices:
        st.sidebar.info(f"No {filter_column.lower()} names are available to filter.")
        continue
    filter_key = f"filter_{filter_column.lower()}"
    if reset_clicked or filter_key not in st.session_state:
        st.session_state[filter_key] = choices
    else:
        st.session_state[filter_key] = [
            name for name in st.session_state[filter_key] if name in choices
        ]
    selected_names = st.sidebar.multiselect(
        filter_column, options=choices, key=filter_key,
        help=f"Choose one or more {filter_column.lower()} names.",
    )
    name_values = filtered_data[filter_column].astype("string").str.strip()
    matches_name = name_values.isin(selected_names)
    if len(selected_names) == len(choices):
        matches_name = matches_name | name_values.isna() | name_values.eq("")
    filtered_data = filtered_data[matches_name]

# The report dates are shown in the header and follow the date filter.
st.markdown(
    f"""<div class="brand-header"><div>
      <div class="brand-name">ADPULSE ANALYTICS</div>
      <div class="brand-title">Executive Overview</div>
      <div class="brand-subtitle">Ad Campaign Performance</div>
    </div><div class="date-pill">Reporting period&nbsp;&nbsp; {selected_date_label}</div></div>""",
    unsafe_allow_html=True,
)
if filtered_data.empty:
    st.warning("No rows match these filters. Widen the date range or select more "
               "platforms or campaigns to see results.")
    st.stop()
st.markdown(f"<div class='section-caption'>Showing {len(filtered_data):,} of "
            f"{len(data):,} source rows after filters.</div>", unsafe_allow_html=True)

# KPI ratios use filtered totals rather than averages of individual rows.
total_spend = numeric_total(filtered_data, "Spend")
total_clicks = numeric_total(filtered_data, "Clicks")
total_conversions = numeric_total(filtered_data, "Conversions")
total_revenue = numeric_total(filtered_data, "Revenue")
valid_totals = (total_revenue is not None and total_spend is not None
                and pd.notna(total_revenue) and pd.notna(total_spend) and total_spend != 0)
roas = total_revenue / total_spend if valid_totals else None
roi = (total_revenue - total_spend) / total_spend * 100 if valid_totals else None

st.markdown("<div class='section-heading'>Performance at a glance</div>", unsafe_allow_html=True)
kpis = [
    ("Total Spend", money(total_spend), "◈", "Filtered campaign spend"),
    ("Total Clicks", count(total_clicks), "↗", "Filtered click volume"),
    ("Total Conversions", count(total_conversions), "✓", "Filtered conversions"),
    ("Total Revenue", money(total_revenue), "$", "Filtered campaign revenue"),
    ("ROAS", "—" if roas is None else f"{roas:,.2f}×", "◎", "Revenue ÷ spend"),
    ("ROI", "—" if roi is None else f"{roi:,.2f}%", "%", "(Revenue − spend) ÷ spend"),
]
for card_column, card in zip(st.columns(6, gap="small"), kpis):
    with card_column:
        kpi_card(*card)

# Platform charts summarize filtered totals; ROAS uses revenue total / spend total.
st.markdown("<div class='section-heading'>Platform performance</div>", unsafe_allow_html=True)
st.markdown("<div class='section-caption'>Compare investment, conversions, and return "
            "across the platforms in the selected view.</div>", unsafe_allow_html=True)
if "Platform" not in filtered_data.columns:
    st.info("Platform charts are unavailable because the Platform column is missing.")
else:
    platform_columns = st.columns(3, gap="medium")
    with platform_columns[0]:
        if "Spend" in filtered_data.columns:
            show_bar_chart(filtered_data, "Spend", "Spend by Platform", currency=True)
        else:
            st.info("Spend chart unavailable: Spend column not found.")
    with platform_columns[1]:
        if "Conversions" in filtered_data.columns:
            show_bar_chart(filtered_data, "Conversions", "Conversions by Platform")
        else:
            st.info("Conversions chart unavailable: Conversions column not found.")
    with platform_columns[2]:
        if {"Revenue", "Spend"}.issubset(filtered_data.columns):
            platform_totals = filtered_data[["Platform", "Revenue", "Spend"]].copy()
            for column in ["Revenue", "Spend"]:
                platform_totals[column] = pd.to_numeric(platform_totals[column], errors="coerce")
            platform_totals = platform_totals.groupby("Platform", as_index=False)[
                ["Revenue", "Spend"]
            ].sum(min_count=1)
            platform_totals["ROAS"] = safe_divide(platform_totals["Revenue"], platform_totals["Spend"])
            valid_roas = platform_totals.dropna(subset=["ROAS"])
            if not valid_roas.empty:
                figure = px.bar(
                    valid_roas, x="Platform", y="ROAS", text_auto=".2f",
                    title="ROAS by Platform",
                    labels={"ROAS": "ROAS (revenue ÷ spend)", "Platform": "Platform"},
                    color_discrete_sequence=[TEAL],
                    hover_data={"ROAS": ":.2f", "Revenue": ":$,.2f", "Spend": ":$,.2f"},
                )
                figure.update_traces(textposition="outside")
                st.plotly_chart(chart_layout(figure, "ROAS", ratio=True),
                                use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("ROAS chart unavailable: filtered spend is zero or missing.")
        else:
            st.info("ROAS chart unavailable: Revenue and Spend columns are required.")

# Daily charts are chronological and use separate axes for money and counts.
st.markdown("<div class='section-heading'>Performance trends</div>", unsafe_allow_html=True)
st.markdown("<div class='section-caption'>Daily totals for the selected platforms and campaigns.</div>",
            unsafe_allow_html=True)
if "Date" not in filtered_data.columns:
    st.info("Time-series charts are unavailable because the Date column is missing.")
else:
    trend_columns = [column for column in ["Spend", "Revenue", "Clicks", "Conversions"]
                     if column in filtered_data.columns]
    if not trend_columns:
        st.info("Time-series charts are unavailable because no trend metrics were found.")
    else:
        trend_data = filtered_data[["Date"] + trend_columns].copy()
        for column in trend_columns:
            trend_data[column] = pd.to_numeric(trend_data[column], errors="coerce")
        daily = (trend_data.dropna(subset=["Date"])
                 .groupby("Date", as_index=False)[trend_columns]
                 .sum(min_count=1).sort_values("Date"))
        trend_columns_ui = st.columns(2, gap="medium")
        trend_groups = [
            ("Spend and Revenue over Time", ["Spend", "Revenue"], True),
            ("Clicks and Conversions over Time", ["Clicks", "Conversions"], False),
        ]
        for chart_column, (title, candidates, currency) in zip(trend_columns_ui, trend_groups):
            metrics = [metric for metric in candidates if metric in daily.columns]
            if not metrics:
                with chart_column:
                    st.info(f"{title} chart is unavailable: required columns not found.")
                continue
            plot_data = daily.melt(id_vars="Date", value_vars=metrics,
                                   var_name="Metric", value_name="Daily total")
            figure = px.line(
                plot_data, x="Date", y="Daily total", color="Metric", markers=True,
                title=title,
                labels={"Date": "Date", "Daily total": "Daily total", "Metric": "Metric"},
                color_discrete_map={"Spend": NAVY, "Revenue": TEAL,
                                    "Clicks": NAVY, "Conversions": TEAL},
            )
            with chart_column:
                st.plotly_chart(
                    chart_layout(figure, "Amount ($)" if currency else "Count", currency=currency),
                    use_container_width=True, config={"displayModeBar": False},
                )

# The campaign table keeps all calculated metrics and recomputes ratios from
# filtered campaign totals, avoiding unweighted averages of individual ratios.
st.markdown("<div class='section-heading'>Campaign details</div>", unsafe_allow_html=True)
st.markdown("<div class='section-caption'>Campaign totals and efficiency metrics for the "
            "selected reporting period.</div>", unsafe_allow_html=True)
group_columns = [column for column in ["Platform", "Campaign"] if column in filtered_data.columns]
total_columns = [column for column in ["Spend", "Impressions", "Clicks", "Conversions", "Revenue"]
                 if column in filtered_data.columns]
if not group_columns:
    st.info("Campaign table unavailable: Platform and Campaign columns are missing.")
else:
    campaign_summary = filtered_data[group_columns + total_columns].copy()
    for column in total_columns:
        campaign_summary[column] = pd.to_numeric(campaign_summary[column], errors="coerce")
    campaign_summary = (campaign_summary.groupby(group_columns, dropna=False, as_index=False)[total_columns]
                        .sum(min_count=1))
    if {"Clicks", "Impressions"}.issubset(campaign_summary.columns):
        campaign_summary["CTR"] = safe_divide(campaign_summary["Clicks"], campaign_summary["Impressions"]) * 100
    if {"Spend", "Clicks"}.issubset(campaign_summary.columns):
        campaign_summary["CPC"] = safe_divide(campaign_summary["Spend"], campaign_summary["Clicks"])
    if {"Conversions", "Clicks"}.issubset(campaign_summary.columns):
        campaign_summary["Conversion Rate"] = safe_divide(
            campaign_summary["Conversions"], campaign_summary["Clicks"]
        ) * 100
    if {"Spend", "Conversions"}.issubset(campaign_summary.columns):
        campaign_summary["CPA"] = safe_divide(campaign_summary["Spend"], campaign_summary["Conversions"])
    if {"Revenue", "Spend"}.issubset(campaign_summary.columns):
        campaign_summary["ROAS"] = safe_divide(campaign_summary["Revenue"], campaign_summary["Spend"])
        campaign_summary["ROI"] = safe_divide(
            campaign_summary["Revenue"] - campaign_summary["Spend"], campaign_summary["Spend"]
        ) * 100

    table_columns = group_columns + total_columns + [
        column for column in ["CTR", "CPC", "Conversion Rate", "CPA", "ROAS", "ROI"]
        if column in campaign_summary.columns
    ]
    table_format = {}
    for column in table_columns:
        if column in ["Spend", "Revenue", "CPC", "CPA"]:
            table_format[column] = st.column_config.NumberColumn(column, format="$%.2f")
        elif column in ["CTR", "Conversion Rate", "ROI"]:
            table_format[column] = st.column_config.NumberColumn(column, format="%.2f%%")
        elif column == "ROAS":
            table_format[column] = st.column_config.NumberColumn(column, format="%.2f×")
        elif column in ["Impressions", "Clicks", "Conversions"]:
            table_format[column] = st.column_config.NumberColumn(column, format="%,.0f")
    st.dataframe(campaign_summary[table_columns].sort_values(group_columns),
                 use_container_width=True, hide_index=True, column_config=table_format)
