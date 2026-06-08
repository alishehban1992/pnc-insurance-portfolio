"""P&C insurance KPIs: Loss Ratio, Claims Frequency, Reserve Adequacy, Premium Growth."""
from __future__ import annotations

import pandas as pd


def market_kpis(policies: pd.DataFrame, claims: pd.DataFrame) -> pd.DataFrame:
    """Per-market: earned premium, incurred claims, loss ratio, frequency, reserve ratio."""
    pol = policies.groupby("market", as_index=False).agg(
        earned_premium=("earned_premium", "sum"),
        written_premium=("premium_written", "sum"),
        policy_count=("policy_id", "nunique"),
    )
    cl = claims.groupby("market", as_index=False).agg(
        incurred=("incurred", "sum"),
        paid=("paid", "sum"),
        reserve=("reserve", "sum"),
        claim_count=("claim_id", "nunique"),
    )
    out = pol.merge(cl, on="market", how="left").fillna(0)
    out["loss_ratio"] = (out["incurred"] / out["earned_premium"]).round(4)
    out["claim_frequency"] = (out["claim_count"] / out["policy_count"]).round(4)
    out["reserve_ratio"] = (out["reserve"] / out["incurred"]).where(out["incurred"] > 0, 0).round(4)
    return out.sort_values("loss_ratio", ascending=False)


def line_kpis(policies: pd.DataFrame, claims: pd.DataFrame) -> pd.DataFrame:
    pol = policies.groupby("line_of_business", as_index=False).agg(
        earned_premium=("earned_premium", "sum"),
        policy_count=("policy_id", "nunique"),
    )
    cl = claims.groupby("line_of_business", as_index=False).agg(
        incurred=("incurred", "sum"),
        claim_count=("claim_id", "nunique"),
    )
    out = pol.merge(cl, on="line_of_business", how="left").fillna(0)
    out["loss_ratio"] = (out["incurred"] / out["earned_premium"]).round(4)
    out["frequency"] = (out["claim_count"] / out["policy_count"]).round(4)
    out["avg_severity"] = (out["incurred"] / out["claim_count"]).where(out["claim_count"] > 0, 0).round(2)
    return out


def premium_growth(policies: pd.DataFrame) -> pd.DataFrame:
    pol = policies.copy()
    pol["inception_month"] = pd.to_datetime(pol["inception_date"]).dt.to_period("M").astype(str)
    grp = (
        pol.groupby(["inception_month", "product"], as_index=False)["premium_written"].sum()
        .rename(columns={"premium_written": "written_premium"})
    )
    return grp.sort_values("inception_month")


def headline_kpis(policies: pd.DataFrame, claims: pd.DataFrame) -> dict:
    ep = policies["earned_premium"].sum()
    incurred = claims["incurred"].sum()
    return {
        "policies": int(policies["policy_id"].nunique()),
        "claims": int(claims["claim_id"].nunique()),
        "earned_premium_mn": round(ep / 1_000_000, 2),
        "incurred_mn": round(incurred / 1_000_000, 2),
        "loss_ratio": round(incurred / ep, 4) if ep else 0,
        "open_reserve_mn": round(claims.loc[claims["status"] == "Open", "reserve"].sum() / 1_000_000, 2),
    }
