import datetime as dt

import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock Data Viewer", page_icon="📈", layout="wide")

TODAY = dt.date.today()
DEFAULT_START = TODAY - dt.timedelta(days=365)

st.title("📈 Stock Data Viewer")

st.sidebar.header("Chart Inputs")

ticker = st.sidebar.text_input("Ticker Symbol", "AAPL").strip().upper()
start_date = st.sidebar.date_input("Start Date", DEFAULT_START)
end_date = st.sidebar.date_input("End Date", TODAY)

if st.sidebar.button("Get Stock Data"):

    if start_date > end_date:
        st.error("Start date must be before the end date.")
        st.stop()

    with st.spinner("Downloading data..."):

        df = yf.download(
            ticker,
            start=start_date,
            end=end_date + dt.timedelta(days=1),
            progress=False,
            auto_adjust=False,
        )

    if df.empty:
        st.error(f"No data found for '{ticker}'.")
        st.stop()

    df = df.sort_index(ascending=False)

    st.success(f"Loaded {ticker} successfully!")

    st.subheader("Historical Prices")
    st.dataframe(df, use_container_width=True)

    st.subheader("Closing Price")
    st.line_chart(df["Close"])

    st.subheader("Trading Volume")
    st.bar_chart(df["Volume"])

    st.subheader("Summary Statistics")
    st.dataframe(df.describe(), use_container_width=True)