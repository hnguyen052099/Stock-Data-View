import datetime as dt
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# -----------------------------
# Configuration
# -----------------------------
#API_KEY = Path("api_token.txt").read_text().strip()
# st.write("Secrets available:", list(st.secrets.keys()))
# st.write("API key length:", len(st.secrets["API_KEY"]))
API_KEY = st.secrets["API_KEY"]
TODAY = dt.date.today()
DEFAULT_START = TODAY - dt.timedelta(days=365)


# -----------------------------
# Sidebar Inputs
# -----------------------------
def get_inputs():
    st.sidebar.header("Stock Data Viewer")

    ticker = st.sidebar.text_input(
        "Ticker Symbol",
        value="AAPL"
    ).upper()

    start_date = st.sidebar.date_input(
        "Start Date",
        value=DEFAULT_START
    )

    end_date = st.sidebar.date_input(
        "End Date",
        value=TODAY
    )

    fetch = st.sidebar.button("Get Stock Data")

    return ticker, start_date, end_date, fetch


# -----------------------------
# Get Stock Data
# -----------------------------
def get_stock_data(ticker, start_date, end_date):
    url = (
        "https://www.alphavantage.co/query"
        f"?function=TIME_SERIES_DAILY"
        f"&symbol={ticker}"
        f"&outputsize=compact"
        f"&apikey={API_KEY}"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Request Error: {e}")
        return None

    # Handle API errors
    if "Error Message" in data:
        st.error("Alpha Vantage Error")
        st.json(data)
        return None

    if "Note" in data:
        st.error(data["Note"])
        return None

    if "Information" in data:
        st.error(data["Information"])
        return None

    if "Time Series (Daily)" not in data:
        st.error("No stock data returned.")
        st.write(data)
        return None

    # Create DataFrame
    df = pd.DataFrame.from_dict(
        data["Time Series (Daily)"],
        orient="index"
    )

    df.index = pd.to_datetime(df.index)
    df = df.sort_index()

    # Convert strings to numbers
    df = df.astype(float)

    # Rename columns
    df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    }, inplace=True)

    # Filter selected dates
    df = df.loc[
        (df.index >= pd.Timestamp(start_date)) &
        (df.index <= pd.Timestamp(end_date))
    ]
    df = df.sort_index(ascending=False)

    return df


# -----------------------------
# Main App
# -----------------------------
def main():
    st.title("📈 Stock Data Viewer")

    ticker, start_date, end_date, fetch = get_inputs()

    if fetch:

        if start_date > end_date:
            st.error("Start date must be before end date.")
            return

        with st.spinner("Loading stock data..."):
            df = get_stock_data(ticker, start_date, end_date)

        if df is None:
            return

        if df.empty:
            st.warning("No stock data found for the selected dates.")
            return

        st.success("Data loaded successfully!")

        st.subheader(f"{ticker} Historical Prices")
        st.dataframe(df)

        st.subheader("Closing Price")
        st.line_chart(df["Close"])

        st.subheader("Trading Volume")
        st.bar_chart(df["Volume"])

        st.subheader("Summary Statistics")
        st.dataframe(df.describe())


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    main()