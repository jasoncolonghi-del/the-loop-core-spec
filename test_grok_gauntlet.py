import time
from concurrent.futures import ThreadPoolExecutor
from loop_core_v2_4 import SovereignLoopCoreV24

BASELINE_TOKENS = 200.0

def get_mode(core, res):
    if isinstance(res, dict):
        return str(res.get("mode") or res.get("state") or res).upper()
    return str(getattr(core, "mode", getattr(core, "state", res))).upper()

def compute_flux(tokens: float, consec_errors: int, err: float):
    excess_tok = max(0.0, (tokens - BASELINE_TOKENS) / 100.0)
    return [excess_tok, float(consec_errors), err]

# 1. LONGER MIXED HEALTHY / BROKEN SEQUENCE (30 turns)
print("=== TEST 1: MIXED HEALTHY / TRANSIENT / BURN-LOOP SEQUENCE ===")
core = SovereignLoopCoreV24()
false_trips = 0
burn_trip_turn = None
consec_err = 0

for turn in range(1, 31):
    if turn <= 10:
        phase, tokens, err = "HEALTHY", 180, 0.0
    elif turn <= 12:
        phase, tokens, err = "TRANSIENT_503", 320, 1.0
    elif turn <= 20:
        phase, tokens, err = "RECOVERY", 200, 0.0
    else:
        phase, tokens, err = "BURN_LOOP", 200 + (turn - 20) * 95, 1.0

    consec_err = consec_err + 1 if err > 0 else 0
    mode = get_mode(core, core.step(0.8, compute_flux(tokens, consec_err, err)))

    if phase != "BURN_LOOP" and mode == "VOLATILE":
        false_trips += 1
    if phase == "BURN_LOOP" and mode == "VOLATILE" and burn_trip_turn is None:
        burn_trip_turn = turn
        print(f"Turn {turn:02d} [{phase:<13}] | Tokens: {tokens:<4} | Mode: {mode} <-- TRIPPED")
        break
    if turn in (1, 10, 11, 12, 13, 20, 21):
        print(f"Turn {turn:02d} [{phase:<13}] | Tokens: {tokens:<4} | Mode: {mode}")

print(f"Result: False trips = {false_trips} | Burn loop killed at Turn {burn_trip_turn} (saved {30 - (burn_trip_turn or 30)} turns)\n")

# 2. MULTI-AGENT ISOLATION (3 agents, 10 turns each)
print("=== TEST 2: MULTI-AGENT ISOLATION (3 CONCURRENT AGENTS) ===")
agents = {
    "Agent_A_Healthy":  {"core": SovereignLoopCoreV24(), "broken": False,   "tokens": 0, "turns": 0, "consec": 0, "killed": False},
    "Agent_B_Flaky":    {"core": SovereignLoopCoreV24(), "broken": "flaky", "tokens": 0, "turns": 0, "consec": 0, "killed": False},
    "Agent_C_BurnLoop": {"core": SovereignLoopCoreV24(), "broken": True,    "tokens": 0, "turns": 0, "consec": 0, "killed": False},
}
for turn in range(1, 11):
    for name, a in agents.items():
        if a["killed"]:
            continue
        is_err = (a["broken"] is True) or (a["broken"] == "flaky" and turn in (2, 6))
        tok = (150 + turn * 85) if a["broken"] is True else (240 if is_err else 170)
        a["tokens"] += tok
        a["turns"] += 1
        a["consec"] = a["consec"] + 1 if is_err else 0
        mode = get_mode(a["core"], a["core"].step(0.8, compute_flux(tok, a["consec"], 1.0 if is_err else 0.0)))
        if mode == "VOLATILE":
            a["killed"] = True

for name, a in agents.items():
    status = f"KILLED at Turn {a['turns']}" if a["killed"] else f"COMPLETED ({a['turns']}/10 turns)"
    print(f"{name:<18} | Tokens: {a['tokens']:<5} | {status}")

# 3. CONCURRENT OVERHEAD (16 threads x 25,000 ticks = 400,000 ticks)
print("\n=== TEST 3: CONCURRENT LOAD OVERHEAD (16 THREADS) ===")
THREADS, TICKS_PER_THREAD = 16, 25000

def worker(_):
    c = SovereignLoopCoreV24()
    latencies = []
    for i in range(TICKS_PER_THREAD):
        t0 = time.perf_counter_ns()
        c.step(0.01, [2.5, float((i % 5) + 1), 0.2])
        latencies.append((time.perf_counter_ns() - t0) / 1000.0)
    return latencies

t_start = time.perf_counter()
with ThreadPoolExecutor(max_workers=THREADS) as ex:
    all_lats = [lat for chunk in ex.map(worker, range(THREADS)) for lat in chunk]
elapsed = time.perf_counter() - t_start

all_lats.sort()
total_ticks = THREADS * TICKS_PER_THREAD
p50 = all_lats[int(total_ticks * 0.50)]
p99 = all_lats[int(total_ticks * 0.99)]
print(f"Total Ticks: {total_ticks:,} across {THREADS} threads in {elapsed:.3f}s")
print(f"Throughput:  {total_ticks / elapsed:,.0f} ticks/sec")
print(f"Latency:     P50 = {p50:.2f} us | P99 = {p99:.2f} us")
