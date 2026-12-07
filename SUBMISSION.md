Title: LongTail Sentinel — an autonomous Solana long-tail research & paper-trading agent grounded in CoinGecko data

Short description:
LongTail Sentinel is an autonomous AI agent that researches Solana's long-tail tokens with live CoinGecko data and paper-trades them under strict risk rules. It scans the Solana-ecosystem universe (price, volume, market cap, 1h/24h/7d/30d changes), scores momentum × liquidity with tradability floors, and only acts when a 90-day trend check (10d vs 30d SMA + 7d momentum) agrees. Positions are ATR-sized (2% risk, 2×ATR trailing stop, trend-break exit). Every decision records the exact CoinGecko figures behind it, token mints are verified against Solana mainnet RPC (decimals, supply, mint/freeze authority), and decision reports are SHA-256 hash-chained — with devnet Memo anchoring when faucet SOL is available — so the agent's reasoning trail is tamper-evident. A walk-forward backtest of the exact live rule shows it staying in cash through a −43.92% SOL drawdown instead of buying the dip. No real funds are ever used.

Links:
- GitHub: https://github.com/sydhihi/longtail-sentinel
- Demo video (84s, in repo): https://github.com/sydhihi/longtail-sentinel/blob/main/demo.mp4
- Wallet: 47SK8oKa5ZoCL2w8ydRq9aMFqVNq3jJRCvbVQkZEo9nz

How CoinGecko data is used:
CoinGecko is the agent's only market-data source: /coins/markets for the Solana-ecosystem universe (price, volume, market cap, multi-horizon changes) drives scoring; /coins/{id}/market_chart (90d daily closes) drives trend confirmation and the walk-forward backtest. The client works on the public API and upgrades to Analyst endpoints when COINGECKO_API_KEY is set. Every stored decision cites the exact CoinGecko fields it was based on — no figure is invented.

How Solana is used:
Solana mainnet RPC verifies every candidate token's mint (decimals, supply, mint/freeze authority) before the agent will consider it tradable. Decision-report hashes are anchored in Solana devnet Memo transactions (free devnet SOL), making the agent's audit trail publicly checkable.
