# Save this as test_yfinance.py and run it
import yfinance as yf
print("--- Testing yfinance connection ---")
try:
    data = yf.download("RELIANCE.NS", period="5d")
    if not data.empty:
        print("✅ Download successful!")
        print(data.tail())
    else:
        print("❌ Download failed. Received an empty dataframe.")
        print("This is likely a temporary issue with the Yahoo Finance API.")
except Exception as e:
    print(f"❌ An exception occurred: {e}")