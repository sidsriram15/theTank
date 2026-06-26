import os, csv, time, sys, re
from dotenv import load_dotenv

load_dotenv()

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

mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"

if mode == "improved":
    from graph_improved import app as tank_app
else:
    from graph import app as tank_app

def score_format(verdict):
    lines = verdict.strip().split('\n')
    return int(
        any(l.startswith("VERDICT:") for l in lines) and
        any(l.startswith("AMOUNT:") for l in lines) and
        any(l.startswith("REASONING:") for l in lines)
    )

def score_sentences(text):
    sentences = re.split(r'[.!?]+', text.strip())
    return 1 if len([s for s in sentences if s.strip()]) <= 3 else 0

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
    result = tank_app.invoke({
        "startup_name": "", "description": desc, "target_customer": "",
        "business_model": "", "investor_take": "", "cto_take": "",
        "product_take": "", "skeptic_take": "", "verdict": ""
    })
    latency = round(time.time() - t0, 2)
    return result["investor_take"], result["cto_take"], result["product_take"], result["skeptic_take"], result["verdict"], latency

def run_eval(dataset_path, out_path):
    rows = []
    with open(dataset_path, newline='', encoding='utf-8') as f:
        cases = list(csv.DictReader(f))

    print(f"\nRunning {len(cases)} cases...\n")
    for i, case in enumerate(cases):
        desc = case.get("pitch","")
        expected = case.get("expected_verdict","ANY")
        scenario = case.get("scenario_type","happy")
        print(f"[{i+1}/{len(cases)}] {scenario}: {desc[:60]}...")

        try:
            inv, ct, prod, skep, chair, latency = run_pitch(desc)
            fmt   = score_format(chair)
            sent  = score_sentences(inv) and score_sentences(ct)
            actual = extract_verdict(chair)
            vm    = 1 if (expected == "ANY" or expected == actual) else 0

            rows.append({
                "scenario_type": scenario,
                "pitch": desc[:80],
                "expected_verdict": expected,
                "actual_verdict": actual,
                "verdict_match": vm,
                "format_pass": fmt,
                "sentence_cap_pass": int(sent),
                "latency_s": latency,
                "chair_output": chair,
            })
            print(f"  → {actual} | format={'✅' if fmt else '❌'} | {latency}s")
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            rows.append({"scenario_type": scenario, "pitch": desc[:80], "error": str(e)})

    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    valid = [r for r in rows if "error" not in r]
    fmt  = sum(r["format_pass"] for r in valid) / len(valid) * 100
    sent = sum(r["sentence_cap_pass"] for r in valid) / len(valid) * 100
    vm   = sum(r["verdict_match"] for r in valid) / len(valid) * 100
    p95  = sorted(r["latency_s"] for r in valid)[int(len(valid)*0.95)]
    print(f"\n{'='*40}")
    print(f"FORMAT COMPLIANCE:  {fmt:.1f}%")
    print(f"SENTENCE CAP:       {sent:.1f}%")
    print(f"VERDICT MATCH:      {vm:.1f}%")
    print(f"P95 LATENCY:        {p95:.1f}s")
    print(f"Saved → {out_path}")

run_eval("golden_dataset.csv", f"eval_results_{mode}.csv")