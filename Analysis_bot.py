import yfinance as yf
import pandas as pd
import numpy as np

def analyze_stock(ticker):
    df = yf.download(ticker, period="6mo", interval="1d")

    if df.empty:
        return "Ingen data hittades."

    df["MA50"] = df["Close"].rolling(50).mean()
    df["MA200"] = df["Close"].rolling(200).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))

    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()

    latest = df.iloc[-1]

    score = 0

    if latest["Close"] > latest["MA50"] > latest["MA200"]:
        score += 2
    if latest["RSI"] < 35:
        score += 2
    if latest["MACD"] > latest["Signal"]:
        score += 1

    if score >= 4:
        decision = "🟢 STARK KÖP-SIGNAL (teknisk)"
    elif score >= 2:
        decision = "🟡 AVVAKTA / BEVAKA"
    else:
        decision = "🔴 SVAG / SÄLJ-SIGNAL"

    return f"""
📊 ANALYS AV {ticker}
---------------------
Pris: {latest['Close']:.2f}
RSI: {latest['RSI']:.1f}
MA50: {latest['MA50']:.2f}
MA200: {latest['MA200']:.2f}
MACD: {latest['MACD']:.2f}

🎯 BESLUT: {decision}
"""

if __name__ == "__main__":
    while True:
        ticker = input("Skriv aktiesymbol (ex AAPL, TSLA, MSFT): ").upper()
        print(analyze_stock(ticker))
