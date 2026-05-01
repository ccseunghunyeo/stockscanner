import requests
import matplotlib.pyplot as plt
import mplfinance as mpf
import pandas as pd
import time

API_KEY = "API KEY"

VALID_INTERVALS = ["1min", "5min", "15min", "30min", "60min"]


def get_intraday_data(ticker, interval="1min"):
    url = "https://www.alphavantage.co/query"

    params = {
        "function": "TIME_SERIES_INTRADAY",
        "symbol": ticker,
        "interval": interval,
        "outputsize": "compact",
        "apikey": API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    key = f"Time Series ({interval})"

    if key not in data:
        print("API Error:")
        print(data)
        return pd.DataFrame()

    df = pd.DataFrame.from_dict(data[key], orient="index")

    df = df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    })

    df = df.astype(float)
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()

    return df


def add_market_physics(df):
    df = df.copy()
    df["Price_Change"] = df["Close"].diff()
    df["Velocity"] = df["Price_Change"]
    df["Acceleration"] = df["Velocity"].diff()
    df["Volume_Change"] = df["Volume"].pct_change()
    df["Momentum"] = df["Volume"] * df["Velocity"]
    df["Force"] = df["Volume"] * df["Acceleration"]
    df["Direction"] = df["Velocity"].apply(
        lambda x: "UP" if x > 0 else "DOWN" if x < 0 else "FLAT"
    )
    df = df.fillna(0)

    return df


def print_market_signal(df):
    latest = df.iloc[-1]

    print("\n--- Market Physics Signal ---")
    print(f"Close Price: {latest['Close']}")
    print(f"Direction: {latest['Direction']}")
    print(f"Velocity: {latest['Velocity']:.4f}")
    print(f"Acceleration: {latest['Acceleration']:.4f}")
    print(f"Volume: {latest['Volume']:.0f}")
    print(f"Momentum: {latest['Momentum']:.2f}")
    print(f"Force: {latest['Force']:.2f}")

    if latest["Momentum"] > 0 and latest["Acceleration"] > 0:
        print("Signal: Strong bullish pressure")
    elif latest["Momentum"] < 0 and latest["Acceleration"] < 0:
        print("Signal: Strong bearish pressure")
    elif latest["Momentum"] > 0:
        print("Signal: Bullish movement")
    elif latest["Momentum"] < 0:
        print("Signal: Bearish movement")
    else:
        print("Signal: Neutral")


def live_chart(ticker, interval="1min"):
    print(f"Starting live chart for {ticker} using {interval} candles...")
    print("Close the chart window or press Ctrl + C to stop.")

    while True:
        data = get_intraday_data(ticker, interval)

        if data.empty:
            print("No data found. Retrying...")
            time.sleep(15)
            continue

        data = add_market_physics(data)
        recent_data = data.tail(50)

        print_market_signal(recent_data)

        plt.clf()

        mpf.plot(
            recent_data,
            type="candle",
            style="yahoo",
            volume=True,
            title=f"{ticker} Live Chart | Momentum: {recent_data.iloc[-1]['Momentum']:.2f}",
            block=False
        )

        plt.pause(1)
        time.sleep(15)


def main():
    ticker = input("Enter a stock ticker, e.g. AAPL: ").upper().strip()

    interval = input("Interval: 1min, 5min, 15min, 30min, 60min: ").strip()

    if interval == "1":
        interval = "1min"

    if interval not in VALID_INTERVALS:
        print("Invalid interval. Using 1min instead.")
        interval = "1min"

    live_chart(ticker, interval)


if __name__ == "__main__":
    main()