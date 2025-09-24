import yfinance as yf
import numpy as np
import pandas as pd
import os
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import load_model
from datetime import datetime
import git
from git import Repo

print("Starting daily update process...")

# ==============================================================================
# Step 1: Helper Functions
# ==============================================================================

def get_recommendation(last_price, predicted_price, threshold=0.01):
    """Returns 'Buy', 'Sell', or 'Hold' based on a percentage threshold."""
    if last_price == 0: return "Hold" # Avoid division by zero
    percentage_change = (predicted_price - last_price) / last_price
    if percentage_change > threshold:
        return "Buy"
    elif percentage_change < -threshold:
        return "Sell"
    else:
        return "Hold"

def get_volatility(price_data):
    """Calculates volatility and categorizes it as a risk level."""
    returns = price_data['Close'].pct_change()
    volatility = returns.tail(30).std() * 100  # As a percentage
    
    if volatility < 1.5:
        return "Low Risk"
    elif volatility < 2.5:
        return "Medium Risk"
    elif volatility < 4.0:
        return "High Risk"
    else:
        return "Very High Risk"

def create_sequences(data, lookback):
    """Creates the last input sequence for the LSTM model prediction."""
    X = []
    for i in range(lookback, len(data) + 1):
      # We only need to create sequences up to the last available data point
      if i <= len(data):
          X.append(data[i-lookback:i, 0])
    return np.array(X[-1:]) # Return only the very last sequence

# ==============================================================================
# Step 2: Configuration
# ==============================================================================

TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "BHARTIARTL.NS", "SBIN.NS", "BAJFINANCE.NS",
    "KOTAKBANK.NS", "LT.NS", "WIPRO.NS", "ASIANPAINT.NS", "MARUTI.NS", "ITC.NS"
]
LOOKBACK_DAYS = 60
# These paths are relative to the project root in the Render environment
MODELS_DIR = 'models'
PREDICTIONS_DIR = 'predictions'
PREDICTIONS_FILE = os.path.join(PREDICTIONS_DIR, 'latest_predictions.csv')

# Ensure predictions directory exists locally for the script to write the file
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)

# ==============================================================================
# Step 3: Main Processing Loop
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
        if recent_data_df.empty:
            print(f"Failed to download data for {ticker}. Skipping.")
            continue
        close_prices = recent_data_df[['Close']].values
        
        scaler = MinMaxScaler(feature_range=(0, 1))
        scaled_data = scaler.fit_transform(close_prices)

        X_latest = create_sequences(scaled_data, LOOKBACK_DAYS)
        X_latest = X_latest.reshape(1, LOOKBACK_DAYS, 1)

        predicted_price_scaled = model.predict(X_latest, verbose=0)
        predicted_price = scaler.inverse_transform(predicted_price_scaled)[0][0]

        # Get analysis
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
        print(f"Error processing {ticker}: {e}")

# ==============================================================================
# Step 4: Save and Push to GitHub
# ==============================================================================

if all_predictions:
    predictions_df = pd.DataFrame(all_predictions)
    predictions_df.to_csv(PREDICTIONS_FILE, index=False)
    print(f"\nAll predictions saved locally to {PREDICTIONS_FILE}")

    try:
        print("Committing and pushing predictions to GitHub...")
        # On Render, the code is in /var/task
        repo = Repo('/var/task') 
        
        # Read the token from the secret file
        with open('/etc/secrets/.github_token', 'r') as f:
            token = f.read().strip()
            
        repo_url = repo.remotes.origin.url
        auth_repo_url = repo_url.replace('https://', f'https://{token}@')
        
        repo.index.add([PREDICTIONS_FILE])
        repo.index.commit(f'Update predictions for {datetime.now().strftime("%Y-%m-%d")}')
        origin = repo.remote(name='origin')
        origin.set_url(auth_repo_url)
        origin.push()
        print("Successfully pushed predictions to GitHub.")
        
    except Exception as e:
        print(f"Error pushing to GitHub: {e}")

print("\nDaily update process finished.")
