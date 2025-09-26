## Stock Prediction and Recommendation – Daily Batch Script

This project downloads recent stock price data for a predefined list of NSE tickers, runs trained models (.h5) to predict the next close price, generates a Buy/Sell/Hold recommendation, estimates short‑term volatility (risk), and saves results to `predictions/latest_predictions.csv`.

### How it works
- **Ticker list**: Defined in `app.py` under `TICKERS` (e.g., `RELIANCE.NS`, `TCS.NS`, etc.).
- **Data source**: Recent historical prices are fetched using `yfinance` (`period="90d"`).
- **Preprocessing**: Closing prices are Min‑Max scaled to match the model’s expected input.
- **Sequence window**: The last 60 days (`LOOKBACK_DAYS`) of scaled closes are used as input.
- **Models**: A pre‑trained Keras model per ticker is loaded from `models/model_<TICKER>.h5`.
- **Prediction**: The model outputs a scaled next close that is inverse‑transformed to price.
- **Recommendation**: If predicted change > 1% → Buy; < −1% → Sell; otherwise Hold.
- **Volatility**: 30‑day standard deviation of daily returns, mapped to Low/Medium/High/Very High risk.
- **Output**: Appends per‑ticker rows to an in‑memory list and finally writes `predictions/latest_predictions.csv`.

### Requirements
- Windows 10/11 with PowerShell
- Python 3.11 (bundled inside the provided `venv`)
- Internet access (for `yfinance`)
- Trained models for each ticker inside the `models/` directory (already present in this repo)

### Quick start (Windows PowerShell)
1) Open PowerShell and navigate to the project folder:
```powershell
cd "D:\D DRIVE\Projects\StockMarketAnalysis\Stock Prediction And Reccomendation"
```

2) Activate the virtual environment:
```powershell
.\n+venv\Scripts\Activate.ps1
```

3) Install dependencies (use the root `requirements.txt`):
```powershell
pip install -r requirements.txt
```

4) Run the batch script:
```powershell
python app.py
```

You should see console logs like "Starting daily update process…" followed by per‑ticker messages. The output file will be at:
```
predictions\latest_predictions.csv
```

### Project structure (key items)
```
app.py                            # Main batch script (console; no UI)
models/                           # .h5 models per ticker (used by app.py)
predictions/latest_predictions.csv # Generated results

project/                          # A duplicate bundle (similar contents)
  app.py                          # Not used by default – you can ignore
  models/, predictions/, tests, requirements.txt

venv/                             # Python virtual environment (Windows)
requirements.txt                  # Root dependency list
test_plot.py, test_yfinance.py    # Simple smoke tests
update_and_predict_daily.py       # Alternate updater (not required)
```

### Changing tickers or thresholds
- Edit `TICKERS` in `app.py` to add/remove tickers. Ensure a matching model file exists at `models/model_<TICKER>.h5`.
- Adjust recommendation sensitivity by changing `threshold` in `get_recommendation`.
- Change the lookback window via `LOOKBACK_DAYS` (must match what models expect).

### Scheduling daily runs (Windows Task Scheduler)
1) Open Task Scheduler → Create Task.
2) Triggers → New… → Daily at a chosen time.
3) Actions → New…
   - Program/script: `powershell.exe`
   - Add arguments: `-NoProfile -ExecutionPolicy Bypass -Command "& { Set-Location 'D:\D DRIVE\Projects\StockMarketAnalysis\Stock Prediction And Reccomendation'; .\venv\Scripts\Activate.ps1; python .\app.py }"`
4) Conditions → uncheck "Start the task only if the computer is on AC power" if needed.
5) OK.

### Troubleshooting
- "Black screen" when double‑clicking: `app.py` is a console script, not a UI. Run it in PowerShell as shown above.
- No output file: Check console logs for any ticker errors; verify internet connectivity and that `models/model_<TICKER>.h5` exists for each ticker.
- Import errors: Re‑activate `venv` and `pip install -r requirements.txt`.
- yfinance download failures: Retry later; occasionally the API rate‑limits or a ticker is temporarily unavailable.

### Optional: Web UI
This repo does not include a UI. If you want an interactive dashboard (e.g., Streamlit) that shows current predictions, recommendations, and volatility, create an issue or request and one can be added as `streamlit_app.py`.

### License
Private/educational use. Adapt as needed.


