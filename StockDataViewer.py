import datetime as dt
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# ---------------------------------
# App Configuration
# ---------------------------------
st.set_page_config(
    page_title="Stock Data Viewer",
    page_icon="📈",
    layout="wide"
)

TODAY = dt.date.today()
DEFAULT_START = TODAY - dt.timedelta(days=90)   # Free API returns about 100 days


# ---------------------------------
# Load API Key
# ---------------------------------
def load_api_key():
    # Try Streamlit Cloud Secrets first
    try:
        return st.secrets["API_KEY"]
    except Exception:
        pass

    # Fall back to local api_token.txt
    token_file = Path("api_token.txt")

    if token_file.exists():
        return token_file.read_text().strip()

    return None


API_KEY = load_api_key()

if not API_KEY:
    st.error(
        """
        API key not found.

        Running locally:
            Create api_token.txt

        Running on Streamlit Cloud:
            Add

            API_KEY = "YOUR_KEY"

        under App Settings → Secrets.
        """
    )
    st.stop()


# ---------------------------------
# Sidebar
# ---------------------------------
def sidebar():

    st.sidebar.header("Stock Data Viewer")

    ticker = st.sidebar.text_input(
        "Ticker Symbol",
        value="AAPL"
    ).strip().upper()

    start_date = st.sidebar.date_input(
        "Start Date",
        DEFAULT_START
    )

    end_date = st.sidebar.date_input(
        "End Date",
        TODAY
    )

    return ticker, start_date, end_date


# ---------------------------------
# Download Stock Data
# ---------------------------------
def get_stock_data(ticker, start_date, end_date):

    url = (
        "https://www.alphavantage.co/query"
        f"?function=TIME_SERIES_DAILY"
        f"&symbol={ticker}"
        f"&outputsize=compact"
        f"&apikey={API_KEY}"
    )

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Network Error:\n{e}")
        return None

    # Uncomment while debugging
    # st.json(data)

    if "Error Message" in data:
        st.error("Invalid ticker symbol.")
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
        st.json(data)
        return None

    df = (
        pd.DataFrame.from_dict(
            data["Time Series (Daily)"],
            orient="index"
        )
        .astype(float)
    )

    df.index = pd.to_datetime(df.index)

    df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    }, inplace=True)

    df = df.loc[
        (df.index >= pd.Timestamp(start_date)) &
        (df.index <= pd.Timestamp(end_date))
    ]

    df.sort_index(ascending=False, inplace=True)

    return df


# ---------------------------------
# Main App
# ---------------------------------
def main():

    st.title("📈 Stock Data Viewer")

    ticker, start_date, end_date = sidebar()

    if st.sidebar.button("Get Stock Data"):

        if start_date > end_date:
            st.error("Start date must be before the end date.")
            st.stop()

        with st.spinner("Loading stock data..."):

            df = get_stock_data(
                ticker,
                start_date,
                end_date
            )

        if df is None:
            st.stop()

        if df.empty:
            st.warning("No stock data found.")
            st.stop()

        st.success(f"{ticker} data loaded successfully!")

        st.subheader("Historical Prices")
        st.dataframe(
            df,
            use_container_width=True
        )

        st.subheader("Closing Price")
        st.line_chart(df["Close"])

        st.subheader("Trading Volume")
        st.bar_chart(df["Volume"])

        st.subheader("Summary Statistics")
        st.dataframe(
            df.describe(),
            use_container_width=True
        )


if __name__ == "__main__":
    main()