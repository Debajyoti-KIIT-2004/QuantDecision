from flask import Blueprint, render_template, request

from services.market_data import fetch_stock_data

from utils.analysis import (
    calculate_metrics,
    compare_stocks,
    decision_summary,
    investment_signal,
    prepare_display_table,
)

from services.chart_service import generate_dashboard


analysis_bp = Blueprint(
    "analysis",
    __name__,
)


@analysis_bp.route("/", methods=["GET", "POST"])
def index():

    if request.method == "GET":
        return render_template("index.html")

    raw_symbols = request.form.get(
        "symbol",
        ""
    )

    symbols = [
        symbol.strip().upper()
        for symbol in raw_symbols.split(",")
        if symbol.strip()
    ]

    if not symbols:
        return render_template(
            "index.html",
            error="Enter at least one valid NSE symbol."
        )

    analyses = []
    fetched_data = []

    for symbol_input in symbols:

        try:
            symbol, data = fetch_stock_data(
                symbol_input
            )

        except Exception:
            continue

        if data.empty:
            continue

        # Store the fetched data once.
        fetched_data.append(
            (
                symbol,
                data.copy()
            )
        )

        # Individual stock analysis
        data, stats = calculate_metrics(data)

        signal, reason = investment_signal(data)

        summary, summary_reason = decision_summary(
            stats
        )

        plot_url = generate_dashboard(data)

        clean_table = prepare_display_table(data)

        table_html = clean_table.tail(10).to_html(
            classes="table",
            justify="center"
        )

        analyses.append(
            {
                "symbol": symbol.replace(
                    ".NS",
                    ""
                ),
                "stats": stats,
                "plot_url": plot_url,
                "table_html": table_html,
                "signal": signal,
                "reason": reason,
                "summary": summary,
                "summary_reason": summary_reason,
            }
        )

    if not analyses:
        return render_template(
            "index.html",
            error="No valid NSE symbols found."
        )

    # IMPORTANT:
    # Comparison uses the data we already fetched.
    comparison_df = compare_stocks(
        fetched_data
    )

    comparison_html = comparison_df.to_html(
        classes="table",
        index=False,
        justify="center"
    )

    return render_template(
        "dashboard.html",
        analyses=analyses,
        comparison_html=comparison_html
    )
