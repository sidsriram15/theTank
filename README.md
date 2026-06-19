# theTank 

A multi-agent AI system inspired by Shark Tank. Pitch your startup idea and five AI sharks evaluate it from completely different perspectives — then the Chairperson delivers a final investment verdict out loud.

Built for Week 3 of the Mastering Agentic AI Bootcamp by The Gen Academy.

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
- **Python-dotenv** — environment variables

---

## Architecture
