"""P&C Insurance Portfolio Dashboard — Streamlit app.

Run: streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).parent))
from src.kpis import headline_kpis, line_kpis, market_kpis, premium_growth

POL_PATH = Path(__file__).parent / "data" / "policies.csv"
CL_PATH = Path(__file__).parent / "data" / "claims.csv"

st.set_page_config(page_title="P&C Insurance Portfolio", page_icon="IP", layout="wide")


@st.cache_data(show_spinner=False)
def load():
    if not POL_PATH.exists() or not CL_PATH.exists():
        st.error("Run: `python data/generate_data.py`")
        st.stop()
    pol = pd.read_csv(POL_PATH, parse_dates=["inception_date"])
    cl = pd.read_csv(CL_PATH, parse_dates=["loss_date"])
    return pol, cl


def main() -> None:
    st.title("Property & Casualty Insurance Portfolio Dashboard")
    st.caption(
        "Monitors Loss Ratio, Claims Frequency, Reserve Adequacy, and Premium Growth across "
        "16 European markets and 5 lines of business — CQS and GIMS products."
    )

    pol, cl = load()

    with st.sidebar:
        st.header("Filters")
        markets = st.multiselect("Market", sorted(pol["market"].unique()),
                                 default=list(pol["market"].unique()))
        lines = st.multiselect("Line of business", sorted(pol["line_of_business"].unique()),
                               default=list(pol["line_of_business"].unique()))
        products = st.multiselect("Product", sorted(pol["product"].unique()),
                                  default=list(pol["product"].unique()))

    pol_f = pol[pol["market"].isin(markets) & pol["line_of_business"].isin(lines) & pol["product"].isin(products)]
    cl_f = cl[cl["policy_id"].isin(pol_f["policy_id"])]
    if pol_f.empty:
        st.warning("No data matches filters.")
        return

    k = headline_kpis(pol_f, cl_f)
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Policies", f"{k['policies']:,}")
    c2.metric("Claims", f"{k['claims']:,}")
    c3.metric("Earned premium", f"€{k['earned_premium_mn']:.1f} M")
    c4.metric("Incurred", f"€{k['incurred_mn']:.1f} M")
    c5.metric("Loss ratio", f"{k['loss_ratio']*100:.1f}%")
    c6.metric("Open reserves", f"€{k['open_reserve_mn']:.1f} M")
    st.divider()

    t1, t2, t3, t4 = st.tabs(["By Market", "By Line", "Premium Growth", "Reserve Adequacy"])

    with t1:
        mk = market_kpis(pol_f, cl_f)
        c1, c2 = st.columns(2)
        c1.plotly_chart(
            px.bar(mk, x="market", y="loss_ratio", color="loss_ratio",
                   color_continuous_scale="RdYlGn_r", title="Loss Ratio by market")
            .update_yaxes(tickformat=".0%"),
            use_container_width=True,
        )
        c2.plotly_chart(
            px.bar(mk, x="market", y="claim_frequency", title="Claims Frequency by market"),
            use_container_width=True,
        )
        st.dataframe(mk, use_container_width=True)

    with t2:
        lk = line_kpis(pol_f, cl_f)
        c1, c2 = st.columns(2)
        c1.plotly_chart(
            px.bar(lk, x="line_of_business", y="loss_ratio", title="Loss Ratio by line of business")
            .update_yaxes(tickformat=".0%"),
            use_container_width=True,
        )
        c2.plotly_chart(
            px.bar(lk, x="line_of_business", y="avg_severity",
                   title="Average severity (€) by line"),
            use_container_width=True,
        )
        st.dataframe(lk, use_container_width=True)

    with t3:
        pg = premium_growth(pol_f)
        fig = px.line(pg, x="inception_month", y="written_premium", color="product",
                      title="Written premium by inception month")
        st.plotly_chart(fig, use_container_width=True)

    with t4:
        st.subheader("Open reserves vs paid claims by market")
        ag = cl_f.groupby("market", as_index=False).agg(reserve=("reserve", "sum"), paid=("paid", "sum"))
        ag["reserve_ratio"] = (ag["reserve"] / (ag["paid"] + ag["reserve"])).fillna(0)
        fig = px.bar(ag.sort_values("reserve_ratio", ascending=False),
                     x="market", y="reserve_ratio",
                     title="Reserve ratio = Reserve / (Paid + Reserve)")
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(ag, use_container_width=True)


if __name__ == "__main__":
    main()
