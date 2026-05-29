import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

PORTFOLIO_FILE = Path(__file__).parent / "portfolio.csv"
DEFAULT_COLUMNS = ["ticker", "shares", "purchase_price"]

HOLDINGS_COLUMNS = [
    "ticker",
    "asset_type",
    "sector",
    "shares",
    "purchase_price",
    "current_price",
    "market_value",
    "allocation_pct",
    "cost_basis",
    "unrealized_gain_loss",
    "gain_loss_pct",
    "dividend_yield_pct",
    "annual_dividend_income",
    "monthly_dividend_income",
]

NUMERIC_HOLDINGS_COLUMNS = [
    "shares",
    "purchase_price",
    "current_price",
    "market_value",
    "allocation_pct",
    "cost_basis",
    "unrealized_gain_loss",
    "gain_loss_pct",
    "dividend_yield_pct",
    "annual_dividend_income",
    "monthly_dividend_income",
]

NUMERIC_SECTOR_COLUMNS = ["market_value", "allocation_pct"]

SECTOR_LABELS = {
    "realestate": "Real Estate",
    "consumer_cyclical": "Consumer Cyclical",
    "basic_materials": "Basic Materials",
    "consumer_defensive": "Consumer Defensive",
    "technology": "Technology",
    "communication_services": "Communication Services",
    "financial_services": "Financial Services",
    "utilities": "Utilities",
    "industrials": "Industrials",
    "energy": "Energy",
    "healthcare": "Healthcare",
}

METRIC_TOOLTIPS = {
    "total_value": "Current market value of all holdings using the latest prices from Yahoo Finance.",
    "total_cost": "Total amount invested: sum of shares multiplied by your purchase price for each holding.",
    "total_gain": "Unrealized profit or loss before taxes and fees (market value minus cost basis).",
    "total_gain_pct": "Unrealized return on cost basis across the entire portfolio.",
    "annual_dividend": "Estimated annual cash dividends based on trailing 12-month payments per share.",
    "monthly_dividend": "Estimated average monthly dividend income (annual dividend income divided by 12).",
    "dividend_yield": "Portfolio dividend yield weighted by each holding's market value.",
    "diversification_score": "Score from 0 to 100 based on HHI, largest holding weight, holdings count, and sector count.",
    "effective_holdings": "How many equal-sized positions your portfolio resembles. Higher means broader diversification.",
    "hhi": "Herfindahl-Hirschman Index measures concentration. Lower is more diversified.",
    "num_holdings": "Number of distinct tickers in your portfolio.",
    "num_sectors": "Number of sectors after expanding ETF sector exposure.",
    "top_holding_pct": "Largest single position as a percentage of total portfolio value.",
    "largest_holding": "Weight of your biggest position. High values increase single-name risk.",
    "portfolio_health": "Overall diversification assessment combining concentration, breadth, and income profile.",
}

CARD_STYLE = """
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .section-heading {
        font-size: 1rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0.5rem 0 0.75rem 0;
        letter-spacing: -0.01em;
    }
    .section-caption {
        color: #64748b;
        font-size: 0.85rem;
        margin: -0.35rem 0 0.75rem 0;
        line-height: 1.45;
    }
    .health-card, .warning-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .warning-card-high {
        border-left: 4px solid #dc2626;
        background: #fef2f2;
    }
    .warning-card-medium {
        border-left: 4px solid #d97706;
        background: #fffbeb;
    }
    .health-title, .warning-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.5rem;
    }
    .health-list, .warning-text {
        margin: 0;
        padding-left: 1.1rem;
        color: #334155;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    .warning-text { list-style: none; padding-left: 0; }
    .metric-positive { color: #15803d; font-size: 1.65rem; font-weight: 700; }
    .metric-negative { color: #b91c1c; font-size: 1.65rem; font-weight: 700; }
    .metric-neutral { color: #0f172a; font-size: 1.65rem; font-weight: 700; }
    .metric-label {
        color: #64748b;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
    }
    .metric-card {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        min-height: 108px;
    }
    .metric-subtitle { color: #64748b; font-size: 0.78rem; margin-top: 0.5rem; line-height: 1.4; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.55rem; }
    .pill-badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }
    .health-badge-excellent { background: #dcfce7; color: #166534; }
    .health-badge-good { background: #dbeafe; color: #1d4ed8; }
    .health-badge-moderate { background: #fef3c7; color: #92400e; }
    .health-badge-risky { background: #fee2e2; color: #991b1b; }
    .risk-badge-low { background: #dcfce7; color: #166534; }
    .risk-badge-moderate { background: #fef3c7; color: #92400e; }
    .risk-badge-high { background: #fee2e2; color: #991b1b; }
    .risk-low { background: #dcfce7; color: #166534; }
    .risk-moderate { background: #fef3c7; color: #92400e; }
    .risk-high { background: #fee2e2; color: #991b1b; }
    .health-excellent { color: #15803d; }
    .health-good { color: #2563eb; }
    .health-moderate { color: #d97706; }
    .health-risky { color: #b91c1c; }
    .score-excellent { color: #15803d; }
    .score-good { color: #2563eb; }
    .score-moderate { color: #d97706; }
    .score-risky { color: #b91c1c; }
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stPlotlyChart"]) {
        margin-bottom: 0.25rem;
    }
</style>
"""

HOLDINGS_DISPLAY_COLUMNS = [
    "ticker",
    "asset_type",
    "sector",
    "shares",
    "purchase_price",
    "current_price",
    "market_value",
    "allocation_pct",
    "cost_basis",
    "unrealized_gain_loss",
    "gain_loss_pct",
    "dividend_yield_pct",
    "annual_dividend_income",
    "monthly_dividend_income",
]

HOLDINGS_COLUMN_LABELS = {
    "ticker": "Ticker",
    "asset_type": "Asset Type",
    "sector": "Sector",
    "shares": "Shares",
    "purchase_price": "Purchase Price",
    "current_price": "Current Price",
    "market_value": "Market Value",
    "allocation_pct": "Allocation",
    "cost_basis": "Cost Basis",
    "unrealized_gain_loss": "Unrealized Gain/Loss",
    "gain_loss_pct": "Gain/Loss",
    "dividend_yield_pct": "Dividend Yield",
    "annual_dividend_income": "Annual Dividend Income",
    "monthly_dividend_income": "Monthly Dividend Income",
}

CHART_HEIGHT = 360
CHART_THEME = dict(
    font_family="Segoe UI, Roboto, sans-serif",
    font_color="#334155",
    title_color="#0f172a",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=8, r=8, t=44, b=8),
)


def ensure_numeric(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    result = df.copy()
    for col in columns:
        if col in result.columns:
            result[col] = pd.to_numeric(result[col], errors="coerce").fillna(0)
    return result


def load_portfolio() -> pd.DataFrame:
    if PORTFOLIO_FILE.exists():
        df = pd.read_csv(PORTFOLIO_FILE)
        for col in DEFAULT_COLUMNS:
            if col not in df.columns:
                df[col] = None
        df = df[DEFAULT_COLUMNS]
        df["shares"] = pd.to_numeric(df["shares"], errors="coerce").fillna(0)
        df["purchase_price"] = pd.to_numeric(df["purchase_price"], errors="coerce").fillna(0)
        return df.reset_index(drop=True)
    return pd.DataFrame(columns=DEFAULT_COLUMNS)


def save_portfolio(df: pd.DataFrame) -> None:
    df.to_csv(PORTFOLIO_FILE, index=False)


def add_position(ticker: str, shares: float, purchase_price: float) -> str | None:
    ticker = ticker.strip().upper()
    if not ticker:
        return "Please enter a ticker symbol."
    if shares <= 0:
        return "Shares must be greater than zero."
    if purchase_price <= 0:
        return "Purchase price must be greater than zero."

    df = st.session_state.positions.reset_index(drop=True)
    if ticker in df["ticker"].astype(str).str.upper().values:
        return f"{ticker} is already in your portfolio. Delete it first to re-add."

    new_row = pd.DataFrame(
        [{"ticker": ticker, "shares": shares, "purchase_price": purchase_price}]
    )
    df = pd.concat([df, new_row], ignore_index=True)
    st.session_state.positions = df
    save_portfolio(df)
    return None


def remove_position(index: int) -> None:
    df = st.session_state.positions.reset_index(drop=True)
    df = df.drop(index).reset_index(drop=True)
    st.session_state.positions = df
    save_portfolio(df)


def format_sector_label(sector_key: str) -> str:
    normalized = sector_key.strip().lower().replace(" ", "_").replace("-", "_")
    return SECTOR_LABELS.get(normalized, sector_key.replace("_", " ").title())


def is_etf(info: dict) -> bool:
    quote_type = str(info.get("quoteType") or "").upper()
    legal_type = str(info.get("legalType") or "")
    return quote_type == "ETF" or "Exchange Traded Fund" in legal_type


def fetch_etf_sector_weightings(ticker: str) -> dict[str, float]:
    try:
        funds_data = yf.Ticker(ticker).funds_data
        if funds_data is None:
            return {}
        weightings = getattr(funds_data, "sector_weightings", None) or {}
        return {
            format_sector_label(key): float(weight)
            for key, weight in weightings.items()
            if weight and float(weight) > 0
        }
    except Exception:
        return {}


def fetch_ttm_dividend_per_share(ticker: str) -> float | None:
    try:
        dividends = yf.Ticker(ticker).dividends
        if dividends.empty:
            return None
        cutoff = dividends.index.max() - pd.Timedelta(days=365)
        ttm = float(dividends[dividends.index >= cutoff].sum())
        return ttm if ttm > 0 else None
    except Exception:
        return None


def resolve_etf_category(info: dict) -> str:
    category = info.get("category") or info.get("fundFamily")
    if category:
        return str(category)
    return "ETF"


def resolve_dividend_metrics(
    info: dict, ttm_dividend: float | None, current_price: float
) -> tuple[float, float]:
    annual_rate = 0.0
    yield_pct = 0.0

    if ttm_dividend and ttm_dividend > 0:
        annual_rate = ttm_dividend
        if current_price > 0:
            yield_pct = (ttm_dividend / current_price) * 100

    if yield_pct <= 0:
        raw_yield = info.get("yield")
        if raw_yield and float(raw_yield) > 0:
            raw_yield = float(raw_yield)
            yield_pct = raw_yield * 100 if raw_yield <= 1 else raw_yield
            annual_rate = current_price * (yield_pct / 100) if current_price > 0 else 0.0

    if yield_pct <= 0:
        dividend_yield = info.get("dividendYield")
        if dividend_yield and float(dividend_yield) > 0:
            dividend_yield = float(dividend_yield)
            yield_pct = dividend_yield * 100 if dividend_yield <= 1 else dividend_yield
            annual_rate = current_price * (yield_pct / 100) if current_price > 0 else 0.0

    if yield_pct <= 0:
        for key in ("dividendRate", "trailingAnnualDividendRate"):
            rate = info.get(key)
            if rate and float(rate) > 0 and current_price > 0:
                annual_rate = float(rate)
                yield_pct = (annual_rate / current_price) * 100
                break

    return yield_pct, annual_rate


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_ticker_metadata(ticker: str) -> dict:
    default = {
        "is_etf": False,
        "asset_type": "Stock",
        "sector": "Unknown",
        "etf_category": None,
        "sector_weightings": {},
        "ttm_dividend_per_share": None,
        "info": {},
    }
    try:
        info = yf.Ticker(ticker).info or {}
    except Exception:
        return default

    etf = is_etf(info)
    sector_weightings = fetch_etf_sector_weightings(ticker) if etf else {}
    ttm_dividend = fetch_ttm_dividend_per_share(ticker)

    if etf:
        category = resolve_etf_category(info)
        sector = category
        asset_type = "ETF"
    else:
        category = None
        sector = info.get("sector") or "Unknown"
        asset_type = "Stock"

    return {
        "is_etf": etf,
        "asset_type": asset_type,
        "sector": sector,
        "etf_category": category,
        "sector_weightings": sector_weightings,
        "ttm_dividend_per_share": ttm_dividend,
        "info": info,
    }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_current_prices(tickers: tuple[str, ...]) -> dict[str, float | None]:
    if not tickers:
        return {}

    prices: dict[str, float | None] = {}
    try:
        data = yf.download(
            tickers,
            period="1d",
            progress=False,
            group_by="ticker",
            auto_adjust=True,
        )
    except Exception:
        return {t: None for t in tickers}

    if len(tickers) == 1:
        ticker = tickers[0]
        try:
            close = data["Close"].dropna()
            prices[ticker] = float(close.iloc[-1]) if not close.empty else None
        except Exception:
            prices[ticker] = None
        return prices

    for ticker in tickers:
        try:
            close = data[ticker]["Close"].dropna()
            prices[ticker] = float(close.iloc[-1]) if not close.empty else None
        except Exception:
            prices[ticker] = None

    return prices


def normalize_dividend_yield(
    info: dict, ttm_dividend: float | None, current_price: float | None
) -> tuple[float, float]:
    if not current_price or current_price <= 0:
        return 0.0, 0.0
    return resolve_dividend_metrics(info, ttm_dividend, current_price)


def build_holdings(positions: pd.DataFrame) -> pd.DataFrame:
    if positions.empty:
        return pd.DataFrame(columns=HOLDINGS_COLUMNS)

    df = positions.copy()
    df["ticker"] = df["ticker"].astype(str).str.upper().str.strip()
    df["shares"] = pd.to_numeric(df["shares"], errors="coerce").fillna(0)
    df["purchase_price"] = pd.to_numeric(df["purchase_price"], errors="coerce").fillna(0)
    df = df.dropna(subset=["ticker"])
    df = df[(df["shares"] > 0) & (df["purchase_price"] > 0)]

    if df.empty:
        return pd.DataFrame(columns=HOLDINGS_COLUMNS)

    tickers = tuple(df["ticker"].unique().tolist())
    price_map = fetch_current_prices(tickers)
    metadata = {ticker: fetch_ticker_metadata(ticker) for ticker in tickers}

    df["current_price"] = pd.to_numeric(df["ticker"].map(price_map), errors="coerce").fillna(0)
    df["asset_type"] = df["ticker"].map(lambda t: metadata[t]["asset_type"])
    df["sector"] = df["ticker"].map(lambda t: metadata[t]["sector"])
    df["cost_basis"] = df["shares"] * df["purchase_price"]
    df["market_value"] = df["shares"] * df["current_price"]

    total_value = df["market_value"].sum()
    df["allocation_pct"] = (
        (df["market_value"] / total_value) * 100 if total_value > 0 else 0.0
    )

    df["unrealized_gain_loss"] = df["market_value"] - df["cost_basis"]
    df["gain_loss_pct"] = (
        ((df["current_price"] - df["purchase_price"]) / df["purchase_price"]) * 100
    ).where(df["purchase_price"] > 0, 0.0)

    dividend_yields = []
    annual_incomes = []
    for _, row in df.iterrows():
        meta = metadata[row["ticker"]]
        current_price = float(row["current_price"])
        yield_pct, annual_rate = normalize_dividend_yield(
            meta["info"],
            meta["ttm_dividend_per_share"],
            current_price or None,
        )
        dividend_yields.append(yield_pct)
        annual_incomes.append(row["shares"] * annual_rate if annual_rate > 0 else 0.0)

    df["dividend_yield_pct"] = dividend_yields
    df["annual_dividend_income"] = annual_incomes
    df["monthly_dividend_income"] = df["annual_dividend_income"] / 12

    return ensure_numeric(df, NUMERIC_HOLDINGS_COLUMNS).reset_index(drop=True)


def build_sector_allocation(holdings: pd.DataFrame) -> pd.DataFrame:
    exposure_df = build_sector_exposure_details(holdings)
    if exposure_df.empty:
        return pd.DataFrame(columns=["sector", "market_value", "allocation_pct"])
    return ensure_numeric(
        exposure_df[["sector", "market_value", "allocation_pct"]],
        NUMERIC_SECTOR_COLUMNS,
    )


def build_sector_exposure_details(holdings: pd.DataFrame) -> pd.DataFrame:
    if holdings.empty:
        return pd.DataFrame(
            columns=["sector", "market_value", "allocation_pct", "source_holdings"]
        )

    sector_values: dict[str, float] = {}
    sector_sources: dict[str, set[str]] = {}

    for _, row in holdings.iterrows():
        ticker = str(row["ticker"])
        meta = fetch_ticker_metadata(ticker)
        market_value = float(row["market_value"])
        if market_value <= 0:
            continue

        if meta["is_etf"] and meta["sector_weightings"]:
            for sector, weight in meta["sector_weightings"].items():
                sector_values[sector] = sector_values.get(sector, 0.0) + market_value * weight
                sector_sources.setdefault(sector, set()).add(ticker)
        else:
            sector = str(row["sector"])
            sector_values[sector] = sector_values.get(sector, 0.0) + market_value
            sector_sources.setdefault(sector, set()).add(ticker)

    if not sector_values:
        return pd.DataFrame(
            columns=["sector", "market_value", "allocation_pct", "source_holdings"]
        )

    total = sum(sector_values.values())
    rows = []
    for sector, value in sorted(sector_values.items(), key=lambda item: item[1], reverse=True):
        rows.append(
            {
                "sector": sector,
                "market_value": value,
                "allocation_pct": (value / total) * 100 if total > 0 else 0.0,
                "source_holdings": ", ".join(sorted(sector_sources[sector])),
            }
        )

    return ensure_numeric(
        pd.DataFrame(rows),
        ["market_value", "allocation_pct"],
    )


def interpret_hhi(hhi: float) -> str:
    if hhi < 1500:
        return "Well diversified"
    if hhi <= 2500:
        return "Moderately concentrated"
    return "Highly concentrated"


def get_hhi_style(hhi: float) -> tuple[str, str, str]:
    if hhi < 1500:
        return "#15803d", "risk-low", "Well diversified"
    if hhi <= 2500:
        return "#d97706", "risk-moderate", "Moderately concentrated"
    return "#b91c1c", "risk-high", "Highly concentrated"


def get_health_style(rating: str) -> tuple[str, str]:
    styles = {
        "Excellent": ("health-excellent", "score-excellent"),
        "Good": ("health-good", "score-good"),
        "Moderate": ("health-moderate", "score-moderate"),
        "Risky": ("health-risky", "score-risky"),
    }
    return styles.get(rating, ("health-moderate", "score-moderate"))


def get_score_style(score: float) -> str:
    if score >= 80:
        return "score-excellent"
    if score >= 60:
        return "score-good"
    if score >= 40:
        return "score-moderate"
    return "score-risky"


def compute_diversification_score(metrics: dict) -> float:
    hhi = metrics["hhi"]
    top_holding_pct = metrics["top_holding_pct"]
    num_holdings = metrics["num_holdings"]
    num_sectors = metrics["num_sectors"]

    hhi_score = max(0.0, min(100.0, (5000 - hhi) / 45))
    top_holding_score = max(0.0, min(100.0, (60 - top_holding_pct) / 0.45))
    holdings_score = max(0.0, min(100.0, num_holdings * 10))
    sectors_score = max(0.0, min(100.0, num_sectors * 12.5))

    return round(
        0.35 * hhi_score
        + 0.25 * top_holding_score
        + 0.20 * holdings_score
        + 0.20 * sectors_score,
        1,
    )


def build_portfolio_health(
    holdings: pd.DataFrame,
    sector_df: pd.DataFrame,
    totals: dict,
    metrics: dict,
) -> dict:
    if holdings.empty:
        return {"rating": "N/A", "score": 0, "strengths": [], "risks": []}

    score = metrics["diversification_score"]
    if score >= 80:
        rating = "Excellent"
    elif score >= 60:
        rating = "Good"
    elif score >= 40:
        rating = "Moderate"
    else:
        rating = "Risky"

    strengths: list[str] = []
    risks: list[str] = []

    if metrics["num_sectors"] >= 5:
        strengths.append(f"Diversified across {metrics['num_sectors']} sectors")
    if totals["total_annual_dividend"] > 0:
        strengths.append(
            f"Dividend income estimated at ${totals['total_annual_dividend']:,.0f}/year "
            f"(${totals['total_monthly_dividend']:,.0f}/month)"
        )
    if metrics["top_holding_pct"] <= 25:
        strengths.append("No single holding dominates the portfolio")
    if metrics["num_holdings"] >= 5:
        strengths.append(f"Spread across {metrics['num_holdings']} holdings")
    if metrics["hhi"] < 1500:
        strengths.append("Low concentration risk (HHI under 1500)")

    if not strengths:
        strengths.append("Portfolio tracking is active with live market data")

    top_holding = holdings.loc[holdings["allocation_pct"].idxmax()]
    if metrics["top_holding_pct"] >= 30:
        risks.append(
            f"{top_holding['ticker']} represents {metrics['top_holding_pct']:.0f}% of portfolio"
        )
    if not sector_df.empty:
        top_sector = sector_df.iloc[0]
        if top_sector["allocation_pct"] >= 40:
            risks.append(
                f"{top_sector['sector']} exposure is {top_sector['allocation_pct']:.0f}%"
            )
    if metrics["num_holdings"] < 3:
        risks.append("Very few holdings increases single-stock risk")
    if metrics["num_sectors"] < 4:
        risks.append(f"Limited sector breadth ({metrics['num_sectors']} sectors)")
    if metrics["hhi"] > 2500:
        risks.append("High concentration (HHI over 2500)")

    if not risks:
        risks.append("No major concentration risks detected")

    return {
        "rating": rating,
        "score": score,
        "strengths": strengths,
        "risks": risks,
    }


def compute_diversification_metrics(
    holdings: pd.DataFrame, sector_df: pd.DataFrame | None = None
) -> dict:
    if holdings.empty:
        return {
            "num_holdings": 0,
            "num_sectors": 0,
            "top_holding_pct": 0.0,
            "hhi": 0.0,
            "effective_holdings": 0.0,
            "diversification_score": 0.0,
            "hhi_interpretation": "Well diversified",
        }

    weights = holdings["allocation_pct"].fillna(0) / 100
    hhi = float((weights**2).sum() * 10000)
    effective = float(1 / (weights**2).sum()) if weights.sum() > 0 else 0.0
    num_sectors = (
        len(sector_df)
        if sector_df is not None and not sector_df.empty
        else holdings["sector"].nunique()
    )

    metrics = {
        "num_holdings": len(holdings),
        "num_sectors": num_sectors,
        "top_holding_pct": float(holdings["allocation_pct"].max()),
        "hhi": hhi,
        "effective_holdings": effective,
    }
    metrics["diversification_score"] = compute_diversification_score(metrics)
    metrics["hhi_interpretation"] = interpret_hhi(hhi)
    return metrics


def compute_portfolio_totals(holdings: pd.DataFrame) -> dict:
    if holdings.empty:
        return {
            "total_value": 0.0,
            "total_cost": 0.0,
            "total_gain": 0.0,
            "total_gain_pct": 0.0,
            "total_annual_dividend": 0.0,
            "total_monthly_dividend": 0.0,
            "weighted_avg_dividend_yield": 0.0,
        }

    total_value = float(holdings["market_value"].sum(skipna=True))
    total_cost = float(holdings["cost_basis"].sum(skipna=True))
    total_gain = total_value - total_cost
    total_gain_pct = (total_gain / total_cost * 100) if total_cost > 0 else 0.0
    total_annual_dividend = float(holdings["annual_dividend_income"].sum(skipna=True))
    total_monthly_dividend = total_annual_dividend / 12
    weighted_avg_yield = (
        (total_annual_dividend / total_value * 100) if total_value > 0 else 0.0
    )

    return {
        "total_value": total_value,
        "total_cost": total_cost,
        "total_gain": total_gain,
        "total_gain_pct": total_gain_pct,
        "total_annual_dividend": total_annual_dividend,
        "total_monthly_dividend": total_monthly_dividend,
        "weighted_avg_dividend_yield": weighted_avg_yield,
    }


def build_excel_export(
    positions: pd.DataFrame,
    holdings: pd.DataFrame,
    sector_df: pd.DataFrame,
    totals: dict,
    metrics: dict,
) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        positions.to_excel(writer, sheet_name="Positions", index=False)
        holdings.to_excel(writer, sheet_name="Holdings Detail", index=False)
        sector_df.to_excel(writer, sheet_name="Sector Allocation", index=False)

        dividend_df = holdings[
            [
                "ticker",
                "asset_type",
                "sector",
                "shares",
                "market_value",
                "dividend_yield_pct",
                "annual_dividend_income",
            ]
        ].copy()
        dividend_df.to_excel(writer, sheet_name="Dividend Analysis", index=False)

        summary = pd.DataFrame(
            [
                {"Metric": "Total Portfolio Value", "Value": totals["total_value"]},
                {"Metric": "Total Cost Basis", "Value": totals["total_cost"]},
                {"Metric": "Total Unrealized Gain/Loss", "Value": totals["total_gain"]},
                {"Metric": "Total Gain/Loss %", "Value": totals["total_gain_pct"]},
                {
                    "Metric": "Total Annual Dividend Income",
                    "Value": totals["total_annual_dividend"],
                },
                {
                    "Metric": "Estimated Monthly Dividend Income",
                    "Value": totals["total_monthly_dividend"],
                },
                {
                    "Metric": "Weighted Avg Dividend Yield %",
                    "Value": totals["weighted_avg_dividend_yield"],
                },
                {"Metric": "Number of Holdings", "Value": metrics["num_holdings"]},
                {"Metric": "Number of Sectors", "Value": metrics["num_sectors"]},
                {"Metric": "Top Holding %", "Value": metrics["top_holding_pct"]},
                {"Metric": "HHI (concentration)", "Value": metrics["hhi"]},
                {
                    "Metric": "Diversification Score",
                    "Value": metrics["diversification_score"],
                },
                {
                    "Metric": "Effective Number of Holdings",
                    "Value": metrics["effective_holdings"],
                },
            ]
        )
        summary.to_excel(writer, sheet_name="Portfolio Summary", index=False)

    return buffer.getvalue()


def init_session_state() -> None:
    if "positions" not in st.session_state:
        st.session_state.positions = load_portfolio()


def render_portfolio_table(positions: pd.DataFrame) -> None:
    if positions.empty:
        st.info("Your portfolio is empty. Add your first stock using the form above.")
        return

    header = st.columns([2, 2, 2, 1])
    header[0].markdown("**Ticker**")
    header[1].markdown("**Shares**")
    header[2].markdown("**Purchase Price**")
    header[3].markdown("**Action**")
    st.divider()

    for index, row in positions.iterrows():
        cols = st.columns([2, 2, 2, 1])
        cols[0].write(row["ticker"])
        cols[1].write(f"{row['shares']:,.4f}")
        cols[2].write(f"${row['purchase_price']:,.2f}")
        if cols[3].button("Delete", key=f"delete_{index}", type="secondary"):
            remove_position(index)
            st.rerun()


def format_currency(value: float) -> str:
    return f"${value:,.2f}" if pd.notna(value) else "N/A"


def format_percent(value: float) -> str:
    return f"{value:.2f}%" if pd.notna(value) else "N/A"


def section_heading(title: str, caption: str | None = None) -> None:
    st.markdown(f'<div class="section-heading">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def style_plotly_figure(fig, height: int = CHART_HEIGHT) -> object:
    fig.update_layout(
        height=height,
        margin=CHART_THEME["margin"],
        paper_bgcolor=CHART_THEME["paper_bgcolor"],
        plot_bgcolor=CHART_THEME["plot_bgcolor"],
        font=dict(
            family=CHART_THEME["font_family"],
            color=CHART_THEME["font_color"],
            size=12,
        ),
        title=dict(font=dict(size=15, color=CHART_THEME["title_color"])),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, x=0),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#f1f5f9", zeroline=False)
    return fig


def get_health_badge_class(rating: str) -> str:
    return {
        "Excellent": "health-badge-excellent",
        "Good": "health-badge-good",
        "Moderate": "health-badge-moderate",
        "Risky": "health-badge-risky",
    }.get(rating, "health-badge-moderate")


def get_portfolio_risk_level(metrics: dict) -> tuple[str, str]:
    hhi = metrics["hhi"]
    if hhi < 1500:
        return "Low Risk", "risk-badge-low"
    if hhi <= 2500:
        return "Moderate Risk", "risk-badge-moderate"
    return "High Risk", "risk-badge-high"


def build_concentration_warnings(
    holdings: pd.DataFrame,
    metrics: dict,
    sector_df: pd.DataFrame,
) -> list[dict[str, str]]:
    warnings: list[dict[str, str]] = []

    if metrics["top_holding_pct"] >= 30:
        top_ticker = str(holdings.loc[holdings["allocation_pct"].idxmax(), "ticker"])
        level = "high" if metrics["top_holding_pct"] >= 45 else "medium"
        warnings.append(
            {
                "level": level,
                "title": "Single-stock concentration",
                "message": (
                    f"{top_ticker} represents {metrics['top_holding_pct']:.0f}% of your "
                    "portfolio. Consider trimming or adding positions to reduce reliance "
                    "on one name."
                ),
            }
        )

    if not sector_df.empty:
        top_sector = sector_df.iloc[0]
        if top_sector["allocation_pct"] >= 40:
            level = "high" if top_sector["allocation_pct"] >= 55 else "medium"
            warnings.append(
                {
                    "level": level,
                    "title": "Sector concentration",
                    "message": (
                        f"{top_sector['sector']} exposure is "
                        f"{top_sector['allocation_pct']:.0f}% of your portfolio after "
                        "adjusting ETF holdings."
                    ),
                }
            )

    if metrics["hhi"] > 2500:
        warnings.append(
            {
                "level": "high",
                "title": "High concentration index",
                "message": (
                    f"Your HHI is {metrics['hhi']:.0f}, indicating a highly concentrated "
                    "portfolio. Spreading investments across more holdings may lower risk."
                ),
            }
        )
    elif metrics["hhi"] > 1500 and not any(w["title"] == "Single-stock concentration" for w in warnings):
        warnings.append(
            {
                "level": "medium",
                "title": "Moderate concentration",
                "message": (
                    f"Your HHI is {metrics['hhi']:.0f}. Monitor position sizes to avoid "
                    "over-concentration."
                ),
            }
        )

    if metrics["num_holdings"] < 3:
        warnings.append(
            {
                "level": "medium",
                "title": "Limited holdings",
                "message": (
                    f"You hold only {metrics['num_holdings']} positions. Adding more "
                    "holdings can improve diversification."
                ),
            }
        )

    return warnings


def return_color_style(value: float) -> str:
    if pd.isna(value) or value == 0:
        return "color: #64748b; font-weight: 600"
    if value > 0:
        return "color: #15803d; font-weight: 600"
    return "color: #b91c1c; font-weight: 600"


def render_colored_metric(
    label: str,
    value: str,
    numeric_value: float | None = None,
    *,
    subtitle: str | None = None,
) -> None:
    if numeric_value is None:
        css_class = "metric-neutral"
    elif numeric_value > 0:
        css_class = "metric-positive"
    elif numeric_value < 0:
        css_class = "metric-negative"
    else:
        css_class = "metric-neutral"

    subtitle_html = (
        f'<div class="metric-subtitle">{subtitle}</div>' if subtitle else ""
    )
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="{css_class}">{value}</div>'
        f"{subtitle_html}"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_score_metric(label: str, value: str, score: float) -> None:
    score_class = get_score_style(score)
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="{score_class}">{value}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_hhi_metric(hhi: float) -> None:
    color, badge_class, label = get_hhi_style(hhi)
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">Concentration (HHI)</div>'
        f'<div style="color: {color}; font-size: 1.65rem; font-weight: 700;">{hhi:.0f}</div>'
        f'<span class="pill-badge {badge_class}">{label}</span>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_effective_holdings_metric(effective: float) -> None:
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">Effective Holdings</div>'
        f'<div class="metric-neutral">{effective:.1f}</div>'
        f'<div class="metric-subtitle">Behaves like ~{effective:.1f} equal-weight positions.</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def format_sector_exposure_table(sector_exposure_df: pd.DataFrame) -> pd.DataFrame:
    display = sector_exposure_df.copy()
    display["market_value"] = display["market_value"].apply(format_currency)
    display["allocation_pct"] = display["allocation_pct"].apply(format_percent)
    return display.rename(
        columns={
            "sector": "Sector",
            "market_value": "Market Value",
            "allocation_pct": "Allocation",
            "source_holdings": "Holdings",
        }
    )


def group_small_sectors(sector_df: pd.DataFrame, threshold: float = 3.0) -> pd.DataFrame:
    df = sector_df.copy()
    total = df["market_value"].sum()
    if total <= 0:
        return df
    pcts = df["market_value"] / total * 100
    small = pcts < threshold
    if not small.any():
        return df
    other_value = df.loc[small, "market_value"].sum()
    result = df.loc[~small].copy()
    other_row = pd.DataFrame([{
        "sector": "Other",
        "market_value": other_value,
        "allocation_pct": pcts[small].sum(),
    }])
    return pd.concat([result, other_row], ignore_index=True)


def format_sector_table(sector_df: pd.DataFrame) -> pd.DataFrame:
    display = sector_df.copy()
    display["market_value"] = display["market_value"].apply(format_currency)
    display["allocation_pct"] = display["allocation_pct"].apply(format_percent)
    return display.rename(
        columns={
            "sector": "Sector",
            "market_value": "Market Value",
            "allocation_pct": "Allocation %",
        }
    )


def format_dividend_table(holdings: pd.DataFrame) -> pd.DataFrame:
    display = holdings[
        [
            "ticker",
            "asset_type",
            "sector",
            "shares",
            "market_value",
            "dividend_yield_pct",
            "annual_dividend_income",
            "monthly_dividend_income",
        ]
    ].copy()
    display["market_value"] = display["market_value"].apply(format_currency)
    display["dividend_yield_pct"] = display["dividend_yield_pct"].apply(format_percent)
    display["annual_dividend_income"] = display["annual_dividend_income"].apply(
        format_currency
    )
    display["monthly_dividend_income"] = display["monthly_dividend_income"].apply(
        format_currency
    )
    return display.rename(
        columns={
            "ticker": "Ticker",
            "asset_type": "Type",
            "sector": "Sector / ETF Category",
            "shares": "Shares",
            "market_value": "Market Value",
            "dividend_yield_pct": "Dividend Yield",
            "annual_dividend_income": "Annual Dividend Income",
            "monthly_dividend_income": "Monthly Dividend Income",
        }
    )


def format_holdings_table(holdings: pd.DataFrame) -> pd.DataFrame:
    display = holdings.copy()
    display["current_price"] = display["current_price"].apply(format_currency)
    display["purchase_price"] = display["purchase_price"].apply(format_currency)
    display["market_value"] = display["market_value"].apply(format_currency)
    display["cost_basis"] = display["cost_basis"].apply(format_currency)
    display["unrealized_gain_loss"] = display["unrealized_gain_loss"].apply(format_currency)
    display["allocation_pct"] = display["allocation_pct"].apply(format_percent)
    display["gain_loss_pct"] = display["gain_loss_pct"].apply(format_percent)
    display["dividend_yield_pct"] = display["dividend_yield_pct"].apply(format_percent)
    display["annual_dividend_income"] = display["annual_dividend_income"].apply(
        format_currency
    )
    return display.rename(
        columns={
            "ticker": "Ticker",
            "asset_type": "Type",
            "sector": "Sector / ETF Category",
            "shares": "Shares",
            "purchase_price": "Purchase Price",
            "current_price": "Current Price",
            "market_value": "Market Value",
            "allocation_pct": "Allocation %",
            "cost_basis": "Cost Basis",
            "unrealized_gain_loss": "Unrealized G/L",
            "gain_loss_pct": "Gain/Loss %",
            "dividend_yield_pct": "Dividend Yield",
            "annual_dividend_income": "Annual Dividend Income",
        }
    )


def format_holdings_table_styled(holdings: pd.DataFrame):
    display = holdings[HOLDINGS_DISPLAY_COLUMNS].rename(columns=HOLDINGS_COLUMN_LABELS)

    return (
        display.style.format(
            {
                "Shares": "{:,.2f}",
                "Purchase Price": "${:,.2f}",
                "Current Price": "${:,.2f}",
                "Market Value": "${:,.2f}",
                "Cost Basis": "${:,.2f}",
                "Unrealized Gain/Loss": "${:,.2f}",
                "Allocation": "{:.2f}%",
                "Gain/Loss": "{:.2f}%",
                "Dividend Yield": "{:.2f}%",
                "Annual Dividend Income": "${:,.2f}",
                "Monthly Dividend Income": "${:,.2f}",
            },
            na_rep="—",
        )
        .map(return_color_style, subset=["Unrealized Gain/Loss", "Gain/Loss"])
    )


def render_compact_health_card(health: dict, metrics: dict) -> None:
    health_class, score_class = get_health_style(health["rating"])
    health_badge = get_health_badge_class(health["rating"])
    risk_label, risk_badge = get_portfolio_risk_level(metrics)
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">Portfolio Health</div>'
        f'<div class="{health_class}">{health["rating"]}</div>'
        f'<div class="badge-row">'
        f'<span class="pill-badge {health_badge}">{health["rating"]}</span>'
        f'<span class="pill-badge {risk_badge}">{risk_label}</span>'
        f"</div>"
        f'<div class="metric-subtitle">Score '
        f'<span class="{score_class}">{health["score"]:.0f}/100</span></div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_concentration_warnings(warnings: list[dict[str, str]]) -> None:
    if not warnings:
        st.markdown(
            '<div class="warning-card" style="border-left-color:#16a34a;background:#f0fdf4;">'
            '<div class="warning-title">Concentration outlook</div>'
            '<p class="warning-text" style="padding-left:0;">'
            "No major concentration warnings at this time."
            "</p></div>",
            unsafe_allow_html=True,
        )
        return

    for warning in warnings:
        css_class = (
            "warning-card-high" if warning["level"] == "high" else "warning-card-medium"
        )
        st.markdown(
            f'<div class="warning-card {css_class}">'
            f'<div class="warning-title">{warning["title"]}</div>'
            f'<p class="warning-text">{warning["message"]}</p>'
            f"</div>",
            unsafe_allow_html=True,
        )


def render_key_risks_card(health: dict) -> None:
    if not health["risks"]:
        return
    risks_html = "".join(f"<li>{item}</li>" for item in health["risks"])
    st.markdown(
        f"""
        <div class="health-card">
            <div class="health-title">Watchlist</div>
            <ul class="health-list">{risks_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_holdings_chart(holdings: pd.DataFrame) -> None:
    top_n = holdings.nlargest(min(10, len(holdings)), "market_value")
    fig = px.bar(
        top_n,
        x="ticker",
        y="market_value",
        text=top_n["allocation_pct"].apply(lambda x: f"{x:.1f}%"),
        title="Top Holdings",
        labels={"ticker": "", "market_value": "Value ($)"},
        color_discrete_sequence=["#2563eb"],
    )
    fig.update_traces(textposition="outside")
    st.plotly_chart(style_plotly_figure(fig), use_container_width=True)


def render_diversification_section(metrics: dict) -> None:
    div_cols = st.columns(4)
    with div_cols[0]:
        render_score_metric(
            "Diversification Score",
            f"{metrics['diversification_score']:.0f}/100",
            metrics["diversification_score"],
        )
    div_cols[1].metric(
        "Largest Holding",
        f"{metrics['top_holding_pct']:.1f}%",
        help=METRIC_TOOLTIPS["largest_holding"],
    )
    with div_cols[2]:
        render_effective_holdings_metric(metrics["effective_holdings"])
    with div_cols[3]:
        render_hhi_metric(metrics["hhi"])


def render_pie_chart(
    df: pd.DataFrame,
    names_col: str,
    values_col: str,
    title: str,
    height: int = CHART_HEIGHT,
) -> None:
    chart_df = df.dropna(subset=[values_col]).copy()
    if chart_df.empty or chart_df[values_col].sum() <= 0:
        st.warning("Not enough data to display this chart.")
        return

    fig = px.pie(
        chart_df,
        names=names_col,
        values=values_col,
        title=title,
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(style_plotly_figure(fig, height=height), use_container_width=True)


def main() -> None:
    st.set_page_config(
        page_title="Portfolio Tracker",
        page_icon="📊",
        layout="wide",
    )
    st.markdown(CARD_STYLE, unsafe_allow_html=True)
    init_session_state()

    positions = st.session_state.positions
    holdings = build_holdings(positions)
    sector_exposure_df = build_sector_exposure_details(holdings)
    sector_df = build_sector_allocation(holdings)
    totals = compute_portfolio_totals(holdings)
    metrics = compute_diversification_metrics(holdings, sector_df)
    health = build_portfolio_health(holdings, sector_df, totals, metrics)

    with st.sidebar:
        st.header("Portfolio")
        st.caption("Live prices · Dividends · Diversification")
        if st.button("Refresh Prices", use_container_width=True, type="primary"):
            fetch_ticker_metadata.clear()
            fetch_current_prices.clear()
            st.rerun()

        if not holdings.empty:
            excel_data = build_excel_export(
                positions, holdings, sector_df, totals, metrics
            )
            st.download_button(
                label="Export to Excel",
                data=excel_data,
                file_name="portfolio_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

        st.divider()
        st.markdown("**Quick Stats**")
        st.write(f"Holdings: **{metrics['num_holdings']}**")
        st.write(f"Sectors: **{metrics['num_sectors']}**")

    st.title("Portfolio Tracker")
    st.caption("Manage positions below, then review performance by tab.")

    with st.container(border=True):
        st.subheader("Add Position")
        with st.form("add_stock_form", clear_on_submit=True):
            col_ticker, col_shares, col_price = st.columns(3)
            ticker_input = col_ticker.text_input(
                "Ticker",
                placeholder="e.g. AAPL",
                help="The stock symbol shown on your brokerage app.",
            )
            shares_input = col_shares.number_input(
                "Shares",
                min_value=0.0,
                step=1.0,
                format="%.4f",
                help="How many shares you own.",
            )
            price_input = col_price.number_input(
                "Purchase Price ($)",
                min_value=0.0,
                step=0.01,
                format="%.2f",
                help="The price you paid per share.",
            )
            add_clicked = st.form_submit_button(
                "Add Position", use_container_width=True, type="primary"
            )

    if add_clicked:
        error = add_position(ticker_input, shares_input, price_input)
        if error:
            st.error(error)
        else:
            st.success(f"Added {ticker_input.strip().upper()} to your portfolio.")
            st.rerun()

    with st.container(border=True):
        st.subheader("Positions")
        render_portfolio_table(positions)

    if holdings.empty:
        st.info("Add your first position using the form above to see your dashboard, analytics, and dividend data.")
        return

    tab_dashboard, tab_analytics, tab_dividends, tab_holdings = st.tabs(
        ["Dashboard", "Analytics", "Dividends", "Holdings"]
    )

    concentration_warnings = build_concentration_warnings(
        holdings, metrics, sector_df
    )

    with tab_dashboard:
        cards = st.columns(4)
        with cards[0]:
            st.metric(
                "Portfolio Value",
                f"${totals['total_value']:,.2f}",
                help=METRIC_TOOLTIPS["total_value"],
            )
        with cards[1]:
            render_colored_metric(
                "Gain/Loss %",
                f"{totals['total_gain_pct']:.2f}%",
                totals["total_gain_pct"],
            )
        with cards[2]:
            st.metric(
                "Annual Dividend Income",
                f"${totals['total_annual_dividend']:,.2f}",
                help=METRIC_TOOLTIPS["annual_dividend"],
            )
        with cards[3]:
            render_compact_health_card(health, metrics)

        chart_left, chart_right = st.columns(2, gap="medium")
        with chart_left:
            render_pie_chart(
                holdings,
                "ticker",
                "market_value",
                "Portfolio Allocation",
            )
        with chart_right:
            render_top_holdings_chart(holdings)

        section_heading("Concentration Alerts")
        render_concentration_warnings(concentration_warnings)

        section_heading("Watchlist")
        render_key_risks_card(health)

    with tab_analytics:
        render_pie_chart(
            group_small_sectors(sector_df),
            "sector",
            "market_value",
            "Sector Allocation",
            height=500,
        )

        render_diversification_section(metrics)

        with st.expander("View sector details"):
            st.dataframe(
                format_sector_exposure_table(sector_exposure_df),
                use_container_width=True,
                hide_index=True,
            )

    with tab_dividends:
        section_heading("Income Overview")
        d1, d2, d3 = st.columns(3)
        d1.metric(
            "Annual Dividend Income",
            f"${totals['total_annual_dividend']:,.2f}",
            help=METRIC_TOOLTIPS["annual_dividend"],
        )
        d2.metric(
            "Monthly Dividend Income",
            f"${totals['total_monthly_dividend']:,.2f}",
            help=METRIC_TOOLTIPS["monthly_dividend"],
        )
        d3.metric(
            "Weighted Avg Dividend Yield",
            f"{totals['weighted_avg_dividend_yield']:.2f}%",
            help=METRIC_TOOLTIPS["dividend_yield"],
        )

        income_chart = holdings[holdings["annual_dividend_income"] > 0]
        if income_chart.empty:
            st.info("No dividend-paying holdings detected in the current portfolio.")
        else:
            chart_cols = st.columns(2, gap="medium")
            with chart_cols[0]:
                annual_fig = px.bar(
                    income_chart,
                    x="ticker",
                    y="annual_dividend_income",
                    title="Annual Income by Holding",
                    labels={"ticker": "", "annual_dividend_income": "Income ($)"},
                    color_discrete_sequence=["#0d9488"],
                )
                st.plotly_chart(style_plotly_figure(annual_fig), use_container_width=True)
            with chart_cols[1]:
                monthly_fig = px.bar(
                    income_chart,
                    x="ticker",
                    y="monthly_dividend_income",
                    title="Monthly Income by Holding",
                    labels={"ticker": "", "monthly_dividend_income": "Income ($)"},
                    color_discrete_sequence=["#2563eb"],
                )
                st.plotly_chart(style_plotly_figure(monthly_fig), use_container_width=True)

    with tab_holdings:
        section_heading(
            "All Holdings",
            "Performance, allocation, and dividend estimates per position.",
        )
        st.dataframe(
            format_holdings_table_styled(holdings),
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
