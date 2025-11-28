from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import pandas as pd
from typing import Optional

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. In production, be more specific.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Stock Analysis API is running"}

@app.get("/api/stock/{ticker}")
def get_stock_info(ticker: str):
    """
    Fetches stock information for a given ticker using yfinance.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        # Check if we actually got valid data. Sometimes yfinance returns a dict even if ticker is invalid,
        # but usually 'regularMarketPrice' or 'currentPrice' is missing.

        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')

        if current_price is None:
             raise HTTPException(status_code=404, detail="Stock data not found")

        change = 0
        change_percent = 0
        if previous_close:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100

        # Extract relevant fields
        data = {
            "symbol": info.get('symbol', ticker),
            "shortName": info.get('shortName'),
            "longName": info.get('longName'),
            "currentPrice": current_price,
            "previousClose": previous_close,
            "change": round(change, 2),
            "changePercent": round(change_percent, 2),
            "currency": info.get('currency'),
            "marketCap": info.get('marketCap'),
            "volume": info.get('volume'),
            "sector": info.get('sector'),
            "industry": info.get('industry'),
            "website": info.get('website'),
            "description": info.get('longBusinessSummary'),
            "fiftyTwoWeekHigh": info.get('fiftyTwoWeekHigh'),
            "fiftyTwoWeekLow": info.get('fiftyTwoWeekLow'),
        }
        return data
    except Exception as e:
        print(f"Error fetching stock info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stock/{ticker}/history")
def get_stock_history(ticker: str, period: str = "1mo", interval: str = "1d"):
    """
    Fetches historical stock data.
    """
    try:
        stock = yf.Ticker(ticker)
        # Fetch history
        hist = stock.history(period=period, interval=interval)

        if hist.empty:
             raise HTTPException(status_code=404, detail="No historical data found")

        # Format for frontend (list of objects with date and close price)
        # Reset index to get Date as a column
        hist.reset_index(inplace=True)

        data = []
        for index, row in hist.iterrows():
            # Handle different Date formats (sometimes datetime, sometimes date)
            date_val = row['Date']
            if hasattr(date_val, 'strftime'):
                date_str = date_val.strftime('%Y-%m-%d')
            else:
                date_str = str(date_val)

            data.append({
                "date": date_str,
                "open": row.get('Open'),
                "high": row.get('High'),
                "low": row.get('Low'),
                "close": row.get('Close'),
                "volume": row.get('Volume')
            })

        return data
    except Exception as e:
        print(f"Error fetching history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
