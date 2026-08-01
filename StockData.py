import datetime as dt

import pandas as pd
import streamlit as st
import yfinance as yf
from prophet import Prophet
import plotly.graph_objects as go


# -----------------------------
# Configuration
# -----------------------------
TODAY = dt.date.today()
DEFAULT_START = TODAY - dt.timedelta(days=365)

st.set_page_config(
    page_title="Stock Data Analysis",
    page_icon="📈",
    layout="wide",
)


# -----------------------------
# Title
# -----------------------------
st.title("📈 Stock Data Analysis")
st.caption("Historical Stock Data + Future Price Prediction")


# -----------------------------
# Sidebar Inputs
# -----------------------------
st.sidebar.header("Chart Inputs")

ticker = st.sidebar.text_input(
    "Ticker Symbol",
    "GLD"
).strip().upper()

start_date = st.sidebar.date_input(
    "Start Date",
    DEFAULT_START
)

end_date = st.sidebar.date_input(
    "End Date",
    TODAY
)


# -----------------------------
# Load Stock Data
# -----------------------------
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


    # Handle yfinance MultiIndex columns
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)


    df = df.sort_index()


    st.success(f"Loaded {ticker} successfully!")


    # -----------------------------
    # Historical Data
    # -----------------------------
    st.subheader("Historical Prices")

    st.dataframe(
        df.sort_index(ascending=False),
        width="stretch"
    )


    # -----------------------------
    # Price Chart
    # -----------------------------
    st.subheader("Closing Price")

    st.line_chart(
        df["Close"],
        width="stretch"
    )


    # -----------------------------
    # Volume Chart
    # -----------------------------
    st.subheader("Trading Volume")

    st.bar_chart(
        df["Volume"],
        width="stretch"
    )


    # -----------------------------
    # Statistics
    # -----------------------------
    st.subheader("Summary Statistics")

    st.dataframe(
        df.describe(),
        width="stretch"
    )


    # -----------------------------
    # Prophet Forecast
    # -----------------------------
    st.subheader("🔮 Future Stock Price Prediction")


    forecast_days = st.slider(
        "Days to Predict",
        min_value=30,
        max_value=252, #business days in a year
        value=90,width="stretch"
    )


    # Prepare Prophet dataset
    forecast_df = (
        df[["Close"]]
        .reset_index()
    )


    forecast_df.columns = [
        "ds",
        "y"
    ]


    forecast_df = forecast_df.dropna()


    # Train model
    with st.spinner("Training prediction model..."):

        model = Prophet(
            daily_seasonality=False,
            yearly_seasonality=True,
            weekly_seasonality=True,
        )

        model.fit(forecast_df)


        future = model.make_future_dataframe(
            periods=forecast_days,
            freq="B"  # Business days only (Monday to Friday), comment out for everyday stock market predictions
        )


        prediction = model.predict(future)



    # -----------------------------
    # Color Forecast Green/Red
    # -----------------------------
    fig = go.Figure()


    for i in range(len(prediction) - 1):

        x_values = [
            prediction["ds"].iloc[i],
            prediction["ds"].iloc[i + 1]
        ]

        y_values = [
            prediction["yhat"].iloc[i],
            prediction["yhat"].iloc[i + 1]
        ]


        color = (
            "green"
            if y_values[1] >= y_values[0]
            else "red"
        )


        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=y_values,
                mode="lines",
                line=dict(
                    color=color,
                    width=3
                ),
                showlegend=False,
            )
        )


    # Confidence range

    fig.add_trace(
        go.Scatter(
            x=prediction["ds"],
            y=prediction["yhat_upper"],
            mode="lines",
            line=dict(width=0),
            showlegend=False,
        )
    )


    fig.add_trace(
        go.Scatter(
            x=prediction["ds"],
            y=prediction["yhat_lower"],
            mode="lines",
            fill="tonexty",
            fillcolor="rgba(0,100,255,0.15)",
            line=dict(width=0),
            name="Prediction Range",
        )
    )


    fig.update_layout(
        title=f"{ticker} Future Price Forecast",
        xaxis_title="Month",
        yaxis_title="Predicted Closing Price",
        hovermode="x unified",
        height=500,
    )


    fig.update_xaxes(
        tickformat="%d-%b-%Y",#day-month-year format
        dtick="M1", #tick every months
    )


    st.plotly_chart(
        fig,
        width="stretch"
    )


    # -----------------------------
    # Forecast Table
    # -----------------------------
    st.subheader("Forecast Data")


    forecast_table = prediction[
        [
            "ds",
            "yhat",
            "yhat_lower",
            "yhat_upper"
        ]
    ].tail(forecast_days)


    forecast_table = forecast_table.rename(
        columns={
            "ds": "Date",
            "yhat": "Predicted Close",
            "yhat_lower": "Lower Estimate",
            "yhat_upper": "Upper Estimate",
        }
    )


    st.dataframe(
        forecast_table,
        width="stretch"
    )


# -----------------------------
# Author
# -----------------------------
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Developed by:** Hieu Nguyen"
)

st.markdown("---")
st.caption(
    "📈 Stock Data Analysis | Developed by Hieu Nguyen"
)
