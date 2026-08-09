import pandas as pd


def prepare_display_table(data):
    """Prepare recent stock data for display in the dashboard."""

    df = data.copy()

    df.index = pd.to_datetime(df.index).strftime("%d-%b-%y")

    df["Return %"] = (
        df["Close"].pct_change() * 100
    ).round(2)

    df["Volume (M)"] = (
        df["Volume"] / 1_000_000
    ).round(2)

    df["SMA-10"] = (
        df["Close"]
        .rolling(10)
        .mean()
        .round(2)
    )

    df_clean = df[
        [
            "Open",
            "High",
            "Low",
            "Close",
            "Volume (M)",
            "Return %",
            "SMA-10",
        ]
    ].round(2)

    return df_clean


def calculate_metrics(data):
    """Calculate core performance and risk metrics."""

    data = data.copy()

    data["Returns"] = data["Close"].pct_change()

    total_return = (
        data["Close"].iloc[-1]
        / data["Close"].iloc[0]
        - 1
    ) * 100

    volatility = (
        data["Returns"].std()
        * (252 ** 0.5)
        * 100
    )

    avg_volume = data["Volume"].mean()

    data["SMA20"] = (
        data["Close"]
        .rolling(20)
        .mean()
    )

    sma_20 = data["SMA20"].iloc[-1]

    return data, {
        "total_return": total_return,
        "volatility": volatility,
        "avg_volume": avg_volume,
        "sma_20": sma_20,
    }


def investment_signal(data):
    """Generate a simple SMA + momentum based signal."""

    latest = data.iloc[-1]

    if pd.isna(latest["SMA20"]):
        return (
            "HOLD",
            "Not enough data to determine trend."
        )

    if (
        latest["Close"] > latest["SMA20"]
        and latest["Returns"] > 0
    ):
        return (
            "BUY",
            "Price above SMA with positive momentum."
        )

    elif (
        latest["Close"] < latest["SMA20"]
        and latest["Returns"] < 0
    ):
        return (
            "SELL",
            "Price below SMA with negative momentum."
        )

    else:
        return (
            "HOLD",
            "Price near trend line. Market is indecisive."
        )


def decision_summary(stats):
    """
    Provide high-level investment context.

    This is an analytical summary and not financial advice.
    """

    if (
        stats["total_return"] > 5
        and stats["volatility"] < 25
    ):
        return (
            "Bullish",
            "Uptrend with controlled volatility"
        )

    elif stats["total_return"] < -5:
        return (
            "Bearish",
            "Sustained downside momentum"
        )

    elif stats["volatility"] > 35:
        return (
            "High Risk",
            "Large price swings detected"
        )

    else:
        return (
            "Neutral",
            "No strong directional bias"
        )

def compare_stocks(stock_data):
    """
    Compare stocks using already-fetched market data.

    Parameters
    ----------
    stock_data : list
        List of tuples containing:
        (normalized_symbol, DataFrame)

    Returns
    -------
    pandas.DataFrame
        Comparison metrics for the supplied stocks.
    """

    rows = []

    for symbol, data in stock_data:

        if data.empty:
            continue

        data = data.copy()

        data["Returns"] = data["Close"].pct_change()

        rows.append(
            {
                "Stock": symbol.replace(".NS", ""),
                "Total Return (%)": round(
                    (
                        data["Close"].iloc[-1]
                        / data["Close"].iloc[0]
                        - 1
                    ) * 100,
                    2
                ),
                "Volatility (%)": round(
                    data["Returns"].std()
                    * (252 ** 0.5)
                    * 100,
                    2
                ),
                "Last Price (₹)": round(
                    data["Close"].iloc[-1],
                    2
                )
            }
        )

    return pd.DataFrame(rows)
