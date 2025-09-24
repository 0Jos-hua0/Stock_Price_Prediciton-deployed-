import yfinance as yf
import numpy as np
import pandas as pd
import os
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import load_model
from datetime import datetime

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
    """Creates input sequences for the LSTM model."""
    X = []
    # Note: Corrected the loop to avoid an off-by-one error
    for i in range(lookback, len(data)):
        X.append(data[i-lookback:i, 0])
    # Return the last sequence, which is all we need for prediction
    return np.array(X[-1:])

# ==============================================================================
# Step 2: Configuration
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

# Ensure predictions directory exists
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)

# ==============================================================================
# Step 3: Main Processing Loop
# ==============================================================================

all_predictions = []

for ticker in TICKERS:
    print(f"\n--- Processing {ticker} ---")
    try:
        # 1. Load the existing model
        model_path = os.path.join(MODELS_DIR, f'model_{ticker}.h5')
        if not os.path.exists(model_path):
            print(f"Model for {ticker} not found. Skipping.")
            continue
        model = load_model(model_path)

        # 2. Fetch recent data
        recent_data_df = yf.download(ticker, period="90d", progress=False)
        if recent_data_df.empty:
            print(f"Failed to download data for {ticker}. Skipping.")
            continue
        close_prices = recent_data_df[['Close']].values
        
        # 3. Scale the data
        scaler = MinMaxScaler(feature_range=(0, 1))
        scaled_data = scaler.fit_transform(close_prices)

        # 4. Create the last sequence for prediction
        X_latest = create_sequences(scaled_data, LOOKBACK_DAYS)
        X_latest = X_latest.reshape(1, LOOKBACK_DAYS, 1)

        # 5. Make a prediction
        predicted_price_scaled = model.predict(X_latest, verbose=0)
        predicted_price = scaler.inverse_transform(predicted_price_scaled)[0][0]

        # 6. Retrain (fine-tune) the model
        if len(scaled_data) >= LOOKBACK_DAYS + 30:
            X_train_recent, y_train_recent = [], []
            recent_training_data = scaled_data[-(LOOKBACK_DAYS + 30):]
            for i in range(LOOKBACK_DAYS, len(recent_training_data)):
                X_train_recent.append(recent_training_data[i-LOOKBACK_DAYS:i, 0])
                y_train_recent.append(recent_training_data[i, 0])
            
            X_train_recent = np.array(X_train_recent).reshape(-1, LOOKBACK_DAYS, 1)
            y_train_recent = np.array(y_train_recent)
            
            print(f"Fine-tuning model for {ticker}...")
            model.fit(X_train_recent, y_train_recent, epochs=1, batch_size=1, verbose=0)
            model.save(model_path)
            print("Model fine-tuned and saved.")

        # 7. Get analysis and store the result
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

# Save all predictions to a single CSV file
if all_predictions:
    predictions_df = pd.DataFrame(all_predictions)
    predictions_df.to_csv(PREDICTIONS_FILE, index=False)
    print(f"\nAll predictions saved to {PREDICTIONS_FILE}")

print("\nDaily update process finished.")