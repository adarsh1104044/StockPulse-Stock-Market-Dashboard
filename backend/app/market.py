import math, random
from datetime import datetime, timedelta, timezone
import httpx
from .config import settings

STOCKS = {
    "AAPL": {"name": "Apple Inc.", "base": 248.20, "sector": "Technology"},
    "MSFT": {"name": "Microsoft Corp.", "base": 482.10, "sector": "Technology"},
    "NVDA": {"name": "NVIDIA Corp.", "base": 142.65, "sector": "Semiconductors"},
    "GOOGL": {"name": "Alphabet Inc.", "base": 189.30, "sector": "Technology"},
    "AMZN": {"name": "Amazon.com Inc.", "base": 225.40, "sector": "Consumer"},
    "TSLA": {"name": "Tesla Inc.", "base": 431.20, "sector": "Automotive"},
    "META": {"name": "Meta Platforms", "base": 638.50, "sector": "Technology"},
    "NFLX": {"name": "Netflix Inc.", "base": 912.75, "sector": "Media"},
}

def _fallback_quote(symbol: str):
    info = STOCKS.get(symbol.upper(), {"name": symbol.upper(), "base": 100.0, "sector": "Other"})
    seed = sum(ord(c) for c in symbol.upper()) + datetime.now(timezone.utc).date().toordinal()
    rng = random.Random(seed)
    base = info["base"]
    change_pct = rng.uniform(-2.8, 3.2)
    price = round(base * (1 + change_pct / 100), 2)
    return {"symbol": symbol.upper(), "name": info["name"], "price": price,
            "change": round(price-base, 2), "change_percent": round(change_pct, 2),
            "high": round(price*1.012, 2), "low": round(price*.986, 2),
            "open": round(base, 2), "previous_close": round(base, 2),
            "volume": rng.randint(8_000_000, 85_000_000), "sector": info["sector"], "source": "Demo data"}

async def quote(symbol: str):
    symbol = symbol.upper().strip()
    if settings.finnhub_api_key:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get("https://finnhub.io/api/v1/quote", params={"symbol": symbol, "token": settings.finnhub_api_key})
                r.raise_for_status(); d = r.json()
                if d.get("c"):
                    return {"symbol": symbol, "name": STOCKS.get(symbol, {}).get("name", symbol), "price": d["c"],
                            "change": d["d"], "change_percent": d["dp"], "high": d["h"], "low": d["l"],
                            "open": d["o"], "previous_close": d["pc"], "volume": None, "sector": STOCKS.get(symbol, {}).get("sector", "Other"), "source": "Finnhub"}
        except Exception:
            pass
    return _fallback_quote(symbol)

def candles(symbol: str, days: int = 90):
    info = STOCKS.get(symbol.upper(), {"base": 100.0})
    seed = sum(ord(c) for c in symbol.upper())
    rng = random.Random(seed)
    price = info["base"]
    now = datetime.now(timezone.utc)
    out = []
    for i in range(days, 0, -1):
        drift = math.sin(i/8) * .002 + rng.uniform(-.018, .018)
        o = price; c = max(1, o*(1+drift)); h=max(o,c)*(1+rng.uniform(0,.012)); l=min(o,c)*(1-rng.uniform(0,.012))
        out.append({"time": int((now-timedelta(days=i)).timestamp()), "open": round(o,2), "high": round(h,2), "low": round(l,2), "close": round(c,2)})
        price=c
    return out
