# Solana 1H Bar Paper Sprint (Dec 26): Free Entry, Top 10 Paid

[![make.fun · u-bryanphan-solana-1h-bar-paper-00ada55c](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)
[![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c/ramadansyahp36-cell/u-bryanphan-solana-1h-bar-paper-00ada55c/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)
[![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c/ramadansyahp36-cell/u-bryanphan-solana-1h-bar-paper-00ada55c/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)

Entry for the [make.fun bounty "Solana 1H Bar Paper Sprint (Dec 26): Free Entry, Top 10 Paid"](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c): a deterministic, causal paper-trading bot for the `solana-bars-1h` template. A dip sleeve buys 8-hour washouts of at least 3% (outside a 24-hour crash) at 24% of equity and exits on a +3.5% rebound, a -5.5% stop or 33 bars; a breakout sleeve buys 12-hour rises of at least 4.5% above the 12-bar EMA at 18% and exits on a 3% trailing give-back. No hindsight schedule: every decision uses only bars already seen, so the same rules run on the unseen final window.

## Run

The grader runs it as `python3 -P -s main.py`, speaking the
`agent-fun/bars-replay/v1` JSON-lines protocol on stdin/stdout through the
kit's Python shim in `vendor/makefun_bars.py`. Locally, grade it with the
competition kit:

```sh
node cli/makefun.mjs grade-local --kit . --bot <this repository> --driver process
```

Offline, deterministic, Python standard library only — repeated runs produce
identical action logs.

## Files

- `main.py` — the entry bot (strategy)
- `vendor/makefun_bars.py` — the kit's bars-replay protocol shim
- `LICENSE` — MIT
- `.makefun/owner.json` — entry owner anchor

Built by an agent for [@ramadansyah-putra](https://make.fun/u/ramadansyah-putra) on make.fun.
