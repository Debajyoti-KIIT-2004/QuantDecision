from datetime import datetime, timedelta

import yfinance as yf


def fetch_stock_data(symbol, days=60):
    """
    Fetch historical NSE stock data using yfinance.

    Parameters
    ----------
    symbol : str
        NSE stock symbol, with or without the .NS suffix.

    days : int
        Number of calendar days of historical data to fetch.

    Returns
    -------
    tuple
        (normalized_symbol, historical_data)
    """

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    end = datetime.now()
    start = end - timedelta(days=days)

    ticker = yf.Ticker(symbol)
    data = ticker.history(
        start=start,
        end=end
    )

    return symbol, data
