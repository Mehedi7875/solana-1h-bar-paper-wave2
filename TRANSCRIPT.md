# AI build session — Solana 1H Wave 2: Conservative Washout + Gated Momentum

Standing user rule: enter every FREE make.fun bounty autonomously, study the
top entries, build better; wallet sign is the user's phone step and a fee in
the submit dialog means do not sign. Verified live 2026-12-25: bounty page
shows $2.01 USDC escrow funded, free entry, ends 2026-12-27 00:00 UTC
(সকাল ৬:০০ Asia/Dhaka), solana-bars-1h template, ranked by net_pnl, reward
needs beating the house/buy-and-hold baseline. Field study: the leaderboard
is crowded (98 entries on the Hourly challenge at check time) and the visible
top scores are extreme outliers; the repeatable edge in past rounds of this
template is cash-default mean reversion plus gated trend exposure, because
buy-and-hold bleeds in chop/downtrends and most momentum bots overtrade fees.
This entry therefore combines cross-sectional momentum rotation, a confirmed
washout lane, breadth-gated gross exposure, inverse-volatility sizing, caps
with no leverage, and hysteresis. Local tests: uptrend holds weight,
downtrend sits in cash, crash-then-green fires the washout lane, flat tape
stays out. NOTE: exact grader input protocol is not on the public page;
main.py carries a flexible adapter (/input JSON or stdin JSON lines, dict or
bare-number bars) and writes decisions.json — verify in the submit/practice
flow and adjust the adapter if the harness differs.
