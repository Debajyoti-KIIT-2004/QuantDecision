import matplotlib
matplotlib.use("Agg")
from flask import Flask, request, render_template_string
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import io, base64
from datetime import datetime, timedelta

app = Flask(__name__)

def fetch_stock_data(symbol, days=60):
    if not symbol.endswith(".NS"):
        symbol += ".NS"
    end = datetime.now()
    start = end - timedelta(days=days)
    ticker = yf.Ticker(symbol)
    data = ticker.history(start=start, end=end)
    return symbol, data

# Data Cleaning
def prepare_display_table(data):
    df = data.copy()
    df.index = pd.to_datetime(df.index).strftime("%d-%b-%y")
    df["Return %"] = (df["Close"].pct_change() * 100).round(2)
    df["Volume (M)"] = (df["Volume"] / 1_000_000).round(2)
    df["SMA-10"] = df["Close"].rolling(10).mean().round(2)
    df_clean = df[[
        "Open",
        "High",
        "Low",
        "Close",
        "Volume (M)",
        "Return %",
        "SMA-10"
    ]].round(2)
    return df_clean

def calculate_metrics(data):
    data = data.copy()
    data["Returns"] = data["Close"].pct_change()
    total_return = (data["Close"].iloc[-1] / data["Close"].iloc[0] - 1) * 100
    volatility = data["Returns"].std() * (252 ** 0.5) * 100
    avg_volume = data["Volume"].mean()
    data["SMA20"] = data["Close"].rolling(20).mean()
    sma_20 = data["SMA20"].iloc[-1]
    return data, {
        "total_return": total_return,
        "volatility": volatility,
        "avg_volume": avg_volume,
        "sma_20": sma_20
    }

def investment_signal(data):
    latest = data.iloc[-1]
    if pd.isna(latest["SMA20"]):
        return "HOLD", "Not enough data to determine trend."
    if latest["Close"] > latest["SMA20"] and latest["Returns"] > 0:
        return "BUY", "Price above SMA with positive momentum."
    elif latest["Close"] < latest["SMA20"] and latest["Returns"] < 0:
        return "SELL", "Price below SMA with negative momentum."
    else:
        return "HOLD", "Price near trend line. Market is indecisive."
    
def decision_summary(stats):
    """
    High-level investment context (NOT financial advice)
    """
    if stats["total_return"] > 5 and stats["volatility"] < 25:
        return "Bullish", "Uptrend with controlled volatility"
    elif stats["total_return"] < -5:
        return "Bearish", "Sustained downside momentum"
    elif stats["volatility"] > 35:
        return "High Risk", "Large price swings detected"
    else:
        return "Neutral", "No strong directional bias"

def compare_stocks(symbols):
    rows = []
    for sym in symbols:
        sym, data = fetch_stock_data(sym)
        if data.empty:
            continue
        data["Returns"] = data["Close"].pct_change()
        rows.append({
            "Stock": sym.replace(".NS", ""),
            "Total Return (%)": round(
                (data["Close"].iloc[-1] / data["Close"].iloc[0] - 1) * 100, 2
            ),
            "Volatility (%)": round(
                data["Returns"].std() * (252 ** 0.5) * 100, 2
            ),
            "Last Price (₹)": round(data["Close"].iloc[-1], 2)
        })
    return pd.DataFrame(rows)

import matplotlib.dates as mdates

def generate_dashboard(data):
    fig, axs = plt.subplots(2, 2, figsize=(12, 8))
    locator = mdates.AutoDateLocator(minticks=5, maxticks=8)
    formatter = mdates.DateFormatter('%d %b')

    axs[0, 0].plot(data.index, data["Close"], linewidth=2)
    axs[0, 0].set_title("Closing Price", fontsize=11)
    axs[0, 0].grid(True, alpha=0.3)

    axs[0, 0].xaxis.set_major_locator(locator)
    axs[0, 0].xaxis.set_major_formatter(formatter)

    axs[0, 1].bar(data.index, data["Volume"], width=0.8)
    axs[0, 1].set_title("Volume", fontsize=11)

    axs[0, 1].xaxis.set_major_locator(locator)
    axs[0, 1].xaxis.set_major_formatter(formatter)

    axs[1, 0].plot(data.index, data["Returns"] * 100, linewidth=1.8)
    axs[1, 0].axhline(0, linestyle="--", linewidth=1, alpha=0.6)
    axs[1, 0].set_title("Daily Returns (%)", fontsize=11)

    axs[1, 0].xaxis.set_major_locator(locator)
    axs[1, 0].xaxis.set_major_formatter(formatter)

    axs[1, 1].plot(data.index, data["Close"], label="Close", linewidth=2)
    axs[1, 1].plot(data.index, data["SMA20"], label="SMA 20", linewidth=2)
    axs[1, 1].set_title("Price vs SMA", fontsize=11)
    axs[1, 1].legend(fontsize=9)

    axs[1, 1].xaxis.set_major_locator(locator)
    axs[1, 1].xaxis.set_major_formatter(formatter)

    for ax in axs.flat:
        ax.tick_params(axis="x", rotation=30, labelsize=9)
        ax.tick_params(axis="y", labelsize=9)

    plt.tight_layout()
    img = io.BytesIO()
    fig.savefig(img, format="png", dpi=120)
    img.seek(0)
    plt.close(fig)
    return base64.b64encode(img.read()).decode()
# Routes
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        symbols = request.form.get("symbol", "").upper().replace(" ", "").split(",")

        if not symbols or symbols == [""]:
            return render_template_string(
                UPLOAD_FREE_INDEX,
                error="Enter at least one valid symbol"
            )

        analyses = []

        for sym in symbols:
            symbol, data = fetch_stock_data(sym)

            if data.empty:
                continue

            
            data, stats = calculate_metrics(data)

            
            signal, reason = investment_signal(data)

            
            summary, summary_reason = decision_summary(stats)

            
            plot_url = generate_dashboard(data)

            
            clean_table = prepare_display_table(data)
            table_html = clean_table.tail(10).to_html(
                classes="table", justify="center"
            )
            analyses.append({
    "symbol": symbol.replace(".NS", ""),
    "stats": stats,
    "plot_url": plot_url,
    "table_html": table_html,
    "signal": signal,
    "reason": reason,
    "summary": summary,
    "summary_reason": summary_reason
})

            

        if not analyses:
            return render_template_string(
                UPLOAD_FREE_INDEX,
                error="No valid NSE symbols found"
            )

        
        comparison_df = compare_stocks(symbols)
        comparison_html = comparison_df.to_html(
            classes="table", index=False, justify="center"
        )

        return render_template_string(
            HTML_TEMPLATE,
            analyses=analyses,
            comparison_html=comparison_html
        )

    return render_template_string(UPLOAD_FREE_INDEX)

UPLOAD_FREE_INDEX = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Market Analyzer</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: Inter, system-ui, -apple-system;
  background: #000;
  color: #fff;
  height: 100vh;
  position: relative;
  overflow: hidden;
}

/*  HERO */
.hero {
  max-width: 1100px;
  margin: 0 auto;
  padding: 120px 48px;
  position: relative;
  z-index: 2;
}

.hero h1 {
  font-size: 64px;
  font-weight: 700;
  line-height: 1.05;
  letter-spacing: -0.03em;
  max-width: 900px;
}

.hero p {
  margin-top: 24px;
  font-size: 18px;
  color: #9ca3af;
  max-width: 560px;
  line-height: 1.6;
}

/*  INPUT  */
.input-row {
  margin-top: 36px;
  display: flex;
  gap: 12px;
  max-width: 520px;
}

.input-row input {
  flex: 1;
  background: #0a0a0a;
  border: 1px solid #222;
  color: #fff;
  padding: 14px 16px;
  font-size: 15px;
  border-radius: 10px;
}

.input-row input::placeholder {
  color: #6b7280;
}

.input-row input:focus {
  outline: none;
  border-color: #6366f1;
}

.input-row button {
  background: #fff;
  color: #000;
  padding: 14px 18px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 10px;
  border: none;
  cursor: pointer;
}

/*  ERROR  */
.error {
  margin-top: 12px;
  color: #ef4444;
  font-size: 14px;
}


/* REAL DASHBOARD BACKGROUND IMAGE  */
.dashboard {
  position: absolute;
  right: -260px;
  bottom: -160px;
  width: 1100px;
  max-width: none;
  transform: rotate(-8deg);
  opacity: 0.45;
  pointer-events: none;
  z-index: 1;
  filter: blur(0.4px);
}

/* Ensure hero stays on top */
.hero {
  position: relative;
  z-index: 2;
}

/* Anchor absolute positioning */
body {
  position: relative;
  overflow: hidden;
}

.mock-ui {
  background: #0f1117;
  border-radius: 14px;
  border: 1px solid #22242a;
  height: 100%;
  box-shadow: 0 40px 80px rgba(0,0,0,0.6);
}

.mock-header {
  height: 44px;
  border-bottom: 1px solid #22242a;
  background: #0b0d12;
}

.mock-content {
  padding: 24px;
}

.line {
  height: 14px;
  background: #1f2937;
  border-radius: 6px;
  margin-bottom: 14px;
}

.line.short {
  width: 60%;
}

/*  Entrance animations  */
@keyframes fadeUp {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero h1,
.hero p,
.input-row {
  animation: fadeUp 0.6s ease forwards;
}

</style>
</head>

<body>

<! HERO >
<div class="hero">
  <h1>
    QuantDecision<br>
    Data-Driven Stock Analysis
  </h1>

  <p>
    Analyze, compare, and evaluate NSE stocks using
    professional-grade metrics and momentum signals.
  </p>

  <form method="post">
    <div class="input-row">
      <input
        type="text"
        name="symbol"
        placeholder="TCS, ICICIBANK, RELIANCE"
        required
      >
      <button type="submit" id="analyzeBtn">Analyze</button>
    </div>
  </form>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}
</div>

<!BACKGROUND DASHBOARD IMAGE >
<img
  src="/static/dashboard.png"
  class="dashboard"
  alt=""
>
<script>
  const form = document.querySelector("form");
  const btn = document.getElementById("analyzeBtn");

  form.addEventListener("submit", () => {
    btn.disabled = true;
    btn.innerText = "Analyzing…";
    btn.style.opacity = "0.7";
    btn.style.cursor = "wait";
  });
</script>



</body>
</html>
"""

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>QuantDecision</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">

<style>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  background: #0d0e11;
  color: #e5e7eb;
  font-family: Inter, system-ui;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 24px 80px;
}

/* Top bar */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
}

.topbar a {
  font-size: 14px;
  color: #9ca3af;
  text-decoration: none;
}

.topbar h1 {
  font-size: 18px;
  font-weight: 600;
}

/* Section spacing */
.stock-section {
  margin-top: 48px;
}

/* Headings */
.stock-title {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 16px;
}

/* Stats grid */
.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.card {
  background: #14161a;
  border: 1px solid #22242a;
  border-radius: 10px;
  padding: 14px 16px;
}

.card h3 {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #9ca3af;
  font-weight: 500;
}

.card h2 {
  margin-top: 8px;
  font-size: 22px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.stock-section + .stock-section {
  margin-top: 72px;
}


.card p {
  margin-top: 6px;
  font-size: 12px;
  color: #9ca3af;
}

/* Panels */
.panel {
  margin-top: 28px;
  background: linear-gradient(
    180deg,
    rgba(255,255,255,0.04),
    rgba(255,255,255,0.02)
  );
  border: 1px solid #22242a;
  border-radius: 14px;
  padding: 18px;
}


.panel h2 {
  font-size: 15px;
  font-weight: 500;
  margin-bottom: 12px;
}

/* Charts */
img {
  width: 100%;
  border-radius: 8px;
}

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th, td {
  padding: 10px;
  border-bottom: 1px solid #22242a;
  text-align: right;
}

th {
  font-weight: 500;
  color: #9ca3af;
}
tr:last-child td {
  border-bottom: none;
}

tbody tr {
  transition: background 0.12s ease;
}

tbody tr:hover {
  background: rgba(255,255,255,0.035);
}

/* Comparison */
.comparison {
  margin-top: 64px;
}

.comparison h2 {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 16px;
  letter-spacing: -0.01em;
}


/* Card hover */
.card {
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.35);
}

/*  Comparison visual emphasis  */
.comparison table tbody tr:first-child td {
  color: #22c55e;      /* green */
  font-weight: 600;
}

/* Smooth everything */
* {
  -webkit-font-smoothing: antialiased;
}


</style>
</head>
<body>
<div class="container">

  <!-- Top bar -->
  <div class="topbar">
    <a href="/">← New analysis</a>
    <h1>Market Overview</h1>
    <div></div>
  </div>

  {% for stock in analyses %}
  <div class="stock-section">

    <div class="stock-title">{{ stock.symbol }}</div>

    <!-- Stats -->
    <div class="stats">
      <div class="card">
        <h3>Total Return</h3>
        <h2>{{ "%.2f"|format(stock.stats.total_return) }}%</h2>
      </div>

      <div class="card">
        <h3>Volatility</h3>
        <h2>{{ "%.2f"|format(stock.stats.volatility) }}%</h2>
      </div>

      <div class="card">
        <h3>Avg Volume</h3>
        <h2>{{ "%.0f"|format(stock.stats.avg_volume) }}</h2>
      </div>

      <div class="card">
        <h3>SMA 20</h3>
        <h2>₹{{ "%.2f"|format(stock.stats.sma_20) }}</h2>
      </div>

      <div class="card">
        <h3>Signal</h3>
        <h2>{{ stock.signal }}</h2>
        <p>{{ stock.reason }}</p>
      </div>
      <div class="card">
        <h3>Decision Summary</h3>
        <h2>{{ stock.summary }}</h2>
        <p>{{ stock.summary_reason }}</p>
      </div>
    </div>

    <! Chart >
    <div class="panel">
      <h2>Market trend</h2>
      <img src="data:image/png;base64,{{ stock.plot_url }}">
    </div>

    <! Table >
    <div class="panel">
      <h2>Recent trading data</h2>
      {{ stock.table_html|safe }}
    </div>

  </div>
  {% endfor %}

  <! Comparison >
  <div class="comparison">
    <h2>Stock comparison</h2>
    <div class="panel">
      {{ comparison_html|safe }}
    </div>
  </div>

</div>
</body>
</html>
"""
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)




