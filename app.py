# import streamlit as st
# import pandas as pd
# import yfinance as yf
# import os
# from datetime import datetime

# # --- Page Configuration ---
# st.set_page_config(page_title="Stock Price Predictor", layout="wide")
# st.title("📈 Next-Day Stock Price Predictions")

# # --- Data Loading ---
# PREDICTIONS_FILE = 'predictions/latest_predictions.csv'

# if not os.path.exists('predictions'):
#     os.makedirs('predictions')

# try:
#     predictions_df = pd.read_csv(PREDICTIONS_FILE)
#     predictions_df['Date'] = pd.to_datetime(predictions_df['Date'])
#     last_updated = predictions_df['Date'].max().strftime('%Y-%m-%d %H:%M:%S')
#     st.success(f"Prediction data loaded successfully. Last updated: {last_updated} IST")
# except FileNotFoundError:
#     st.warning(f"Prediction file not found. Please run the backend script (`update_and_predict_daily.py`) at least once.")
#     st.stop()

# # --- User Interface ---
# st.sidebar.header("Select Stock")
# ticker_list = sorted(predictions_df['Ticker'].unique())
# selected_ticker = st.sidebar.selectbox("Choose a stock ticker:", ticker_list)

# # --- Display Results ---
# if selected_ticker:
#     # Investment Links in Sidebar
#     st.sidebar.divider()
#     st.sidebar.subheader("More Info / Trade")
#     base_symbol = selected_ticker.replace('.NS', '')
#     google_finance_url = f"https://www.google.com/finance/quote/{base_symbol}:NSE"
#     yahoo_finance_url = f"https://finance.yahoo.com/quote/{selected_ticker}"
#     st.sidebar.markdown(f"[View on Google Finance]({google_finance_url})")
#     st.sidebar.markdown(f"[View on Yahoo Finance]({yahoo_finance_url})")
#     st.sidebar.caption("You can trade this stock via your preferred broker.")

#     # Main Page Content
#     stock_prediction_data = predictions_df[predictions_df['Ticker'] == selected_ticker].iloc[0]
    
#     predicted_price = stock_prediction_data['Predicted_Close']
#     last_actual_price = stock_prediction_data['Last_Actual_Close']
#     recommendation = stock_prediction_data.get('Recommendation', 'N/A')
#     volatility = stock_prediction_data.get('Volatility', 'N/A')
#     prediction_date_obj = stock_prediction_data['Date'] + pd.Timedelta(days=1)
#     prediction_date_str = prediction_date_obj.strftime('%Y-%m-%d')

#     st.header(f"Analysis for {selected_ticker}")

#     # Display Metrics
#     col1, col2, col3, col4 = st.columns(4)
#     with col1:
#         if recommendation == "Buy": st.metric(label="Recommendation", value="Buy 🟢")
#         elif recommendation == "Sell": st.metric(label="Recommendation", value="Sell 🔴")
#         else: st.metric(label="Recommendation", value="Hold 🟡")
#     with col2:
#         st.metric(label="Risk Level", value=volatility)
#     with col3:
#         st.metric(label=f"Predicted Close for {prediction_date_str}", value=f"₹{predicted_price:.2f}")
#     with col4:
#         st.metric(label="Last Actual Close", value=f"₹{last_actual_price:.2f}", delta=f"₹{predicted_price - last_actual_price:.2f}")

#     st.divider()

#     # --- Data Visualization & News ---
#     chart_col, news_col = st.columns([2, 1])
    
#     try:
#         ticker_obj = yf.Ticker(selected_ticker)
        
#         with chart_col:
#             st.subheader("Historical Price Data")
#             history_df = ticker_obj.history(period="1y")
#             if not history_df.empty:
#                 st.line_chart(history_df['Close'])
#             else:
#                 st.warning("Could not load chart data.")

#         with news_col:
#             st.subheader(f"Recent News")
#             news = ticker_obj.news
#             if news:
#                 for article in news[:7]:
#                     # --- THIS IS THE UPDATED, ROBUST CODE ---
#                     title = article.get('title', 'No Title Available')
#                     publisher = article.get('publisher', 'Unknown Publisher')
#                     link = article.get('link', '#')
                    
#                     st.write(f"**{title}**")
#                     st.caption(f"_{publisher}_ | [Link]({link})")
#             else:
#                 st.write("No recent news found for this ticker.")
                
#     except Exception as e:
#         st.error("An error occurred while fetching data from yfinance. Please try again later.")
#         st.error(f"Details: {e}")

import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import os
from datetime import datetime
try:
    from gnews import GNews
    HAS_GNEWS = True
except Exception:
    HAS_GNEWS = False

# --- Page Configuration ---
st.set_page_config(page_title="Stock Price Predictor", layout="wide")
st.title("📈 Next-Day Stock Price Predictions")

# --- Data Loading ---
PREDICTIONS_FILE = 'predictions/latest_predictions.csv'

if not os.path.exists('predictions'):
    os.makedirs('predictions')

try:
    predictions_df = pd.read_csv(PREDICTIONS_FILE)
    predictions_df['Date'] = pd.to_datetime(predictions_df['Date'])
    last_updated = predictions_df['Date'].max().strftime('%Y-%m-%d %H:%M:%S')
    st.success(f"Prediction data loaded successfully. Last updated: {last_updated} IST")
except FileNotFoundError:
    st.warning(f"Prediction file not found. Please run the backend script (`update_and_predict_daily.py`) at least once.")
    st.stop()

# --- User Interface ---
st.sidebar.header("Select Stock")
ticker_list = sorted(predictions_df['Ticker'].unique())
selected_ticker = st.sidebar.selectbox("Choose a stock ticker:", ticker_list)

# --- Display Results ---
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
    stock_prediction_data = predictions_df[predictions_df['Ticker'] == selected_ticker].iloc[0]
    
    predicted_price = stock_prediction_data['Predicted_Close']
    last_actual_price = stock_prediction_data['Last_Actual_Close']
    recommendation = stock_prediction_data.get('Recommendation', 'N/A')
    volatility = stock_prediction_data.get('Volatility', 'N/A')
    prediction_date_obj = stock_prediction_data['Date'] + pd.Timedelta(days=1)
    prediction_date_str = prediction_date_obj.strftime('%Y-%m-%d')

    st.header(f"Analysis for {selected_ticker}")

    # Display Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if recommendation == "Buy": st.metric(label="Recommendation", value="Buy 🟢")
        elif recommendation == "Sell": st.metric(label="Recommendation", value="Sell 🔴")
        else: st.metric(label="Recommendation", value="Hold 🟡")
    with col2:
        st.metric(label="Risk Level", value=volatility)
    with col3:
        st.metric(label=f"Predicted Close for {prediction_date_str}", value=f"₹{predicted_price:.2f}")
    with col4:
        st.metric(label="Last Actual Close", value=f"₹{last_actual_price:.2f}", delta=f"₹{predicted_price - last_actual_price:.2f}")

    st.divider()

    # --- Data Visualization & News ---
    chart_col, news_col = st.columns([2, 1])
    
    with chart_col:
        st.subheader("Historical Price Data")
        try:
            ticker_obj = yf.Ticker(selected_ticker)
            history_df = ticker_obj.history(period="1y")

            if history_df is None or history_df.empty:
                st.warning("No historical data available for this ticker.")
            else:
                # Normalize datetime index (avoid tz-aware issues in some environments)
                if isinstance(history_df.index, pd.DatetimeIndex) and history_df.index.tz is not None:
                    history_df.index = history_df.index.tz_localize(None)

                if 'Close' not in history_df.columns:
                    st.warning("'Close' price data not available to plot.")
                else:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=history_df.index,
                        y=history_df['Close'],
                        mode='lines',
                        name='Actual Price'
                    ))
                    fig.update_layout(
                        title=f'{selected_ticker} - Last 1 Year Price History',
                        template='plotly_white',
                        xaxis_title='Date',
                        yaxis_title='Close Price'
                    )
                    st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error loading chart: {e}")

    with news_col:
        st.subheader(f"Recent News")
        if HAS_GNEWS:
            try:
                google_news = GNews(language='en', country='IN', period='7d')
                search_query = base_symbol + " stock"
                news = google_news.get_news(search_query)
                if news:
                    for article in news[:5]:
                        st.write(f"**{article['title']}**")
                        publisher_title = article.get('publisher', {}).get('title', 'Unknown')
                        st.caption(f"_{publisher_title}_ | [Link]({article['url']})")
                else:
                    st.write("No recent news found.")
            except Exception as e:
                st.error(f"Could not fetch news: {e}")
        else:
            st.write("Install 'gnews' to enable in-app news feed: pip install gnews")
            google_news_url = f"https://www.google.com/finance/quote/{base_symbol}:NSE/news"
            st.markdown(f"- **[Google Finance News for {base_symbol}]({google_news_url})**")
            st.markdown(f"- **[Yahoo Finance Summary for {selected_ticker}]({yahoo_finance_url})**")
        
