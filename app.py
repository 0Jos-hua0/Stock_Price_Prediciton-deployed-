import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import os
from datetime import datetime
from gnews import GNews

# --- Page Configuration ---
st.set_page_config(page_title="Stock Price Predictor", layout="wide")
st.title("📈 Next-Day Stock Price Predictions")

# ==============================================================================
# Step 1: Data Loading from GitHub
# ==============================================================================

# !!! IMPORTANT: REPLACE WITH YOUR GITHUB DETAILS !!!
GITHUB_USERNAME = "0Jos-hua0"
GITHUB_REPO = "Stock_Price_Prediciton-deployed-"
# Path in your repo to the predictions file
PREDICTIONS_PATH = "predictions/latest_predictions.csv"
PREDICTIONS_URL = "https://raw.githubusercontent.com/0Jos-hua0/Stock_Price_Prediciton-deployed-/main/predictions/latest_predictions.csv"

st.info("Fetching the latest predictions from GitHub...")
try:
    # Add a cache-busting parameter to the URL
    timestamp_url = f"{PREDICTIONS_URL}?t={pd.Timestamp.now().timestamp()}"
    predictions_df = pd.read_csv(timestamp_url)
    
    predictions_df['Date'] = pd.to_datetime(predictions_df['Date'])
    last_updated = predictions_df['Date'].max().strftime('%Y-%m-%d %H:%M:%S')
    st.success(f"Prediction data loaded successfully. Last updated: {last_updated} IST")
except Exception as e:
    st.error(f"Could not load prediction data from GitHub. The backend job may not have run yet, or the GitHub URL is incorrect. Please check your username and repo name in the code.")
    st.error(f"Error details: {e}")
    st.stop()
    
# ==============================================================================
# Step 2: User Interface and Display
# ==============================================================================

st.sidebar.header("Select Stock")
ticker_list = sorted(predictions_df['Ticker'].unique())
selected_ticker = st.sidebar.selectbox("Choose a stock ticker:", ticker_list)

if selected_ticker:
    # Investment Links in Sidebar
    st.sidebar.divider()
    st.sidebar.subheader("More Info / Trade")
    base_symbol = selected_ticker.replace('.NS', '')
    google_finance_url = f"https://www.google.com/finance/quote/{base_symbol}:NSE"
    yahoo_finance_url = f"https://finance.yahoo.com/quote/{selected_ticker}"
    st.sidebar.markdown(f"[View on Google Finance]({google_finance_url})")
    st.sidebar.markdown(f"[View on Yahoo Finance]({yahoo_finance_url})")
    st.sidebar.caption("You can trade this stock via your preferred broker.")

    # Main Page Content
    stock_data = predictions_df[predictions_df['Ticker'] == selected_ticker].iloc[0]
    
    prediction_date_str = (stock_data['Date'] + pd.Timedelta(days=1)).strftime('%Y-%m-%d')

    st.header(f"Analysis for {selected_ticker}")

    # Display Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        rec = stock_data.get('Recommendation', 'N/A')
        if rec == "Buy": st.metric(label="Recommendation", value="Buy 🟢")
        elif rec == "Sell": st.metric(label="Recommendation", value="Sell 🔴")
        else: st.metric(label="Recommendation", value="Hold 🟡")
    with col2:
        st.metric(label="Risk Level", value=stock_data.get('Volatility', 'N/A'))
    with col3:
        st.metric(label=f"Predicted Close for {prediction_date_str}", value=f"₹{stock_data['Predicted_Close']:.2f}")
    with col4:
        delta_val = stock_data['Predicted_Close'] - stock_data['Last_Actual_Close']
        st.metric(label="Last Actual Close", value=f"₹{stock_data['Last_Actual_Close']:.2f}", delta=f"₹{delta_val:.2f}")

    st.divider()

    # Data Visualization & News
    chart_col, news_col = st.columns([2, 1])
    
    with chart_col:
        st.subheader("Historical Price Data")
        try:
            history_df = yf.download(selected_ticker, period="1y", progress=False)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=history_df.index, y=history_df['Close'], mode='lines', name='Actual Price'))
            fig.update_layout(title=f'{selected_ticker} - Last 1 Year Price History', template='plotly_white')
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error loading chart: {e}")

    with news_col:
        st.subheader(f"Recent News")
        try:
            google_news = GNews(language='en', country='IN', period='7d')
            news = google_news.get_news(base_symbol + " stock")
            if news:
                for article in news[:5]:
                    st.write(f"**{article['title']}**")
                    st.caption(f"_{article['publisher']['title']}_ | [Link]({article['url']})")
            else:
                st.write("No recent news found.")
        except Exception as e:
            st.error(f"Could not fetch news: {e}")
