# Brazil E-Commerce Analysis

Data analysis of about 100,000 orders from Olist, a Brazilian online marketplace (2016 to 2018), plus an interactive Streamlit dashboard.

**Live dashboard:** https://nathsteve13-ecommerce-dataset-analysi-dashboarddashboard-yulnre.streamlit.app/

[![tests](https://github.com/nathsteve13/brazil-ecommerce-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/nathsteve13/brazil-ecommerce-analysis/actions/workflows/tests.yml)

I made this in 2024 as the final project of a data analysis course, and cleaned it up in 2026.

## Questions and findings

The full analysis, including data cleaning, outlier checks and charts, is in [notebooks/analysis.ipynb](notebooks/analysis.ipynb).

| Question | Finding |
|---|---|
| Which payment method is used most? | Credit card, in about 77,000 payments worth R$ 12.5M. Boleto is a distant second. |
| Which categories earn the most and least? | Highest: health and beauty (R$ 1.26M). Lowest: insurance and services (R$ 283). |
| What sells best in each region? | Health and beauty leads in most states. Bed, bath and home leads in the big states (SP, RJ, MG). |
| How long does delivery take? | 8.6 days on average in São Paulo, and over 26 days in remote northern states like Roraima, Amapá and Amazonas. |
| How does revenue change over time? | It grew through 2017 and peaked in November 2017 (Black Friday). It peaked again in May 2018. |
| Where are the customers? | Mostly in the southeast (São Paulo, Rio de Janeiro, Minas Gerais). Very few are in the north and center. |

## Dashboard

You pick a date range, and the dashboard shows:

- Revenue, items sold, average delivery time and average review score
- Daily revenue
- Payment methods
- Top 5 and bottom 5 categories by revenue
- The best-selling category in each state
- The lowest-rated categories
- A map of where customers are

## Run it

```bash
git clone https://github.com/nathsteve13/brazil-ecommerce-analysis.git
cd brazil-ecommerce-analysis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard/dashboard.py
```

To run the tests or open the notebook, install `requirements-dev.txt` instead, then run `pytest` or `jupyter lab`.

## Project structure

```
data/                 Olist CSV files
dashboard/
  dashboard.py        Streamlit page
  analysis.py         the calculations, plain pandas
  data.py             loads and caches the CSVs
notebooks/
  analysis.ipynb      cleaning, exploration and answers to the questions
tests/                tests for analysis.py
```

## Data

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle, licensed CC BY-NC-SA 4.0. Prices are in Brazilian reais (R$).

## Tech

Python, pandas, matplotlib, Streamlit, Jupyter, pytest
