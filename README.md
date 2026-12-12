# The Loop Core (v2.4.0)

A zero-dependency, deterministic 3D hybrid dynamical state machine (Recursive Equilibrium Framework) built for Layer 7 runtime governance.

Standard 1D rate limiters (AIMD, PID, binary circuit breakers) either panic-cut on isolated network stalls or stay blind to low-latency runaway loops. The Loop Core governs multi-dimensional stress in under 10 microseconds per tick with 100% bit-for-bit IEEE-754 parity across CPython and Node.js V8.

## Core Features

- **Pole-Free Rational Barrier & Sanitization:** Absorbs NaN, Infinity, -Infinity, and extreme spikes (1e9) without crashing, dividing by zero, or poisoning state.
- **5-State Asymmetric Hysteresis:** Enforces structured state transitions (INIT -> STABLE -> VOLATILE -> RECOVERY -> CONTRACTIVE -> STABLE) to prevent threshold flapping.
- **Algebraic SO(3) Cayley Resets:** Folds runaway state vectors back inside a bounded radius under sustained force.
- **3D Orthogonal Swirl Coupling:** Tracks angular momentum (swirl) across three simultaneous telemetry axes (latency, arrival velocity, timeouts).
- **Golden Ratio (phi) Load-Shedding Clutch:** Modulates concurrency ceilings smoothly without hard binary cutoffs.
- **Bit-for-Bit Determinism:** Identical 64-bit floating-point trajectories across Python and JavaScript for cryptographic auditing and replay.

---

## Verified Unique Behaviors

Generated directly from SovereignLoopCoreV24 via showcase_unique_behaviors.py (full report in [UNIQUE_BEHAVIORS_REPORT.md](UNIQUE_BEHAVIORS_REPORT.md)):

| Behavior | Status | Observed Output |
| :--- | :---: | :--- |
| **1. Pole-Free Barrier & Input Sanitization** | PASS | Finite after NaN/Inf/1e9 shock / energy=34376941012508.75 |
| **2. 5-State Asymmetric Hysteresis** | PASS | INIT -> STABLE -> VOLATILE -> RECOVERY -> CONTRACTIVE -> STABLE |
| **3. Algebraic SO(3) Cayley Resets** | PASS | zPlus resets=57 / max_radius=94.8709 |
| **4. 3D Orthogonal Swirl Coupling** | PASS | Peak 3D angular momentum (swirl)=119.6608 |
| **5. Bit-for-Bit IEEE-754 Determinism** | PASS | SHA-256 match: d68172af5b148b40... |
| **6. Zero-Dependency Compute Speed** | PASS | 184,726 ops/sec (5.41 us/step) |

---

## Empirical Benchmarks (PQC Jitter & AI-Agent Loops)

All four controllers were tested back-to-back in run_all_benchmarks.py (SEED=42, 6,000 ticks at 10 ms/tick) with fixed parameters and zero per-scenario tuning. Raw data is exported to [all_benchmarks_summary.csv](all_benchmarks_summary.csv).

### Summary: Where Loop Core Wins (and Where AIMD Wins)

| Scenario | Winner | Key Result | Engineering Takeaway |
| :--- | :--- | :--- | :--- |
| **1. Clean Capacity Drop** (50 to 25 slots, 11.2% stalls) | **AIMD** | 829.0 vs 737.6 req/s | A 1D reactive limiter is still the best tool for a single clean latency cliff. |
| **2. PQC Middlebox Jitter** (15% isolated 150 ms stalls, healthy 50-slot server) | **Loop Core v2.4** | **+13.5% goodput** (904.1 vs 796.4 req/s) | AIMD panic-cuts on isolated stalls; Loop Core absorbs them via energy integration. |
| **3. Runaway AI-Agent Burn Loop** (10x arrival bursts, flat 26.8 ms latency) | **Loop Core v2.4** | **-60.2% spend** (.82 vs .18) | Latency-only limiters stay blind; Loop Core catches arrival velocity directly. |

### Full Benchmark Tables

**Scenario 1: Capacity Drop (stall=11.2%, p23_slots=25)**

| Controller | Goodput (req/s) | P3 Burn ($) | P2-P3 p99 (ms) | Recov (s) | Flap (std) | Us/tick |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Static_50 | 608.9 | 12.42 | 739.3 | 1.0 | 0.00 | 0.24 |
| AIMD | 829.0 | 67.11 | 181.3 | 0.0 | 4.14 | 0.64 |
| PID | 348.7 | 8.04 | 3099.6 | 15.0 | 27.73 | 0.94 |
| **LoopCore_v2.4** | **737.6** | **44.45** | **314.8** | **0.0** | **8.43** | **8.67** |

**Scenario 2: PQC Middlebox Jitter (stall=15.0%, p23_slots=50)**

| Controller | Goodput (req/s) | P3 Burn ($) | P2-P3 p99 (ms) | Recov (s) | Flap (std) | Us/tick |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Static_50 | 1091.6 | 142.85 | 176.8 | 0.0 | 0.00 | 0.25 |
| AIMD | 796.4 | 56.91 | 176.8 | 0.0 | 5.01 | 0.75 |
| PID | 525.2 | 22.43 | 1617.8 | 15.0 | 43.71 | 1.02 |
| **LoopCore_v2.4** | **904.1** | **64.53** | **176.8** | **0.0** | **12.90** | **7.86** |

**Scenario 3: Runaway AI-Agent Burn Loop (stall=0.0%, p23_slots=200)**

| Controller | Goodput (req/s) | P3 Burn ($) | P2-P3 p99 (ms) | Recov (s) | Flap (std) | Us/tick |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Static_50 | 1277.3 | 203.18 | 26.8 | 0.0 | 0.00 | 0.25 |
| AIMD | 1409.3 | 288.18 | 26.8 | 0.0 | 0.00 | 0.58 |
| PID | 1257.3 | 288.18 | 26.8 | 0.0 | 0.00 | 4.52 |
| **LoopCore_v2.4** | **1116.3** | **114.82** | **26.8** | **0.0** | **16.36** | **11.16** |

---

## Quick Start & Reproduction

Requires Python 3.x (zero external packages).

```bash
python showcase_unique_behaviors.py
python run_all_benchmarks.py
```

---

## Provenance & Prior Art

- **Sealed Release Tag:** v2.4.0 (7217a9e)
- **Zenodo Prior Art DOI:** 10.5281/zenodo.23924381
- **Public Interface Spec:** [github.com/jasoncolonghi-del/the-loop-core-spec](https://github.com/jasoncolonghi-del/the-loop-core-spec)

## Live LLM API Proof: Gemini Burn-Loop Governance

To validate **The Loop Core v2.4.0** (`SovereignLoopCoreV24`) against a live metered LLM API, `test_gemini_burn_loop.py` runs an autonomous debugging agent against `gemini-3.5-flash-lite` across three scenarios:

1. **Run A (Raw Burn):** Ungoverned agent hits a broken tool (`503 Service Unavailable`) for 10 consecutive turns.
2. **Run B (Loop Core Governed):** Same broken tool, governed by `SovereignLoopCoreV24.step(dt, flux)` using a 3D flux vector `[tokens / 100.0, turn, error_signal]`.
3. **Run C (Healthy Control):** Governed agent hits two transient `503` errors, then receives `200 OK` on Turn 3—verifying zero false trips during normal recovery.

### Verified Results (`LIVE_GEMINI_TOKEN_PROOF.txt`)

| Scenario | API Calls | Total Tokens | Outcome |
| :--- | :---: | :---: | :--- |
| **Run A — Raw Burn (Ungoverned)** | 10 | 4,715 | Full 10-turn quadratic context bloat |
| **Run B — Loop Core v2.4.0** | 5 | 1,420 | Tripped `VOLATILE` at Turn 5 — **69.9% token reduction (3,295 saved)** |
| **Run C — Healthy Control** | 3 | 1,001 | Stayed `INIT` → `STABLE`, completed cleanly (**0 false trips**) |

### Reproduce Locally

Requires Python 3.10+, `loop_core_v2_4.py` in the working directory, and a [Google AI Studio API key](https://aistudio.google.com/apikey).

**PowerShell:**
```powershell
pip install google-genai
$env:GEMINI_API_KEY="YOUR_API_KEY"
python test_gemini_burn_loop.py | Tee-Object -FilePath LIVE_GEMINI_TOKEN_PROOF.txt
```

**Bash:**
```bash
pip install google-genai
export GEMINI_API_KEY="YOUR_API_KEY"
python test_gemini_burn_loop.py | tee LIVE_GEMINI_TOKEN_PROOF.txt
```

