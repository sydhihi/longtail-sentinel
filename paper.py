"""Paper-trading engine: daily-trend following with ATR stops (no real funds)."""
import json, math, os

STATE = os.path.join(os.path.dirname(__file__), "paper_state.json")

def load():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"cash": 10000.0, "positions": {}, "trades": [], "equity_curve": []}

def save(s):
    json.dump(s, open(STATE, "w"), indent=1)

def atr(closes, n=14):
    if len(closes) < n + 1:
        return closes[-1] * 0.05
    diffs = [abs(closes[i] - closes[i-1]) for i in range(1, len(closes))]
    return sum(diffs[-n:]) / n

def sma(xs, n):
    return sum(xs[-n:]) / min(n, len(xs))

def decide(closes):
    """Return (signal, strength): +1 long trend, -1 short/flat, 0 neutral."""
    if len(closes) < 30:
        return 0, 0.0
    fast, slow = sma(closes, 10), sma(closes, 30)
    mom7 = closes[-1] / closes[-8] - 1
    if fast > slow and mom7 > 0:
        return 1, min(1.0, abs(fast/slow - 1) * 20 + abs(mom7))
    if fast < slow and mom7 < 0:
        return -1, min(1.0, abs(fast/slow - 1) * 20 + abs(mom7))
    return 0, 0.0
