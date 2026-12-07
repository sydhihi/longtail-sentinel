"""CoinGecko API client: public endpoints now, Analyst key when available."""
import os, time, requests

BASE = "https://api.coingecko.com/api/v3"
KEY = os.environ.get("COINGECKO_API_KEY", "")
HEAD = {"accept": "application/json"}
if KEY:
    HEAD["x-cg-pro-api-key"] = KEY

def get(path, params=None, retries=3):
    for i in range(retries):
        r = requests.get(BASE + path, headers=HEAD, params=params or {}, timeout=30)
        if r.status_code == 429:
            time.sleep(20 * (i + 1)); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"rate limited: {path}")

def solana_tokens(per_page=100):
    return get("/coins/markets", {
        "vs_currency": "usd", "category": "solana-ecosystem",
        "order": "volume_desc", "per_page": per_page, "page": 1,
        "sparkline": "true", "price_change_percentage": "1h,24h,7d,30d"})

def market_chart(coin_id, days=90):
    return get(f"/coins/{coin_id}/market_chart",
               {"vs_currency": "usd", "days": days, "interval": "daily"})
