"""Walk-forward backtest of the trend rule on 90d daily closes (grounding for
the demo: shows the rule's behaviour before any live paper trading)."""
import coingecko, paper

def backtest(coin_id, days=90):
    chart = coingecko.market_chart(coin_id, days)
    closes = [c[1] for c in chart["prices"]]
    cash, qty, entry, stop, trades = 10000.0, 0.0, 0.0, 0.0, 0
    equity = []
    for i in range(30, len(closes)):
        window = closes[:i+1]
        price = closes[i]
        if qty > 0:
            stop = max(stop, price - 2 * paper.atr(window))
            sig, _ = paper.decide(window)
            if price <= stop or sig < 0:
                cash += qty * price; qty = 0.0; trades += 1
        if qty == 0:
            sig, strength = paper.decide(window)
            if sig > 0:
                a = paper.atr(window)
                stop = price - 2 * a
                risk = (cash) * 0.02
                qty = min(risk / max(price - stop, 1e-12), cash * 0.5 / price)
                cash -= qty * price; entry = price; trades += 1
        equity.append(cash + qty * price)
    final = equity[-1] if equity else cash
    peak, maxdd = -1, 0.0
    for e in equity:
        peak = max(peak, e); maxdd = max(maxdd, (peak - e) / peak if peak > 0 else 0)
    return {"coin": coin_id, "final_equity": round(final, 2),
            "return_pct": round((final / 10000 - 1) * 100, 2),
            "max_drawdown_pct": round(maxdd * 100, 2), "trades": trades,
            "buy_hold_pct": round((closes[-1] / closes[30] - 1) * 100, 2)}

if __name__ == "__main__":
    import json, sys
    for cid in (sys.argv[1:] or ["solana", "jupiter-exchange-solana"]):
        print(json.dumps(backtest(cid)))
