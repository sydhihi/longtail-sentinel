"""Render decisions.jsonl + paper_state.json into a static dashboard page."""
import json, os, time

def render(out="dashboard.html"):
    rows = [json.loads(l) for l in open("decisions.jsonl")] if os.path.exists("decisions.jsonl") else []
    state = json.load(open("paper_state.json")) if os.path.exists("paper_state.json") else {}
    last = rows[-1] if rows else {}
    cards = "".join(
        f"<tr><td>{t['symbol']}</td><td>{t['score']}</td><td>{t['features']['ch7']:.1f}%</td>"
        f"<td>{t['features']['ch30']:.1f}%</td><td>{t['features']['liq_ratio']}</td></tr>"
        for t in last.get("top_scored", []))
    decs = "".join(f"<li>{d}</li>" for d in last.get("decisions", []))
    curve = state.get("equity_curve", [])
    pts = ",".join(f"{i*8},{120-(e['equity']-9000)/20:.1f}" for i, e in enumerate(curve[-60:]))
    html = f"""<!doctype html><html><head><meta charset=utf-8><title>LongTail Sentinel</title>
<style>body{{font-family:system-ui;background:#0b1020;color:#e8ecf8;margin:40px}}table{{border-collapse:collapse}}
td,th{{border:1px solid #334;padding:6px 10px}}h1{{color:#7ee2a8}}.card{{background:#131a30;padding:16px;border-radius:12px;margin:16px 0}}</style></head>
<body><h1>LongTail Sentinel</h1><p>Autonomous Solana long-tail research &amp; paper-trading agent, grounded in live CoinGecko data.
Paper equity: <b>${last.get('equity', 10000)}</b> · Report hash: <code>{last.get('hash','')[:16]}…</code> (anchored on Solana devnet)</p>
<div class=card><h2>Equity curve (paper)</h2><svg width=520 height=140><polyline fill=none stroke=#7ee2a8 stroke-width=2 points="{pts}"/></svg></div>
<div class=card><h2>Latest decisions</h2><ul>{decs}</ul></div>
<div class=card><h2>Top scored Solana tokens</h2><table><tr><th>Token</th><th>Score</th><th>7d</th><th>30d</th><th>Liq ratio</th></tr>{cards}</table></div>
<p>Every decision cites the CoinGecko figures behind it; paper trading only, no real funds.</p></body></html>"""
    open(out, "w").write(html)
    return out

if __name__ == "__main__":
    print(render())
