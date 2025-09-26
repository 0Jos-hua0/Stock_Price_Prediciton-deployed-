import yfinance as yf
import numpy as np
import pandas as pd
import os
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import load_model
from datetime import datetime

print("Starting daily update process...")

# ==============================================================================
# Helper Functions
# ==============================================================================
def get_recommendation(last_price, predicted_price, threshold=0.01):
    if last_price == 0: return "Hold"
    percentage_change = (predicted_price - last_price) / last_price
    if percentage_change > threshold: return "Buy"
    elif percentage_change < -threshold: return "Sell"
    else: return "Hold"

def get_volatility(price_data):
    """Calculates volatility and categorizes it as a risk level."""
    # --- THIS FUNCTION IS NOW MORE ROBUST ---
    if len(price_data) < 32: # Need enough data for 30 returns
        return "N/A"
        
    # Calculate daily percentage returns and drop any NaN values
    returns = price_data['Close'].pct_change().dropna()
    
    if len(returns) < 2: # Need at least 2 points to calculate std dev
        return "N/A"

    volatility = returns.tail(30).std() * 100
    
    if pd.isna(volatility):
        return "N/A"
    if volatility < 1.5:
        return "Low Risk"
    elif volatility < 2.5:
        return "Medium Risk"
    elif volatility < 4.0:
        return "High Risk"
    else:
        return "Very High Risk"

def create_sequences(data, lookback):
    X = []
    if len(data) >= lookback:
      X.append(data[-lookback:, 0])
    return np.array(X)

# ==============================================================================
# Configuration (No changes here)
# ==============================================================================
TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "BHARTIARTL.NS", "SBIN.NS", "BAJFINANCE.NS",
    "KOTAKBANK.NS", "LT.NS", "WIPRO.NS", "ASIANPAINT.NS", "MARUTI.NS", "ITC.NS"
]
LOOKBACK_DAYS = 60
MODELS_DIR = 'models'
PREDICTIONS_DIR = 'predictions'
PREDICTIONS_FILE = os.path.join(PREDICTIONS_DIR, 'latest_predictions.csv')

if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)

# ==============================================================================
# Main Processing Loop (No changes here)
# ==============================================================================
all_predictions = []

for ticker in TICKERS:
    print(f"\n--- Processing {ticker} ---")
    try:
        model_path = os.path.join(MODELS_DIR, f'model_{ticker}.h5')
        if not os.path.exists(model_path):
            print(f"Model for {ticker} not found. Skipping.")
            continue
        model = load_model(model_path)

        recent_data_df = yf.download(ticker, period="90d", progress=False)
        
        # --- NEW FIX: Handle cases where yfinance returns multi-level columns ---
        if isinstance(recent_data_df.columns, pd.MultiIndex):
            recent_data_df.columns = recent_data_df.columns.droplevel(0)

        if recent_data_df.empty:
            print(f"Failed to download data for {ticker}. Skipping.")
            continue
        close_prices = recent_data_df[['Close']].values
        
        scaler = MinMaxScaler(feature_range=(0, 1))
        scaled_data = scaler.fit_transform(close_prices)

        X_latest = create_sequences(scaled_data, LOOKBACK_DAYS)
        if X_latest.size == 0:
            print(f"Not enough data to create a sequence for {ticker}. Skipping prediction.")
            continue
        X_latest = X_latest.reshape(1, LOOKBACK_DAYS, 1)

        predicted_price_scaled = model.predict(X_latest, verbose=0)
        predicted_price = scaler.inverse_transform(predicted_price_scaled)[0][0]

        last_actual_close = close_prices[-1][0]
        recommendation = get_recommendation(last_actual_close, predicted_price)
        volatility_label = get_volatility(recent_data_df)

        all_predictions.append({
            'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Ticker': ticker,
            'Last_Actual_Close': last_actual_close,
            'Predicted_Close': predicted_price,
            'Recommendation': recommendation,
            'Volatility': volatility_label
        })
        print(f"Prediction for {ticker}: {predicted_price:.2f} | Rec: {recommendation} | Volatility: {volatility_label}")

    except Exception as e:
        print(f"An error occurred while processing {ticker}: {e}")

if all_predictions:
    predictions_df = pd.DataFrame(all_predictions)
    predictions_df.to_csv(PREDICTIONS_FILE, index=False)
    print(f"\nAll predictions saved to {PREDICTIONS_FILE}")

print("\nDaily update process finished.")

