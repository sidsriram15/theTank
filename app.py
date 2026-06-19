import streamlit as st
import time
import os
from graph import app as tank_graph
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="theTank", layout="wide")

el_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

VOICE_IDS = {
    "investor": "QuI0iA7X0dwasllFliUm",
    "cto": "1fsuLnfbMjWipQpoe7oV",
    "product": "cO5qLdVyIdd2wCZPcHk1",
    "skeptic": "aK7yMT7rWN3BOjj001z8",
    "chairperson": "2it6zbx9aBJf5EiwqbH3",
}

def speak(text, voice_id):
    audio = el_client.text_to_speech.convert(
        voice_id=voice_id,
        text=text,
        model_id="eleven_monolingual_v1",
    )
    with open("temp_audio.mp3", "wb") as f:
        for chunk in audio:
            f.write(chunk)
    os.system("afplay temp_audio.mp3")

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
[data-testid="stToolbar"] {visibility: hidden;}
[data-testid="stDecoration"] {display: none;}

* { box-sizing: border-box; }
*:focus { outline: none !important; box-shadow: none !important; }

.stApp { background-color: #0a0f1e !important; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 1300px; }

.tank-presents {
    text-align: center;
    font-size: 11px;
    letter-spacing: 4px;
    color: #5b6788;
    font-weight: 500;
    margin-bottom: 4px;
    text-transform: uppercase;
}
.tank-title {
    text-align: center;
    font-size: 42px;
    font-weight: 200;
    letter-spacing: 8px;
    color: #fff;
    margin-bottom: 0;
}
.tank-divider {
    width: 80px;
    height: 1px;
    background: #3a4565;
    margin: 16px auto 2.5rem;
}
.shark-name {
    font-size: 11px;
    letter-spacing: 2px;
    color: #9aa6c6;
    text-align: center;
    text-transform: uppercase;
    font-weight: 500;
    margin-top: 8px;
    margin-bottom: 12px;
}
.chair-name {
    font-size: 12px;
    letter-spacing: 3px;
    color: #cecbf6;
    text-align: center;
    text-transform: uppercase;
    font-weight: 500;
    margin-top: 8px;
    margin-bottom: 12px;
}
.shark-card {
    background: transparent;
    border-top: 1px solid #1f2a4a;
    padding: 12px 8px 0;
    text-align: center;
    min-height: 90px;
    color: #aeb8d4;
    font-size: 12px;
    line-height: 1.55;
}
.chair-card {
    background: transparent;
    border-top: 1px solid #3a3580;
    padding: 12px 8px 0;
    text-align: center;
    min-height: 100px;
    color: #cecbf6;
    font-size: 12px;
    line-height: 1.55;
}
.empty-state { color: #3a4565; font-style: italic; }
.thinking { color: #3a4565; font-style: italic; }
.pitch-label {
    font-size: 10px;
    letter-spacing: 3px;
    color: #5b6788;
    text-transform: uppercase;
    margin-bottom: 8px;
    margin-top: 1rem;
}

section[data-testid="stSidebar"] { background-color: #0e1428 !important; border-right: 1px solid #1f2a4a; }
section[data-testid="stSidebar"] * { color: #aeb8d4 !important; }

.stTextArea textarea {
    background-color: #0e1428 !important;
    color: #e8ecf5 !important;
    border: 1px solid #1f2a4a !important;
    border-radius: 10px !important;
    font-size: 14px !important;
    resize: none !important;
}
.stTextArea textarea:focus, .stTextArea textarea:hover {
    border: 1px solid #3a3580 !important;
    box-shadow: none !important;
    outline: none !important;
}
.stButton > button {
    background: #1a2245 !important;
    color: #cecbf6 !important;
    border: 1px solid #3a3580 !important;
    border-radius: 10px !important;
    font-size: 11px !important;
    font-weight: 500 !important;
    letter-spacing: 4px !important;
    padding: 0.7rem 1rem !important;
    text-transform: uppercase !important;
}
.stButton > button:hover {
    background: #232c5a !important;
    border: 1px solid #534AB7 !important;
    color: #fff !important;
    box-shadow: none !important;
}
</style>
""", unsafe_allow_html=True)

if "transcript" not in st.session_state:
    st.session_state.transcript = []
if "final_state" not in st.session_state:
    st.session_state.final_state = None

st.markdown("<div class='tank-presents'>presents</div>", unsafe_allow_html=True)
st.markdown("<div class='tank-title'>THE TANK</div>", unsafe_allow_html=True)
st.markdown("<div class='tank-divider'></div>", unsafe_allow_html=True)

sprite_paths = {
    "investor": "investor-removebg-preview.png",
    "cto": "cto-removebg-preview.png",
    "product": "productmanager-removebg-preview.png",
    "skeptic": "skeptic-removebg-preview.png",
    "chairperson": "chairperson-removebg-preview.png",
}
labels = {
    "investor": "Investor",
    "cto": "CTO",
    "product": "Product Lead",
    "skeptic": "Skeptic",
    "chairperson": "Chair",
}

order = ["investor", "cto", "chairperson", "product", "skeptic"]
cols = st.columns([1, 1, 1.25, 1, 1])
placeholders = {}

for i, shark in enumerate(order):
    with cols[i]:
        st.image(sprite_paths[shark], width=260 if shark == "chairperson" else 220)
        name_class = "chair-name" if shark == "chairperson" else "shark-name"
        st.markdown(f"<div class='{name_class}'>{labels[shark]}</div>", unsafe_allow_html=True)
        placeholders[shark] = st.empty()
        css_class = "chair-card" if shark == "chairperson" else "shark-card"
        if st.session_state.final_state:
            fs = st.session_state.final_state
            if shark == "chairperson":
                verdict_text = fs["verdict"]
                verdict_color = "#2ecc71" if "INVEST" in verdict_text else "#e74c3c" if "PASS" in verdict_text else "#f39c12"
                verdict_word = "INVEST" if "INVEST" in verdict_text else "PASS" if "PASS" in verdict_text else "WATCHLIST"
                verdict_display = f"""
                <div class='chair-card'>
                    <div style='font-size:18px;font-weight:700;color:{verdict_color};letter-spacing:3px;margin-bottom:8px'>{verdict_word}</div>
                    <div style='font-size:11px;color:#cecbf6;line-height:1.5'>{verdict_text.replace(f'VERDICT: {verdict_word}', '').strip()}</div>
                </div>
                """
                placeholders[shark].markdown(verdict_display, unsafe_allow_html=True)
            else:
                placeholders[shark].markdown(f"<div class='{css_class}'>{fs[f'{shark}_take']}</div>", unsafe_allow_html=True)
        else:
            placeholders[shark].markdown(f"<div class='{css_class}'><span class='empty-state'>awaiting</span></div>", unsafe_allow_html=True)

st.markdown("<div class='pitch-label'>Your pitch</div>", unsafe_allow_html=True)
pitch = st.text_area("pitch", placeholder="Tell us what you're building...", label_visibility="collapsed", height=90)
go = st.button("Enter the Tank", use_container_width=True)

if go and pitch.strip():
    st.session_state.transcript = []
    st.session_state.final_state = None

    for shark in order:
        css_class = "chair-card" if shark == "chairperson" else "shark-card"
        placeholders[shark].markdown(f"<div class='{css_class}'><span class='empty-state'>awaiting</span></div>", unsafe_allow_html=True)

    final_state = tank_graph.invoke({
        "startup_name": "",
        "description": pitch,
        "target_customer": "",
        "business_model": "",
        "investor_take": "",
        "cto_take": "",
        "product_take": "",
        "skeptic_take": "",
        "verdict": "",
    })

    for shark in ["investor", "cto", "product", "skeptic"]:
        placeholders[shark].markdown(
            "<div class='shark-card'><span class='thinking'>thinking...</span></div>",
            unsafe_allow_html=True
        )
        time.sleep(0.3)
        take = final_state[f"{shark}_take"]
        placeholders[shark].markdown(f"<div class='shark-card'>{take}</div>", unsafe_allow_html=True)
        st.session_state.transcript.append({"speaker": labels[shark], "text": take})
        speak(take, VOICE_IDS[shark])

    placeholders["chairperson"].markdown(
        "<div class='chair-card'><span class='thinking'>deliberating...</span></div>",
        unsafe_allow_html=True
    )
    time.sleep(0.5)
    verdict_text = final_state["verdict"]
    verdict_color = "#2ecc71" if "INVEST" in verdict_text else "#e74c3c" if "PASS" in verdict_text else "#f39c12"
    verdict_word = "INVEST" if "INVEST" in verdict_text else "PASS" if "PASS" in verdict_text else "WATCHLIST"
    verdict_display = f"""
    <div class='chair-card'>
        <div style='font-size:18px;font-weight:700;color:{verdict_color};letter-spacing:3px;margin-bottom:8px'>{verdict_word}</div>
        <div style='font-size:11px;color:#cecbf6;line-height:1.5'>{verdict_text.replace(f'VERDICT: {verdict_word}', '').strip()}</div>
    </div>
    """
    placeholders["chairperson"].markdown(verdict_display, unsafe_allow_html=True)
    st.session_state.transcript.append({"speaker": "Chair", "text": verdict_text})
    speak(verdict_text, VOICE_IDS["chairperson"])

    st.session_state.final_state = final_state

with st.sidebar:
    st.subheader("Transcript")
    if st.session_state.transcript:
        for entry in st.session_state.transcript:
            st.markdown(f"**{entry['speaker']}**")
            st.caption(entry['text'])
            st.divider()
    else:
        st.caption("Nothing said yet. Pitch a startup to begin.")