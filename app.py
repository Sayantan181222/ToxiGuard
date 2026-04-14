# -*- coding: utf-8 -*-
import streamlit as st
from transformers import pipeline
import re
import time

# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="ToxiGuard — Toxic Content Filter",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────
# Custom CSS — Dark Professional Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    .main { background-color: #0e1117; font-family: 'Inter', sans-serif; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f2e 0%, #0e1117 100%);
        border-right: 1px solid #262d3d;
    }

    /* ── Hero Header ── */
    .hero-container {
        text-align: center;
        padding: 30px 20px 10px 20px;
    }
    .hero-icon { font-size: 56px; margin-bottom: 8px; }
    .hero-title {
        font-size: 38px; font-weight: 800;
        background: linear-gradient(135deg, #60a5fa, #a78bfa, #f472b6);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }
    .hero-subtitle {
        font-size: 15px; color: #94a3b8; font-weight: 300; letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* ── Card Containers ── */
    .card {
        background: linear-gradient(145deg, #1e2433, #171c28);
        border: 1px solid #2a3148; border-radius: 16px;
        padding: 28px; margin: 16px 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    .card-title {
        font-size: 14px; font-weight: 600; color: #94a3b8;
        text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 14px;
    }

    /* ── Text Area ── */
    .stTextArea textarea {
        background-color: #131820 !important;
        color: #e2e8f0 !important;
        border: 1px solid #2a3148 !important;
        border-radius: 12px !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 15px !important;
        padding: 16px !important;
        transition: border-color 0.3s ease;
    }
    .stTextArea textarea:focus {
        border-color: #60a5fa !important;
        box-shadow: 0 0 0 3px rgba(96,165,250,0.15) !important;
    }

    /* ── Analyze Button ── */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 14px !important;
        font-size: 16px !important; font-weight: 700 !important;
        letter-spacing: 0.5px;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(59,130,246,0.3);
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59,130,246,0.4) !important;
    }

    /* ── Result Boxes ── */
    .result-safe {
        background: linear-gradient(135deg, #064e3b, #065f46);
        border: 1px solid #10b981; border-radius: 14px;
        padding: 24px; margin-top: 20px;
        animation: fadeInUp 0.5s ease;
    }
    .result-safe h3 { color: #34d399; margin: 0 0 8px 0; font-size: 20px; }
    .result-safe p  { color: #a7f3d0; margin: 0; font-size: 14px; }

    .result-toxic {
        background: linear-gradient(135deg, #4c0519, #6b1028);
        border: 1px solid #ef4444; border-radius: 14px;
        padding: 24px; margin-top: 20px;
        animation: shakeIn 0.6s ease;
    }
    .result-toxic h3 { color: #fca5a5; margin: 0 0 8px 0; font-size: 20px; }
    .result-toxic p  { color: #fecaca; margin: 0; font-size: 14px; }

    /* ── Toxicity Gauge ── */
    .gauge-container { margin: 20px 0; }
    .gauge-labels {
        display: flex; justify-content: space-between;
        font-size: 11px; color: #64748b; margin-bottom: 6px;
    }
    .gauge-bar-bg {
        width: 100%; height: 14px;
        background: #1e293b; border-radius: 10px; overflow: hidden;
    }
    .gauge-bar-fill {
        height: 100%; border-radius: 10px;
        transition: width 1s ease;
    }
    .gauge-score {
        text-align: center; margin-top: 10px;
        font-size: 32px; font-weight: 800;
    }

    /* ── Censored Box ── */
    .censored-box {
        background: #1e293b; border: 1px solid #334155;
        border-radius: 10px; padding: 16px; margin-top: 14px;
        font-family: 'Courier New', monospace; font-size: 14px;
        color: #cbd5e1; word-wrap: break-word;
    }

    /* ── History Items ── */
    .history-item {
        background: #1a2033; border: 1px solid #252d40;
        border-radius: 10px; padding: 12px 16px; margin-bottom: 8px;
        display: flex; justify-content: space-between; align-items: center;
    }
    .history-text {
        color: #cbd5e1; font-size: 13px;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        max-width: 70%;
    }
    .history-badge {
        font-size: 11px; font-weight: 700;
        padding: 4px 10px; border-radius: 20px;
    }
    .badge-safe  { background: #064e3b; color: #34d399; }
    .badge-toxic { background: #4c0519; color: #fca5a5; }

    /* ── Sidebar ── */
    .sidebar-header {
        font-size: 22px; font-weight: 700; color: #e2e8f0;
        margin-bottom: 4px;
    }
    .sidebar-desc {
        font-size: 13px; color: #64748b; line-height: 1.6;
        margin-bottom: 20px;
    }
    .sidebar-stat {
        background: #1a2033; border: 1px solid #252d40;
        border-radius: 10px; padding: 14px; margin-bottom: 8px;
        text-align: center;
    }
    .sidebar-stat .num  { font-size: 28px; font-weight: 800; color: #60a5fa; }
    .sidebar-stat .label { font-size: 11px; color: #64748b; text-transform: uppercase; letter-spacing: 1px; }

    .example-btn {
        background: #1a2033; border: 1px solid #252d40;
        border-radius: 8px; padding: 10px 14px; margin-bottom: 6px;
        color: #94a3b8; font-size: 13px; cursor: pointer;
        transition: all 0.2s ease; width: 100%; text-align: left;
    }
    .example-btn:hover { background: #252d40; color: #e2e8f0; }

    /* ── Animations ── */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(15px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes shakeIn {
        0%   { transform: translateX(0); opacity: 0; }
        20%  { transform: translateX(-8px); opacity: 1; }
        40%  { transform: translateX(8px); }
        60%  { transform: translateX(-4px); }
        80%  { transform: translateX(4px); }
        100% { transform: translateX(0); }
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Session State Initialisation
# ──────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "example_text" not in st.session_state:
    st.session_state.example_text = ""

# ──────────────────────────────────────────────
# Model Loading (cached)
# ──────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_model():
    """Load the pre-trained toxic-bert classifier from Hugging Face."""
    return pipeline("text-classification", model="unitary/toxic-bert")

with st.spinner("🔄 Loading NLP model — first run takes ~30 seconds …"):
    try:
        classifier = load_model()
    except Exception as e:
        st.error(f"❌ Failed to load model. Check your internet connection.\n\n`{e}`")
        st.stop()

# ──────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────
# A small list of common offensive words to censor for the demo.
# In production you would use a much larger list or a dedicated library.
BAD_WORDS = [
    "stupid", "idiot", "dumb", "hate", "ugly", "loser", "moron",
    "useless", "pathetic", "fool", "trash", "garbage", "die",
    "kill", "shut up", "damn", "hell", "crap", "suck", "hit",
]

def censor_text(text: str) -> str:
    """Replace known offensive words with asterisks."""
    censored = text
    for word in BAD_WORDS:
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        censored = pattern.sub("*" * len(word), censored)
    return censored

def get_gauge_colour(score: float) -> str:
    """Return a CSS gradient based on toxicity percentage."""
    if score < 30:
        return "linear-gradient(90deg, #22c55e, #4ade80)"
    elif score < 60:
        return "linear-gradient(90deg, #f59e0b, #fbbf24)"
    else:
        return "linear-gradient(90deg, #ef4444, #f87171)"

def get_score_colour(score: float) -> str:
    if score < 30:
        return "#4ade80"
    elif score < 60:
        return "#fbbf24"
    else:
        return "#f87171"

# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown('<p class="sidebar-header">🛡️ ToxiGuard</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sidebar-desc">'
        'An NLP-powered content moderation tool built with '
        '<b>Hugging Face Transformers</b> and <b>Streamlit</b>. '
        'Powered by the <code>unitary/toxic-bert</code> model trained on the '
        'Jigsaw Toxic Comment Classification dataset.'
        '</p>',
        unsafe_allow_html=True
    )

    # Live session stats
    total    = len(st.session_state.history)
    toxic_ct = sum(1 for h in st.session_state.history if h["toxic"])
    safe_ct  = total - toxic_ct

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="sidebar-stat"><div class="num">{total}</div><div class="label">Total</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="sidebar-stat"><div class="num" style="color:#4ade80">{safe_ct}</div><div class="label">Safe</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="sidebar-stat"><div class="num" style="color:#f87171">{toxic_ct}</div><div class="label">Toxic</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p class="card-title">⚡ Quick Examples</p>', unsafe_allow_html=True)

    examples = {
        "😊 Friendly":     "You are an amazing person and I hope you have a wonderful day!",
        "😠 Insult":       "You are so stupid and useless, nobody likes you.",
        "🤬 Threat":       "I will find you and make you regret everything.",
        "👍 Constructive": "I think your argument has some flaws, but overall it's a good effort.",
        "💀 Cyberbully":   "Everyone hates you, just give up already you pathetic loser.",
    }

    for label, text in examples.items():
        if st.button(label, key=f"ex_{label}", use_container_width=True):
            st.session_state.example_text = text

    st.markdown("---")
    st.markdown(
        '<p style="font-size:11px;color:#475569;text-align:center;">'
        'Built with ❤️ using Python · Streamlit · HuggingFace'
        '</p>',
        unsafe_allow_html=True
    )

# ──────────────────────────────────────────────
# Main Content — Hero
# ──────────────────────────────────────────────
st.markdown("""
<div class="hero-container">
    <div class="hero-icon">🛡️</div>
    <div class="hero-title">ToxiGuard</div>
    <div class="hero-subtitle">Real-Time Cyberbullying Detection Engine</div>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Input Card
# ──────────────────────────────────────────────
st.markdown('<div class="card"><p class="card-title">💬 Enter Text to Analyse</p>', unsafe_allow_html=True)

# Use the example text if one was clicked, else empty
default_val = st.session_state.example_text if st.session_state.example_text else ""

user_input = st.text_area(
    label="input",
    value=default_val,
    height=140,
    placeholder="Type or paste a comment here …",
    label_visibility="collapsed",
)

# Clear the stored example after it's been used
if st.session_state.example_text:
    st.session_state.example_text = ""

analyse_clicked = st.button("🔍  Analyse Content", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Analysis Logic
# ──────────────────────────────────────────────
if analyse_clicked:
    if not user_input.strip():
        st.warning("⚠️ Please enter some text before analysing.")
    else:
        with st.spinner("🧠 Running NLP inference …"):
            results = classifier(user_input)
            result  = results[0]
            label   = result["label"]
            score   = result["score"]

            is_toxic = label.lower() == "toxic"
            toxicity_pct = round(score * 100, 1) if is_toxic else round((1 - score) * 100, 1)

        # Save to history
        st.session_state.history.insert(0, {
            "text": user_input[:80],
            "toxic": is_toxic and toxicity_pct > 50,
            "score": toxicity_pct,
        })

        # ── Results Card ──
        st.markdown('<div class="card"><p class="card-title">📊 Analysis Results</p>', unsafe_allow_html=True)

        # Gauge bar
        bar_colour   = get_gauge_colour(toxicity_pct)
        score_colour = get_score_colour(toxicity_pct)
        st.markdown(f"""
        <div class="gauge-container">
            <div class="gauge-labels"><span>Safe</span><span>Moderate</span><span>Toxic</span></div>
            <div class="gauge-bar-bg">
                <div class="gauge-bar-fill" style="width:{toxicity_pct}%;background:{bar_colour};"></div>
            </div>
            <div class="gauge-score" style="color:{score_colour}">{toxicity_pct}%</div>
        </div>
        """, unsafe_allow_html=True)

        # Verdict
        if is_toxic and toxicity_pct > 50:
            st.markdown(f"""
            <div class="result-toxic">
                <h3>⛔ Toxic Content Detected</h3>
                <p>This comment has been flagged for violating community guidelines.
                   The model is <b>{toxicity_pct}%</b> confident this text contains toxic language.</p>
            </div>
            """, unsafe_allow_html=True)

            # Censored version
            cleaned = censor_text(user_input)
            st.markdown(f"""
            <p style="color:#94a3b8;font-size:13px;margin-top:18px;font-weight:600;">
                🔇 CENSORED VERSION
            </p>
            <div class="censored-box">{cleaned}</div>
            """, unsafe_allow_html=True)
        else:
            safe_pct = round(100 - toxicity_pct, 1)
            st.markdown(f"""
            <div class="result-safe">
                <h3>✅ Content is Safe</h3>
                <p>No toxic language detected — the model is <b>{safe_pct}%</b> confident this text is safe.
                   Ready to post!</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────
# History Card
# ──────────────────────────────────────────────
if st.session_state.history:
    st.markdown('<div class="card"><p class="card-title">🕒 Recent Analysis History</p>', unsafe_allow_html=True)

    for item in st.session_state.history[:8]:  # show last 8
        badge_cls = "badge-toxic" if item["toxic"] else "badge-safe"
        badge_txt = f"Toxic {item['score']}%" if item["toxic"] else "Safe"
        snippet   = item["text"] if len(item["text"]) < 60 else item["text"][:57] + "…"
        st.markdown(f"""
        <div class="history-item">
            <span class="history-text">{snippet}</span>
            <span class="history-badge {badge_cls}">{badge_txt}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
