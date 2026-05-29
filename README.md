# Stock Portfolio Tracker

A Streamlit app for tracking stock and ETF positions with live market data from Yahoo Finance.

## Features

- Add and remove positions (ticker, shares, purchase price)
- Live prices via `yfinance` — refresh on demand
- Per-holding metrics: market value, allocation %, unrealized gain/loss
- ETF transparency: sector weights expanded from underlying holdings
- Diversification scoring (HHI, effective holdings, concentration analysis)
- Dividend income estimates (trailing 12-month, annual + monthly)
- Export full report to Excel

## Deploy to Streamlit Community Cloud

1. Fork or push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
3. Click **New app**, select your repository and branch.
4. Set **Main file path** to `app.py`.
5. Click **Deploy**.

> **Note:** Portfolio data is saved to `portfolio.csv` in the app directory. On Streamlit Community Cloud this file resets when the app restarts or redeploys. For persistent storage across restarts, back up your positions via the **Export to Excel** button.

## Local Setup

1. Create and activate a virtual environment:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Usage

1. Enter a ticker, share count, and purchase price in the **Add Position** form.
2. Click **Refresh Prices** in the sidebar to fetch the latest market data.
3. Review the **Dashboard**, **Analytics**, **Dividends**, and **Holdings** tabs.
4. Use **Export to Excel** to download a full portfolio report.
