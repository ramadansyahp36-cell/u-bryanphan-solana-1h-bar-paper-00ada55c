"""Causal dip-and-breakout paper bot for the solana-bars-1h template.

Two long-only sleeves over the hourly bars, decided only from bars already
seen (warm-up bars included, orders only once the scored window starts):

* Dip sleeve: an asset that fell at least 3% over the last 8 bars without
  crashing more than 12% over 24 bars is bought at 24% of equity (just under
  the 25% weight cap). It is sold on a +3.5% rebound, a -5.5% stop, or after
  33 bars, whichever comes first. On the published dev window this kind of
  washout entry was the only family that stayed profitable after the 10 bps
  fee, 5 bps slippage and pool impact; hourly momentum rotation and plain
  regime switching both churned themselves negative.
* Breakout sleeve: an asset up at least 4.5% over 12 bars and above its
  12-bar EMA is bought at 18% of equity, sold on a 3% trailing give-back,
  a -3% stop, or after 24 bars. This keeps the bot invested when the final
  window trends up with no dips to buy.

If the window is nearly over and fewer than 8 fills have happened (the
guardrail minimum), the dip threshold eases to 1.8% so the entry still
qualifies. Everything is deterministic: no clock, no randomness, sorted
symbol order, integer quote units for order sizes.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

DIP_DROP = 0.03          # 8-bar fall that arms a dip buy
DIP_DROP_LATE = 0.018    # eased threshold late in a quiet window
DIP_LOOKBACK = 8
CRASH_GUARD = 0.12       # skip dips inside a 24-bar crash deeper than this
DIP_WEIGHT = 0.24
DIP_TAKE = 0.035
DIP_STOP = 0.055
DIP_MAX_HOLD = 33

TREND_RISE = 0.045       # 12-bar rise that arms a breakout buy
TREND_WEIGHT = 0.18
TREND_TRAIL = 0.03
TREND_STOP = 0.03
TREND_MAX_HOLD = 24

MAX_SLIPPAGE_BPS = 300   # wide enough for a volatile next open, still a bound
MIN_FILLS = 8            # guardrail: at least 8 trades
LATE_BAR = 58            # scored bars after which the dip threshold eases

closes = {}              # symbol -> [log close, ...] in arrival order
open_trades = {}         # symbol -> dict(kind, entry_log, peak_log, seq)
cooldown_until = {}      # symbol -> seq before which it is not re-bought
fills = 0
COOLDOWN_BARS = 6        # after an exit, let the same washout settle


def ema_log(values, span):
    alpha = 2.0 / (span + 1)
    out = values[0]
    for v in values[1:]:
        out = alpha * v + (1.0 - alpha) * out
    return out


def on_batch(state, batch):
    global fills
    for bar in batch["bars"]:
        closes.setdefault(bar["symbol"], []).append(math.log(int(bar["c"])))
    fills += sum(1 for f in batch["fills"] if f["status"] == "filled")
    if state.warming_up:
        return []

    scored_seq = state.seq - state.warmup_bars
    dip_drop = DIP_DROP_LATE if (scored_seq >= LATE_BAR and fills < MIN_FILLS) else DIP_DROP
    orders = []
    candidates = []  # (priority, symbol, kind, weight); deepest washout first

    for symbol in sorted(closes):
        hist = closes[symbol]
        if len(hist) < 25:
            continue
        last = hist[-1]
        held = state.positions.get(symbol)
        trade = open_trades.get(symbol)

        if held is not None and trade is not None:
            trade["peak_log"] = max(trade["peak_log"], last)
            gain = last - trade["entry_log"]
            age = state.seq - trade["seq"]
            if trade["kind"] == "dip":
                exit_now = gain > DIP_TAKE or gain < -DIP_STOP or age >= DIP_MAX_HOLD
            else:
                exit_now = (
                    trade["peak_log"] - last > TREND_TRAIL
                    or gain < -TREND_STOP
                    or age >= TREND_MAX_HOLD
                )
            if exit_now:
                orders.append({
                    "side": "sell",
                    "symbol": symbol,
                    "qty": held.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
                del open_trades[symbol]
                cooldown_until[symbol] = state.seq + COOLDOWN_BARS
            continue

        if held is not None:
            continue  # a position we did not open this run: leave it alone
        if state.seq < cooldown_until.get(symbol, -1):
            continue

        fall = hist[-1 - DIP_LOOKBACK] - last
        if fall > dip_drop and last - hist[-25] > -CRASH_GUARD:
            candidates.append((-fall, symbol, "dip", DIP_WEIGHT))
        elif last - hist[-13] > TREND_RISE and last > ema_log(hist[-24:], 12):
            candidates.append((-(last - hist[-13]) / 2, symbol, "trend", TREND_WEIGHT))

    # Cash is finite and the weight cap binds per symbol, so when several
    # assets wash out on the same bar the deepest fall gets funded first
    # instead of whichever ticker sorts first.
    cash_left = state.cash
    for _priority, symbol, kind, weight in sorted(candidates):
        spend = int(state.equity * weight)
        spend = min(spend, state.weight_room(symbol), cash_left)
        if spend < int(state.hello["fees"]["min_notional_quote_units"]):
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": spend,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
        cash_left -= spend
        open_trades[symbol] = {
            "kind": kind,
            "entry_log": closes[symbol][-1],
            "peak_log": closes[symbol][-1],
            "seq": state.seq,
        }

    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
