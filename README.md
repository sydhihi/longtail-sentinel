# LongTail Sentinel

An autonomous agent that researches Solana's long-tail tokens and paper-trades
them, grounded entirely in live CoinGecko data. Built for the Superteam x
CoinGecko **Long Tail** hackathon (AI Agents track).

## What it does
1. **Research** — scans the Solana-ecosystem token universe on CoinGecko
   (price, volume, market cap, 1h/24h/7d/30d changes) and scores momentum x
   liquidity, with tradability floors (24h volume, market cap, stablecoins
   excluded).
2. **Decide** — confirms trends on 90 days of daily closes (10d vs 30d SMA +
   7d momentum must agree) before acting; every decision records the exact
   CoinGecko figures behind it.
3. **Act (paper)** — opens paper positions sized by ATR risk (2% of equity at
   a 2xATR stop, trailing), exits on stop or trend break. No real funds.
4. **Verify on Solana** — token mints are checked against Solana mainnet RPC
   (decimals, supply, mint/freeze authority), and each decision report is hash-chained to the previous one (tamper-evident); when devnet faucet SOL is available the hash is also anchored in a Solana devnet Memo transaction.
   SHA-256 hash is anchored in a Solana devnet Memo transaction, so the
   decision trail is tamper-evident.
5. **Report** — a static dashboard (`report.py`) renders the equity curve,
   latest decisions, and the scored universe.

## Why it is grounded
- Scores use only CoinGecko fields returned in the same API response.
- A token with a high score but an unconfirmed trend is WATCHed, not bought —
  the report says why.
- `backtest.py` walk-forward tests the exact live rule on 90d of daily data
  before any paper capital moves.

## Run
```bash
pip install requests solders
python agent.py      # one research-decide-act cycle
python backtest.py solana jupiter-exchange-solana
python report.py     # dashboard.html
```
Set `COINGECKO_API_KEY` to use the Analyst plan endpoints; the public API
works without a key at lower rate limits.

## Solana usage
- Mainnet RPC reads verify every traded token's mint on-chain.
- Devnet Memo transactions anchor decision-report hashes (free; devnet SOL
  from the faucet, no real funds anywhere in the system).
