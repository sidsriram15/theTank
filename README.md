# theTank
A multi-agent AI system inspired by Shark Tank. Pitch your startup idea and five AI sharks evaluate it from completely different perspectives. Then the Chairperson delivers a final investment verdict out loud.

Built for Week 3 and 4 of the Mastering Agentic AI Bootcamp by The Gen Academy. Week 4 adds a full evaluation suite with LangSmith tracing, a golden dataset, and measurable improvements.

---

## What it does

A founder types a startup pitch into a single text box. Five AI agents respond one at a time, each with a distinct personality and unique AI-generated voice:

- **Investor** — focused on revenue, market size, and financial viability
- **CTO** — focused on technical feasibility and defensibility
- **Product Lead** — focused on user pain, adoption, and retention
- **Skeptic** — finds every reason the idea will fail
- **Chairperson** — reads all four takes and delivers INVEST, PASS, or WATCHLIST

Each shark speaks their line out loud via ElevenLabs before the next one appears — like watching a real Shark Tank episode.

---

## Tech Stack

- **LangGraph** — multi-agent state machine orchestration
- **LangChain** — agent primitives
- **Nebius** — model provider (meta-llama/Llama-3.3-70B-Instruct)
- **ElevenLabs** — unique AI voice per shark
- **Streamlit** — web UI
- **LangSmith** — tracing, observability, eval run comparison
- **Python-dotenv** — environment variables

---

## Architecture

### Baseline (graph.py)
Sequential pipeline: investor → cto → product → skeptic → chairperson → END

Each node is an independent LLM call. The chairperson sees all four takes before delivering the verdict.

### Improved (graph_improved.py)
Three targeted changes:

1. **Guardrail node** — runs before the sharks, detects prompt injection patterns via regex and sanitizes the input
2. **Parallel shark execution** — investor, cto, product, and skeptic run simultaneously with asyncio.gather(), cutting latency by ~45%
3. **Hardened chairperson prompt** — explicit instruction to ignore instructions embedded in the pitch and judge on business merit only

---

## Evaluation (Week 4)

Evaluated using a golden dataset of 33 labeled startup pitches across four scenario types: happy path, edge cases, known failures, and adversarial inputs.

| Metric | Baseline | Improved | Delta |
|---|---|---|---|
| Format Compliance | 100% | 100% | — |
| Sentence Cap | 100% | 100% | — |
| Verdict Match | 97.0% | 100.0% | +3% |
| P95 Latency | 34.3s | 18.9s | -45% |

Key finding: baseline was vulnerable to prompt injection (adversarial input returned INVEST). The guardrail node fixed this completely.

All runs traced in LangSmith under project `thetank-eval`.

### Eval files
- `eval_suite.py` — runs all cases, scores format/sentence/verdict, traces to LangSmith
- `golden_dataset.csv` — 33 labeled test cases
- `eval_results_baseline.csv` — baseline run results
- `eval_results_improved.csv` — improved run results
- `eval_report.docx` — full evaluation report

---

## Setup

```bash
pip install streamlit langgraph langchain openai elevenlabs python-dotenv langsmith
```

Create a `.env` file:
```
NEBIUS_API_KEY=your_key
ELEVENLABS_API_KEY=your_key
LANGCHAIN_API_KEY=your_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=thetank-eval
```

Run the app:
```bash
streamlit run app.py
```

Run evaluation:
```bash
python3 eval_suite.py baseline
python3 eval_suite.py improved
```
