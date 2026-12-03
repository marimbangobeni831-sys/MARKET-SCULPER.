from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import math, random

app = FastAPI(title="MARKET SCULPER Demo")
ROOT = Path(__file__).parent

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/api/markets")
def markets():
    return {"markets": ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "US30", "BTCUSD"]}

def ema(values, period):
    k = 2 / (period + 1)
    out = [values[0]]
    for value in values[1:]:
        out.append(value * k + out[-1] * (1-k))
    return out

def rsi(values, period=14):
    if len(values) <= period:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(values)):
        change = values[i] - values[i-1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for i in range(period, len(gains)):
        avg_gain = (avg_gain*(period-1) + gains[i]) / period
        avg_loss = (avg_loss*(period-1) + losses[i]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 2)

@app.get("/api/scan")
def scan(symbol: str = "XAUUSD", timeframe: str = "H1"):
    # Repeatable synthetic demo series; not live market prices.
    seed = sum(ord(c) for c in symbol + timeframe)
    rng = random.Random(seed)
    price = 100.0
    closes = []
    for i in range(120):
        drift = 0.06 if (i // 20) % 2 == 0 else -0.025
        price += drift + rng.uniform(-0.7, 0.7)
        closes.append(round(price, 4))
    e9 = ema(closes, 9)
    e21 = ema(closes, 21)
    current_rsi = rsi(closes, 14)
    trend = "Bullish" if e9[-1] > e21[-1] else "Bearish"
    if e9[-1] > e21[-1] and 50 <= current_rsi <= 68:
        signal = "BUY (SIMULATED)"
        reason = "EMA 9 is above EMA 21 and RSI is in the demo momentum range."
    elif e9[-1] < e21[-1] and 32 <= current_rsi <= 50:
        signal = "SELL (SIMULATED)"
        reason = "EMA 9 is below EMA 21 and RSI is in the demo momentum range."
    else:
        signal = "WAIT"
        reason = "The demo indicator conditions do not align."
    return {
        "symbol": symbol, "timeframe": timeframe,
        "demo_price": closes[-1], "ema9": round(e9[-1], 4),
        "ema21": round(e21[-1], 4), "rsi14": current_rsi,
        "trend": trend, "signal": signal, "reason": reason,
        "data_type": "SYNTHETIC DEMO DATA"
    }

app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
