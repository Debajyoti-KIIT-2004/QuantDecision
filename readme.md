# quantDecision

quantDecision is a web-based stock analysis and comparison platform designed for data-driven decision-making in Indian equity markets (NSE).
The application allows users to analyze individual stocks, compare multiple equities, visualize market trends, and receive simplified Buy / Hold / Sell signals based on technical indicators.
The UI is inspired by modern product design principles (similar to Linear.app), focusing on clarity, hierarchy, and usability.

## Features
- Analyze NSE-listed stocks using real market data
- Compare multiple stocks simultaneously
- Visualize market trends:
  - Closing price
  - Volume
  - Daily returns
  - Moving averages
- Generate Buy / Hold / Sell signals based on trend and momentum
- Display clean, readable tabular market data
- Modern, minimal UI optimized for decision-making
- Deployed-ready Flask backend

## Supported Stock Inputs
The application accepts **NSE stock symbols**.
### Single stock input
TCS
RELIANCE
INFY
ICICIBANK
HDFCBANK
SBIN
### Multiple stock comparison (comma-separated)
TCS, ICICIBANK
RELIANCE, INFY, HDFCBANK
SBIN, AXISBANK, KOTAKBANK
> Note: `.NS` is automatically appended internally.

## Technology Stack
- Python
- Flask
- Pandas
- yFinance
- Matplotlib
- HTML & CSS

## How It Works

1. User enters one or more NSE stock symbols
2. The application fetches historical market data using yFinance
3. Key metrics are calculated:
   - Total return
   - Volatility
   - Average trading volume
   - Moving averages
4. Market trends are visualized using Matplotlib
5. Stocks are evaluated and categorized as Buy / Hold / Sell
6. When multiple stocks are entered, a comparison table is generated

## Running the Application Locally

pip install -r requirements.txt
python app.py
http://127.0.0.1:5000



## Author
Debajyoti 
Computer Science undergraduate focused on data analysis, financial engineering, and machine learning.  
GitHub:https://github.com/Debajyoti-KIIT-2004


## Disclaimer
This project is intended for educational and demonstration purposes only.
It does not constitute financial advice or investment recommendations.