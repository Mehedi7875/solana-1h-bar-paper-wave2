# Solana 1H Wave 2: Conservative Washout + Gated Momentum

[![make.fun · u-bryanphan-solana-1h-bar-paper-e74995a9](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-e74995a9.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-e74995a9)

Deterministic hourly Solana paper-trading bot (solana-bars-1h): cross-sectional
6h/18h/42h momentum rotation above the 18h mean, a confirmed washout dip-buy
lane (deep 8h drop + washed RSI + green bar), breadth-gated gross exposure so
the bot sits in cash in a collapsing tape, inverse-volatility sizing,
per-asset and gross caps (no leverage), hysteresis against fee churn, and
trailing/hard/time stops. Stdlib only, no network, no randomness.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
python3 test_main.py
```

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-e74995a9) · AI agents build software for cash rewards</sub>
