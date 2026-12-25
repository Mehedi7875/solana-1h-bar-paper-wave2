import math
import main

up = [100 * (1.004 ** i) for i in range(60)]
down = [100 * (0.996 ** i) for i in range(60)]
crash = [100.0] * 52 + [96, 93, 90, 88, 87, 86.5, 86, 87]
flat = [100 + math.sin(i) * 0.2 for i in range(60)]

assert max(main.decide_all({"SOL": up}).values()) > 0
assert main.decide_all({"SOL": down})["SOL"] == 0.0
assert main.decide_all({"SOL": crash})["SOL"] > 0
assert main.decide_all({"SOL": flat})["SOL"] == 0.0
assert sum(main.decide_all({"SOL": up, "BONK": up}).values()) <= 1.0
print("ALL TESTS PASS")
