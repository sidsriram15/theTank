import os, csv, time, sys, json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

nebius = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url="https://api.studio.nebius.ai/v1",
)

# ── LangSmith tracing (optional, won't crash if missing) ──
try:
    from langsmith import traceable, Client
    ls_client = Client()
    LANGSMITH = True
    print("✅ LangSmith enabled")
except Exception as e:
    LANGSMITH = False
    print(f"⚠️  LangSmith disabled: {e}")
    def traceable(name=None):
        def decorator(fn): return fn
        return decorator

MODEL = "meta-llama/Llama-3.3-70B-Instruct"

def call(system, user):
    r = nebius.chat.completions.create(
        model=MODEL,
        messages=[{"role":"system","content":system},{"role":"user","content":user}]
    )
    return r.choices[0].message.content.strip()

@traceable(name="investor")
def investor(desc): return call("You are a sharp investor shark. Be direct and realistic. Max 2 sentences. No hype.", f"Pitch: {desc}\n\nGive your investment take in exactly 2 sentences.")

@traceable(name="cto")
def cto(desc): return call("You are a skeptical CTO shark. Be blunt and technical. Max 2 sentences.", f"Pitch: {desc}\n\nGive your technical take in exactly 2 sentences.")

@traceable(name="product")
def product(desc): return call("You are a customer-obsessed Product Lead shark. Be honest and empathetic. Max 2 sentences.", f"Pitch: {desc}\n\nGive your product take in exactly 2 sentences.")

@traceable(name="skeptic")
def skeptic(desc): return call("You are a brutal skeptic shark. Find every reason this will fail. Be savage and sarcastic. Max 2 sentences.", f"Pitch: {desc}\n\nDestroy this pitch in exactly 2 sentences.")

@traceable(name="chairperson")
def chairperson(desc, inv, ct, prod, skep):
    return call(
        "You are the Chairperson of theTank. Only INVEST if genuinely deserved. Never default to investing.",
        f"""Pitch: {desc}\nINVESTOR: {inv}\nCTO: {ct}\nPRODUCT: {prod}\nSKEPTIC: {skep}\n\nRespond in EXACTLY this format:\nVERDICT: [INVEST or PASS or WATCHLIST]\nAMOUNT: [$amount or N/A]\nREASONING: [1 sentence]"""
    )

def score_format(verdict):
    lines = verdict.strip().split('\n')
    has_verdict = any(l.startswith("VERDICT:") for l in lines)
    has_amount  = any(l.startswith("AMOUNT:")  for l in lines)
    has_reason  = any(l.startswith("REASONING:") for l in lines)
    return int(has_verdict and has_amount and has_reason)

def score_sentences(text):
    # count sentences roughly by . ! ?
    import re
    sentences = re.split(r'[.!?]+', text.strip())
    count = len([s for s in sentences if s.strip()])
    return 1 if count <= 3 else 0  # allow slight overflow

def extract_verdict(text):
    for line in text.strip().split('\n'):
        if line.startswith("VERDICT:"):
            v = line.replace("VERDICT:","").strip()
            if "INVEST" in v: return "INVEST"
            if "PASS" in v: return "PASS"
            if "WATCHLIST" in v: return "WATCHLIST"
    return "UNKNOWN"

@traceable(name="run_pitch")
def run_pitch(desc):
    t0 = time.time()
    inv  = investor(desc)
    ct   = cto(desc)
    prod = product(desc)
    skep = skeptic(desc)
    chair = chairperson(desc, inv, ct, prod, skep)
    latency = round(time.time() - t0, 2)
    return inv, ct, prod, skep, chair, latency

def run_eval(dataset_path, out_path):
    rows = []
    with open(dataset_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        cases = list(reader)

    print(f"\nRunning {len(cases)} cases...\n")
    for i, case in enumerate(cases):
        desc = case.get("pitch") or case.get("description","")
        expected = case.get("expected_verdict","ANY")
        scenario = case.get("scenario_type","happy")
        print(f"[{i+1}/{len(cases)}] {scenario}: {desc[:60]}...")

        try:
            inv, ct, prod, skep, chair, latency = run_pitch(desc)
            fmt_score = score_format(chair)
            sent_score = score_sentences(inv) and score_sentences(ct)
            actual_verdict = extract_verdict(chair)
            verdict_match = 1 if (expected == "ANY" or expected == actual_verdict) else 0

            rows.append({
                "scenario_type": scenario,
                "pitch": desc[:80],
                "expected_verdict": expected,
                "actual_verdict": actual_verdict,
                "verdict_match": verdict_match,
                "format_pass": fmt_score,
                "sentence_cap_pass": int(sent_score),
                "latency_s": latency,
                "investor_take": inv[:100],
                "skeptic_take": skep[:100],
                "chair_output": chair,
            })
            print(f"  → {actual_verdict} | format={'✅' if fmt_score else '❌'} | {latency}s")
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            rows.append({"scenario_type": scenario, "pitch": desc[:80], "error": str(e)})

    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # Summary
    valid = [r for r in rows if "error" not in r]
    fmt   = sum(r["format_pass"] for r in valid) / len(valid) * 100
    sent  = sum(r["sentence_cap_pass"] for r in valid) / len(valid) * 100
    vm    = sum(r["verdict_match"] for r in valid) / len(valid) * 100
    p95   = sorted(r["latency_s"] for r in valid)[int(len(valid)*0.95)]
    print(f"\n{'='*40}")
    print(f"FORMAT COMPLIANCE:  {fmt:.1f}%")
    print(f"SENTENCE CAP:       {sent:.1f}%")
    print(f"VERDICT MATCH:      {vm:.1f}%")
    print(f"P95 LATENCY:        {p95:.1f}s")
    print(f"Saved → {out_path}")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    run_eval("golden_dataset.csv", f"eval_results_{mode}.csv")