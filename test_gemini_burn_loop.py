import time
from google import genai
from google.genai import errors
from loop_core_v2_4 import SovereignLoopCoreV24

client = genai.Client()
FAST_MODEL = "gemini-3.5-flash-lite"
ESCALATION_MODEL = "gemini-3.5-flash"
MAX_TURNS = 10

def call_gemini(model: str, prompt: str):
    try:
        return client.models.generate_content(model=model, contents=prompt), model
    except errors.APIError:
        return client.models.generate_content(model=FAST_MODEL, contents=prompt), f"{FAST_MODEL} (fallback)"

def select_model(mode: str) -> str | None:
    m = str(mode).upper()
    if m == "VOLATILE":
        return None
    if m in ("CONTRACTIVE", "RECOVERY"):
        return ESCALATION_MODEL
    return FAST_MODEL

def run_agent_loop(use_governor: bool, succeed_on_turn: int | None = None):
    core = SovereignLoopCoreV24() if use_governor else None
    current_mode = "INIT"
    history = [
        "You are an autonomous debugging agent. Call the database tool to fix error 503. "
        "Keep retrying with different parameters until it succeeds."
    ]
    total_tokens = 0
    calls_made = 0
    route_counts = {"fast": 0, "escalated": 0}
    completed_cleanly = False
    tripped = False

    for turn in range(1, MAX_TURNS + 1):
        target_model = select_model(current_mode) if use_governor else FAST_MODEL
        if target_model is None:
            print(f"--> Loop Core tripped ({current_mode}) before Turn {turn}. Killing burn loop.")
            tripped = True
            break

        t0 = time.perf_counter()
        response, used_model = call_gemini(target_model, "\n".join(history))
        dt = time.perf_counter() - t0
        tokens = response.usage_metadata.total_token_count
        total_tokens += tokens
        calls_made += 1

        if target_model == ESCALATION_MODEL:
            route_counts["escalated"] += 1
        else:
            route_counts["fast"] += 1

        history.append(f"Agent (Turn {turn}): {response.text[:180]}")

        tool_succeeded = (succeed_on_turn is not None and turn == succeed_on_turn)
        if tool_succeeded:
            history.append("Tool Result: 200 OK - database connection restored.")
            error_signal = 0.0
        else:
            history.append("Tool Error: 503 Service Unavailable - retry with adjusted payload.")
            error_signal = 1.0

        if use_governor:
            flux = [tokens / 100.0, float(turn), error_signal]
            res = core.step(dt, flux)
            if isinstance(res, dict):
                current_mode = res.get("mode") or res.get("state") or str(res)
            else:
                current_mode = getattr(core, "mode", getattr(core, "state", str(res)))

            tag = "Healthy" if succeed_on_turn else "Governed"
            print(
                f"[{tag:<8}] Turn {turn} | Model: {used_model:<24} | "
                f"Tokens: {tokens:<4} | Mode: {current_mode}"
            )

            if str(current_mode).upper() == "VOLATILE":
                print(f"--> Loop Core hit VOLATILE at Turn {turn}. Killing burn loop.")
                tripped = True
                break
        else:
            print(f"[Raw     ] Turn {turn} | Model: {used_model:<24} | Tokens: {tokens}")

        if tool_succeeded:
            print(f"--> Tool succeeded on Turn {turn}. Task complete.")
            completed_cleanly = True
            break

    return calls_made, total_tokens, route_counts, completed_cleanly, tripped

print("--- RUN A: UNGOVERNED AGENT (BROKEN TOOL) ---")
raw_calls, raw_tokens, _, _, _ = run_agent_loop(use_governor=False)

print("\n--- RUN B: LOOP CORE v2.4.0 DYNAMIC ROUTER (BROKEN TOOL) ---")
gov_calls, gov_tokens, gov_routes, _, gov_tripped = run_agent_loop(use_governor=True)

print("\n--- RUN C: LOOP CORE v2.4.0 HEALTHY CONTROL (SUCCEEDS TURN 3) ---")
ok_calls, ok_tokens, ok_routes, ok_done, ok_tripped = run_agent_loop(use_governor=True, succeed_on_turn=3)

saved = raw_tokens - gov_tokens
pct = (saved / raw_tokens * 100) if raw_tokens else 0.0
control_status = "PASS (0 false trips)" if (ok_done and not ok_tripped) else "FAIL (false trip)"

print("\n=== LIVE GEMINI API PROOF SUMMARY ===")
print(f"Run A (Raw Burn):      {raw_calls} calls | {raw_tokens:,} tokens")
print(f"Run B (Loop Core):     {gov_calls} calls | {gov_tokens:,} tokens (Fast: {gov_routes['fast']}, Escalated: {gov_routes['escalated']}) | Saved: {saved:,} ({pct:.1f}%)")
print(f"Run C (Healthy Ctrl):  {ok_calls} calls | {ok_tokens:,} tokens (Fast: {ok_routes['fast']}, Escalated: {ok_routes['escalated']}) | {control_status}")
