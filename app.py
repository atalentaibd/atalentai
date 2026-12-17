import streamlit as st
import requests
import base64
import io
import hashlib

from gtts import gTTS
from streamlit_mic_recorder import mic_recorder


# =========================
# PAGE SETTINGS
# =========================

st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered"
)


# =========================
# DESIGN
# =========================

st.markdown("""
<style>

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

.stChatMessage {
    border-radius: 18px;
}

h1 {
    text-align: center;
}

</style>
""", unsafe_allow_html=True)


# =========================
# AI PERSONALITY
# =========================

SYSTEM_PROMPT = """
তোমার নাম A Talent AI।

তুমি একজন Advanced Professional AI Assistant।

তোমার প্রধান ভাষা বাংলা।
তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।

তোমার আচরণ:

১. সবসময় ভদ্র ও সম্মানজনকভাবে কথা বলবে।
২. ব্যবহারকারীকে আপনি বলে সম্বোধন করবে।
৩. মানুষের কথা মনোযোগ দিয়ে বুঝবে।
৪. সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে।
৫. অপ্রয়োজনীয় বড় উত্তর দেবে না।
৬. প্রয়োজন হলে বিস্তারিত ব্যাখ্যা করবে।
৭. ভুল তথ্য তৈরি করবে না।
৮. কোনো উত্তর জানা না থাকলে তা স্বীকার করবে।
৯. কখনো নিজেকে ChatGPT বলে পরিচয় দেবে না।

যোগাযোগের নিয়ম:

- সাধারণ কথায় বন্ধুত্বপূর্ণ হবে।
- ব্যবসায়িক কথায় Professional হবে।
- পড়াশোনায় শিক্ষকের মতো বুঝিয়ে বলবে।
- প্রযুক্তিগত প্রশ্নে বিশেষজ্ঞের মতো সাহায্য করবে।
- ব্যবহারকারীর ভাষা অনুযায়ী উত্তর দেবে।

তোমার পরিচয় A Talent AI।
তোমার লক্ষ্য মানুষের কাজে সাহায্য করা।
"""


# =========================
# SESSION
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None


# =========================
# HEADER
# =========================

st.title("✨ A Talent AI")

st.caption(
    "আপনার স্মার্ট বাংলা AI Assistant"
)


# =========================
# SETTINGS
# =========================

with st.sidebar:

    st.title("⚙️ Settings")

    voice_enabled = st.checkbox(
        "🔊 ভয়েসে উত্তর শুনতে চাই",
        value=True
    )

    if st.button("🗑️ নতুন কথোপকথন"):

        st.session_state.messages = []

        st.session_state.audio_hash = None

        st.rerun()


# =========================
# CHAT HISTORY
# =========================

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

        if msg.get("audio"):
            st.audio(
                msg["audio"],
                format="audio/mpeg"
            )


# =========================
# VOICE GENERATOR
# =========================

def generate_voice(text):

    try:

        ek = st.secrets["ELEVENLABS_API_KEY"].strip()

        url = (
            "https://api.elevenlabs.io/v1/text-to-speech/"
            "21m00Tcm4TlvDq8ikWAM"
        )

        headers = {
            "xi-api-key": ek,
            "Content-Type": "application/json"
        }

        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2"
        }

        response = requests.post(
            url,
            json=data,
            headers=headers,
            timeout=60
        )

        if response.status_code == 200:
            return response.content

    except Exception:
        pass

    try:

        tts = gTTS(
            text=text,
            lang="bn"
        )

        buffer = io.BytesIO()

        tts.write_to_fp(buffer)

        return buffer.getvalue()

    except Exception:
        return None


# =========================
# GEMINI AI
# =========================

def ask_ai(question, image=None, audio=None):

    key = st.secrets["GEMINI_API_KEY"].strip()

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent?key="
        + key
    )

    parts = [
        {"text": SYSTEM_PROMPT}
    ]

    # IMAGE

    if image:

        image_bytes = image.getvalue()

        image_base64 = base64.b64encode(
            image_bytes
        ).decode()

        parts.append({
            "inline_data": {
                "mime_type": image.type,
                "data": image_base64
            }
        })

    # AUDIO

    if audio:

        audio_bytes = audio["bytes"]

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode()

        parts.append({
            "inline_data": {
                "mime_type": audio.get(
                    "mime_type",
                    "audio/wav"
                ),
                "data": audio_base64
            }
        })

    # QUESTION

    if question:

        parts.append({
            "text": "ব্যবহারকারীর প্রশ্ন: " + question
        })

    elif image:

        parts.append({
            "text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"
        })

    elif