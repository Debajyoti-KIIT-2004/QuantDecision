import base64
import io

import matplotlib.dates as mdates
import matplotlib.pyplot as plt


def generate_dashboard(data):
    """
    Generate the stock analysis dashboard using Matplotlib.

    Parameters
    ----------
    data : pandas.DataFrame
        Historical stock data containing Close, Volume,
        Returns, and SMA20 columns.

    Returns
    -------
    str
        Base64-encoded PNG image.
    """

    fig, axs = plt.subplots(
        2,
        2,
        figsize=(12, 8)
    )

    locator = mdates.AutoDateLocator(
        minticks=5,
        maxticks=8
    )

    formatter = mdates.DateFormatter(
        "%d %b"
    )

    # -------------------------
    # Closing Price
    # -------------------------

    axs[0, 0].plot(
        data.index,
        data["Close"],
        linewidth=2
    )

    axs[0, 0].set_title(
        "Closing Price",
        fontsize=11
    )

    axs[0, 0].grid(
        True,
        alpha=0.3
    )

    # -------------------------
    # Volume
    # -------------------------

    axs[0, 1].bar(
        data.index,
        data["Volume"],
        width=0.8
    )

    axs[0, 1].set_title(
        "Volume",
        fontsize=11
    )

    # -------------------------
    # Daily Returns
    # -------------------------

    axs[1, 0].plot(
        data.index,
        data["Returns"] * 100,
        linewidth=1.8
    )

    axs[1, 0].axhline(
        0,
        linestyle="--",
        linewidth=1,
        alpha=0.6
    )

    axs[1, 0].set_title(
        "Daily Returns (%)",
        fontsize=11
    )

    # -------------------------
    # Price vs SMA
    # -------------------------

    axs[1, 1].plot(
        data.index,
        data["Close"],
        label="Close",
        linewidth=2
    )

    axs[1, 1].plot(
        data.index,
        data["SMA20"],
        label="SMA 20",
        linewidth=2
    )

    axs[1, 1].set_title(
        "Price vs SMA",
        fontsize=11
    )

    axs[1, 1].legend(
        fontsize=9
    )

    # -------------------------
    # Formatting
    # -------------------------

    for ax in axs.flat:

        ax.xaxis.set_major_locator(
            locator
        )

        ax.xaxis.set_major_formatter(
            formatter
        )

        ax.tick_params(
            axis="x",
            rotation=30,
            labelsize=9
        )

        ax.tick_params(
            axis="y",
            labelsize=9
        )

    plt.tight_layout()

    # -------------------------
    # Convert figure to PNG
    # -------------------------

    img = io.BytesIO()

    fig.savefig(
        img,
        format="png",
        dpi=120
    )

    img.seek(0)

    plt.close(fig)

    return base64.b64encode(
        img.read()
    ).decode()
