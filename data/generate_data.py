"""Synthetic P&C insurance portfolio data spanning 16 European markets.

Output tables:
 - policies.csv  : one row per policy (in-force snapshot at year-end)
 - claims.csv    : one row per claim (open or closed)
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(99)

MARKETS = [
    "Ireland", "United Kingdom", "France", "Germany", "Italy", "Spain",
    "Netherlands", "Belgium", "Portugal", "Austria", "Sweden", "Denmark",
    "Norway", "Finland", "Poland", "Greece",
]
LINES = ["Motor", "Property", "Liability", "Marine", "Specialty"]
LINE_BASE_FREQ = {"Motor": 0.18, "Property": 0.06, "Liability": 0.04, "Marine": 0.02, "Specialty": 0.03}
LINE_AVG_SEVERITY = {"Motor": 4500, "Property": 18000, "Liability": 26000, "Marine": 65000, "Specialty": 32000}
PRODUCTS = ["CQS", "GIMS"]


def generate_policies(n: int = 12000) -> pd.DataFrame:
    df = pd.DataFrame(
        {
            "policy_id": [f"P{str(i).zfill(7)}" for i in range(n)],
            "market": RNG.choice(MARKETS, n),
            "product": RNG.choice(PRODUCTS, n, p=[0.55, 0.45]),
            "line_of_business": RNG.choice(LINES, n, p=[0.45, 0.25, 0.15, 0.05, 0.10]),
            "inception_date": RNG.choice(pd.date_range("2022-01-01", "2024-06-01", freq="MS"), n),
            "premium_written": RNG.lognormal(mean=7.0, sigma=0.55, size=n).round(2),
            "sum_insured": RNG.lognormal(mean=11.5, sigma=0.6, size=n).round(2),
        }
    )
    df["earned_premium"] = (df["premium_written"] * RNG.uniform(0.5, 1.0, n)).round(2)
    return df


def generate_claims(policies: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for p in policies.itertuples(index=False):
        freq = LINE_BASE_FREQ[p.line_of_business] * RNG.uniform(0.7, 1.3)
        n_claims = RNG.poisson(freq)
        for _ in range(n_claims):
            sev_mu = np.log(LINE_AVG_SEVERITY[p.line_of_business])
            paid = float(np.round(RNG.lognormal(sev_mu, 0.7), 2))
            reserve = float(np.round(paid * RNG.uniform(0.0, 0.4), 2))
            incurred = paid + reserve
            status = RNG.choice(["Closed", "Open"], p=[0.75, 0.25])
            rows.append(
                {
                    "claim_id": f"C{len(rows):08d}",
                    "policy_id": p.policy_id,
                    "market": p.market,
                    "product": p.product,
                    "line_of_business": p.line_of_business,
                    "loss_date": pd.Timestamp(p.inception_date) + pd.to_timedelta(int(RNG.integers(10, 700)), unit="D"),
                    "paid": paid,
                    "reserve": reserve if status == "Open" else 0.0,
                    "incurred": incurred,
                    "status": status,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    out = Path(__file__).resolve().parent
    pol = generate_policies()
    claims = generate_claims(pol)
    pol.to_csv(out / "policies.csv", index=False)
    claims.to_csv(out / "claims.csv", index=False)
    print(f"Policies: {len(pol):,}  Claims: {len(claims):,}")


if __name__ == "__main__":
    main()
