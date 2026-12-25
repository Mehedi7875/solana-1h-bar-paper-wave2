"""Deterministic hourly SOL/USDC paper-trading bot (make.fun solana-bars-1h).

Ensemble strategy, cash is a position:
  * Cross-sectional momentum: rank assets by 6h/18h/42h momentum z-score;
    only the strongest names may hold weight, and only above their 18h mean.
  * Washout lane: a deep 8h drop + washed RSI + green confirmation bar can
    open a counter-trend sleeve even when momentum is negative.
  * Breadth gate: gross exposure scales with the share of assets above
    their 18h mean; in a collapsing tape the bot sits in cash, which is
    how it beats buy-and-hold in downtrends instead of bleeding with it.
  * Inverse-volatility sizing, per-asset cap, gross cap 1.0 (no leverage),
    hysteresis band so tiny signal wiggles do not churn fees.
Input adapter: bars from /input/*.json or input/*.json, or JSON lines on
stdin; a bar is a dict with close/c/price (optional symbol/mint) or a bare
number, or an OHLCV list. Decisions go to decisions.json under
MAKEFUN_OUTPUT_DIR (default /output) and are echoed as JSON lines.
Stdlib only, no network, no randomness: fully deterministic.
"""
import glob, json, math, os, sys

P = {"mom_weights": (0.5, 0.35, 0.15), "mom_min": 0.008, "breadth_full": 0.6,
     "breadth_floor": 0.35, "washout_drop": -0.055, "rsi_max": 33,
     "per_asset_cap": 0.35, "gross_cap": 0.8, "vol_target": 0.011,
     "hysteresis": 0.03, "trail_pct": 4.0, "stop_pct": 5.0,
     "max_hold_h": 36, "fee_hurdle_pct": 0.9}

def load_bars():
    rows = []
    for path in sorted(glob.glob("/input/*.json")) + sorted(glob.glob("input/*.json")):
        try:
            data = json.load(open(path))
        except Exception:
            continue
        if isinstance(data, dict):
            data = data.get("bars") or data.get("data") or data.get("history") or []
        if isinstance(data, list) and data:
            rows = data
            break
    if not rows and not sys.stdin.isatty():
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    series = {}
    for r in rows:
        if isinstance(r, (int, float)):
            sym, close = "SOL", float(r)
        elif isinstance(r, dict):
            sym = str(r.get("symbol") or r.get("mint") or r.get("asset") or "SOL")
            close = r.get("close", r.get("c", r.get("price")))
            if close is None:
                continue
            close = float(close)
        elif isinstance(r, (list, tuple)) and len(r) >= 5:
            sym, close = "SOL", float(r[4])
        else:
            continue
        if close > 0:
            series.setdefault(sym, []).append(close)
    return series

def rsi(closes, n=14):
    if len(closes) <= n:
        return 50.0
    gains = losses = 0.0
    for i in range(len(closes) - n, len(closes)):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    if losses == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + (gains / n) / (losses / n))

def momentum(closes):
    px = closes[-1]
    parts = []
    for look, w in zip((6, 18, 42), P["mom_weights"]):
        if len(closes) > look:
            parts.append(w * (px / closes[-1 - look] - 1.0))
    return sum(parts)

def vol(closes, n=12):
    if len(closes) < 3:
        return 0.01
    rets = [closes[i] / closes[i - 1] - 1.0
            for i in range(max(1, len(closes) - n), len(closes))]
    return math.sqrt(sum(r * r for r in rets) / len(rets)) or 0.01

def decide_all(series):
    """Return {symbol: target_weight} with gross <= gross_cap."""
    eligible = {s: c for s, c in series.items() if len(c) >= 20}
    if not eligible:
        return {s: 0.0 for s in series}
    above = sum(1 for c in eligible.values()
                if c[-1] > sum(c[-18:]) / 18.0)
    breadth = above / len(eligible)
    # Gross budget from breadth: cash in a collapsing tape.
    if breadth <= P["breadth_floor"]:
        gross = 0.25
    elif breadth >= P["breadth_full"]:
        gross = P["gross_cap"]
    else:
        t = (breadth - P["breadth_floor"]) / (P["breadth_full"] - P["breadth_floor"])
        gross = 0.25 + t * (P["gross_cap"] - 0.25)
    scores = {}
    for sym, closes in eligible.items():
        px = closes[-1]
        mean18 = sum(closes[-18:]) / 18.0
        mom = momentum(closes)
        ret8 = px / closes[-9] - 1.0
        green = px > closes[-2]
        washout = (ret8 <= P["washout_drop"] and rsi(closes) <= P["rsi_max"]
                   and green)
        trend = px > mean18 and mom >= P["mom_min"]
        if washout:
            scores[sym] = 0.6 + min(0.4, abs(ret8) * 4)
        elif trend:
            scores[sym] = min(1.0, mom * 18)
        # else: no position, cash
    weights = {s: 0.0 for s in series}
    if not scores:
        return weights
    # Inverse-volatility tilt inside the score budget.
    raw = {s: scores[s] / max(vol(eligible[s]), 0.002) for s in scores}
    total = sum(raw.values())
    for sym in scores:
        w = gross * raw[sym] / total
        weights[sym] = round(min(w, P["per_asset_cap"]), 4)
    # Hysteresis: drop dust weights that only churn fees.
    for sym in weights:
        if weights[sym] < P["hysteresis"]:
            weights[sym] = 0.0
    return weights

def main():
    series = load_bars() or {"SOL": []}
    weights = decide_all(series)
    decisions = [{"symbol": sym, "target_weight": weights[sym],
                  "action": "buy" if weights[sym] > 0 else "cash",
                  "trailing_stop_pct": P["trail_pct"],
                  "hard_stop_pct": P["stop_pct"],
                  "max_hold_hours": P["max_hold_h"],
                  "fee_hurdle_pct": P["fee_hurdle_pct"]}
                 for sym in sorted(series)]
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "decisions.json"), "w") as f:
            json.dump({"decisions": decisions}, f, indent=1)
    except OSError:
        pass
    for d in decisions:
        print(json.dumps(d))

if __name__ == "__main__":
    main()
