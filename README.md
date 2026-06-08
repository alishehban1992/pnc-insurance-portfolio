# Property & Casualty Insurance Portfolio Dashboard

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

End-to-end risk and claims dashboard for a synthetic P&C insurance portfolio
spanning **16 European markets** and the **CQS** and **GIMS** products. Tracks
the four headline metrics every actuarial / risk team monitors:

- **Loss Ratio** — Incurred Claims / Earned Premium
- **Claims Frequency** — Claims / Policies
- **Reserve Adequacy** — Open Reserve / Incurred
- **Premium Growth** — Written Premium by inception month

Inspired by production work delivering SAS-SQL-Macros ERM reporting and
Power BI dashboards for European insurance markets.

## Features

- Headline KPI strip (policies, claims, EP, incurred, loss ratio, reserves)
- Market-level loss ratio + frequency comparison
- Line-of-business loss ratio + average severity
- Premium growth trend by product
- Reserve-adequacy ranking by market

## Quick start

```bash
git clone https://github.com/alishehban1992/pnc-insurance-portfolio.git
cd pnc-insurance-portfolio
pip install -r requirements.txt
python data/generate_data.py
streamlit run app.py
```

## Structure

```
.
├── app.py
├── data/generate_data.py
├── src/kpis.py
├── sql/market_kpis.sql
├── requirements.txt
└── LICENSE
```

## Tech

Python · Pandas · NumPy · Plotly · Streamlit · ANSI SQL.

## License

MIT — see [LICENSE](LICENSE).

---

Built by **Shehban Ali** — Data Analytics & Risk Management Consultant.
