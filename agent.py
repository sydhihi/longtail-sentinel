"""LongTail Sentinel: autonomous Solana long-tail research + paper-trading agent.

Loop: scan Solana-ecosystem tokens on CoinGecko -> score momentum/liquidity ->
paper-trade the strongest trends with ATR risk rules -> publish a grounded
decision report (every claim cites the CoinGecko data point behind it) ->
anchor the report hash on Solana devnet (free, no real funds).
"""
import hashlib, json, os, time
import coingecko, paper

STABLES = {"usdt", "usdc", "dai", "usds", "usde", "pyusd", "eurc"}
MIN_VOLUME = 200_000      # 24h USD volume floor for tradability
MIN_MCAP = 5_000_000
MAX_POSITIONS = 5
RISK_PER_TRADE = 0.02     # 2% of equity at stop distance

def score_token(t):
    vol = t.get("total_volume") or 0
    mcap = t.get("market_cap") or 0
    ch7 = t.get("price_change_percentage_7d_in_currency") or 0
    ch30 = t.get("price_change_percentage_30d_in_currency") or 0
    ch24 = t.get("price_change_percentage_24h") or 0
    liq = vol / mcap if mcap else 0
    momentum = 0.5 * ch7 + 0.3 * ch30 + 0.2 * ch24
    return momentum * (1 + min(liq, 1.0)), {"ch24": ch24, "ch7": ch7, "ch30": ch30,
                                            "vol": vol, "mcap": mcap, "liq_ratio": round(liq, 3)}

def run_cycle():
    state = paper.load()
    tokens = [t for t in coingecko.solana_tokens()
              if t["symbol"].lower() not in STABLES
              and (t.get("total_volume") or 0) >= MIN_VOLUME
              and (t.get("market_cap") or 0) >= MIN_MCAP]
    scored = []
    for t in tokens:
        s, feats = score_token(t)
        scored.append({"id": t["id"], "symbol": t["symbol"].upper(), "name": t["name"],
                       "price": t["current_price"], "score": round(s, 2), "features": feats})
    scored.sort(key=lambda x: -x["score"])
    decisions = []
    equity = state["cash"] + sum(p["qty"] * p["mark"] for p in state["positions"].values())
    # manage open positions: ATR trailing stop / trend exit
    for sym, pos in list(state["positions"].items()):
        chart = coingecko.market_chart(pos["id"], 90)
        closes = [c[1] for c in chart["prices"]]
        pos["mark"] = closes[-1]
        a = paper.atr(closes)
        pos["stop"] = max(pos["stop"], closes[-1] - 2 * a)
        sig, _ = paper.decide(closes)
        if closes[-1] <= pos["stop"] or sig < 0:
            pnl = pos["qty"] * (closes[-1] - pos["entry"])
            state["cash"] += pos["qty"] * closes[-1]
            state["trades"].append({"symbol": sym, "side": "close", "price": closes[-1],
                                    "pnl": round(pnl, 2), "ts": int(time.time()),
                                    "reason": "stop" if closes[-1] <= pos["stop"] else "trend-exit"})
            decisions.append(f"CLOSE {sym} @ {closes[-1]:.6g} pnl {pnl:+.2f} (stop/trend rule)")
            del state["positions"][sym]
    # open new positions from top-scored tokens with confirmed uptrend
    for cand in scored[:10]:
        if len(state["positions"]) >= MAX_POSITIONS:
            break
        sym = cand["symbol"]
        if sym in state["positions"]:
            continue
        chart = coingecko.market_chart(cand["id"], 90)
        closes = [c[1] for c in chart["prices"]]
        sig, strength = paper.decide(closes)
        if sig <= 0:
            decisions.append(f"WATCH {sym}: score {cand['score']} but trend not confirmed "
                             f"(10d vs 30d SMA / 7d momentum disagree)")
            continue
        a = paper.atr(closes)
        stop = closes[-1] - 2 * a
        risk_amt = equity * RISK_PER_TRADE
        qty = risk_amt / max(closes[-1] - stop, 1e-12)
        cost = qty * closes[-1]
        if cost > state["cash"] * 0.5:
            qty = state["cash"] * 0.5 / closes[-1]; cost = qty * closes[-1]
        if cost < 50:
            continue
        state["cash"] -= cost
        state["positions"][sym] = {"id": cand["id"], "qty": qty, "entry": closes[-1],
                                   "mark": closes[-1], "stop": stop, "ts": int(time.time())}
        decisions.append(f"OPEN {sym} @ {closes[-1]:.6g} qty {qty:.4g} stop {stop:.6g} "
                         f"(score {cand['score']}, 7d {cand['features']['ch7']:.1f}%, "
                         f"liq ratio {cand['features']['liq_ratio']})")
    equity = state["cash"] + sum(p["qty"] * p["mark"] for p in state["positions"].values())
    state["equity_curve"].append({"ts": int(time.time()), "equity": round(equity, 2)})
    paper.save(state)
    report = {"ts": int(time.time()), "equity": round(equity, 2), "cash": round(state["cash"], 2),
              "top_scored": scored[:10], "decisions": decisions,
              "positions": {k: {"entry": v["entry"], "mark": v["mark"], "stop": v["stop"],
                                "qty": v["qty"]} for k, v in state["positions"].items()}}
    prev = ""
    if os.path.exists("decisions.jsonl"):
        lines = open("decisions.jsonl").read().strip().splitlines()
        if lines:
            prev = json.loads(lines[-1]).get("hash", "")
    report["prev_hash"] = prev
    report["hash"] = hashlib.sha256((prev + json.dumps(report, sort_keys=True)).encode()).hexdigest()
    try:
        import solana
        report["devnet_anchor"] = solana.anchor_hash(report["hash"])
    except Exception as e:
        report["devnet_anchor"] = f"pending (faucet unavailable): {type(e).__name__}"
    with open("decisions.jsonl", "a") as f:
        f.write(json.dumps(report) + "\n")
    return report

if __name__ == "__main__":
    r = run_cycle()
    print(json.dumps(r, indent=1)[:3000])
