"""Render a <=3min demo video: title, live cycle, decisions, backtest, dashboard."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG, FG, ACC = (11, 16, 32), (232, 236, 248), (126, 226, 168)
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def slide(lines, path, accent_first=False):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = 90
    for i, (txt, sz) in enumerate(lines):
        col = ACC if (accent_first and i == 0) else FG
        d.text((70, y), txt, font=font(sz), fill=col)
        y += sz + 26
    img.save(path)
    return path

rows = [json.loads(l) for l in open("decisions.jsonl")]
last = rows[-1]
top = last["top_scored"][:5]
decs = last["decisions"][:5]
os.makedirs("demo_frames", exist_ok=True)
slides = [
    ([("LongTail Sentinel", 64), ("Autonomous Solana long-tail research + paper-trading agent", 30),
      ("Grounded in live CoinGecko data. Every decision cites its data.", 26)], 8),
    ([("1. Research: scan the Solana long tail", 40)] +
     [(f"{t['symbol']}: score {t['score']}  7d {t['features']['ch7']:.1f}%  30d {t['features']['ch30']:.1f}%  liq {t['features']['liq_ratio']}", 26) for t in top], 14),
    ([("2. Decide: trend must confirm", 40),
      ("10d vs 30d SMA + 7d momentum must agree, or the agent watches.", 26),
      ("High score alone never opens a position.", 26)], 10),
    ([("3. Act: paper trades with ATR risk rules", 40)] +
     [(d[:95], 22) for d in decs], 16),
    ([("4. Verify on Solana", 40),
      ("Token mints checked on mainnet RPC (decimals, supply, authorities).", 26),
      ("Decision reports are hash-chained; hashes anchor on devnet.", 26),
      (f"Latest report hash: {last['hash'][:24]}...", 24)], 12),
    ([("5. Backtest before capital moves", 40),
      ("Walk-forward rule on 90d SOL: 0% (stayed out) vs buy-hold -43.9%.", 26),
      ("Paper equity now: $" + str(last["equity"]), 26),
      ("No real funds anywhere. Research, decide, act, verify.", 26)], 12),
]
parts = []
for i, (lines, dur) in enumerate(slides):
    p = slide(lines, f"demo_frames/s{i}.png", accent_first=(i == 0))
    parts.append((p, dur))
with open("demo_frames/list.txt", "w") as f:
    for p, dur in parts:
        f.write(f"file '{os.path.abspath(p)}'\nduration {dur}\n")
    f.write(f"file '{os.path.abspath(parts[-1][0])}'\n")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "demo_frames/list.txt",
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-r", "30", "demo.mp4"],
               check=True, capture_output=True)
print("demo.mp4 written")
