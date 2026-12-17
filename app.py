import streamlit as st
import requests
import base64
import io
import hashlib

try:
    from gtts import gTTS
except ImportError:
    gTTS = None


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered"
)


# =========================
# CUSTOM DESIGN
# =========================

st.markdown("""
<style>

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 7rem;
    max-width: 850px;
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
- পড়াশোনার ক্ষেত্রে শিক্ষকের মতো বুঝিয়ে বলবে।
- প্রযুক্তিগত প্রশ্নে বিশেষজ্ঞের মতো সাহায্য করবে।
- ব্যবহারকারীর ভাষা অনুযায়ী উত্তর দেবে।

তোমার পরিচয় A Talent AI।
তোমার লক্ষ্য মানুষের কাজে সাহায্য করা।
"""


# =========================
# SESSION STATE
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "processed_audio" not in st.session_state:
    st.session_state.processed_audio = None


# =========================
# HEADER
# =========================

st.title("✨ A Talent AI")

st.caption(
    "আপনার স্মার্ট বাংলা AI Assistant"
)


# =========================
# SIDEBAR
# =========================

with st.sidebar:

    st.title("⚙️ Settings")

    voice_enabled = st.checkbox(
        "🔊 AI Voice চালু রাখুন",
        value=True
    )

    if st.button("🗑️ নতুন Chat শুরু করুন"):

        st.session_state.messages = []

        st.rerun()


# =========================
# CHAT HISTORY
# =========================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("audio"):
            st.audio(
                message["audio"],
                format="audio/mp3"
            )


# =========================
# VOICE GENERATION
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

    # Google voice fallback

    try:

        if gTTS is not None:

            tts = gTTS(
                text=text,
                lang="bn"
            )

            buffer = io.BytesIO()

            tts.write_to_fp(buffer)

            return buffer.getvalue()

    except Exception:
        pass

    return None


# =========================
# AI RESPONSE
# =========================

def ask_ai(question, image=None, audio=None):

    key = st.secrets["GEMINI_API_KEY"].strip()

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent?key="
        + key
    )

    parts = []

    parts.append({
        "text": SYSTEM_PROMPT
    })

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

    if audio:

        audio_bytes = audio.getvalue()

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode()

        parts.append({
            "inline_data": {
                "mime_type": audio.type,
                "data": audio_base64
            }
        })

    if question:

        parts.append({
            "text": "ব্যবহারকারীর প্রশ্ন: " + question
        })

    elif image:

        parts.append({
            "text": "এই ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"
        })

    elif audio:

        parts.append({
            "text": "এই অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"
        })

    # Previous conversation

    contents = []

    for message in st.session_state.messages:

        if message["role"] == "user":

            contents.append({
                "role": "user",
                "parts": [{
                    "text": message["content"]
                }]
            })

        elif message["role"] == "assistant":

            contents.append({
                "role": "model",
                "parts": [{
                    "text": message["content"]
                }]
            })

    contents.append({
        "role": "user",
        "parts": parts
    })

    data = {
        "contents": contents
    }

    response = requests.post(
        url,
        json=data,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if "candidates" not in result:
        raise Exception("AI response unavailable")

    answer = result["candidates"][0]["content"]["parts"]

    answer_text = "".join(
        part.get("text", "")
        for part in answer
    )

    if not answer_text:
        raise Exception("Empty response")

    return answer_text


# =========================
# CHAT INPUT
# =========================

st.markdown("---")

col_mic, col_chat = st.columns([1, 8])

with col_mic:

    audio_msg = st.audio_input(
        "🎤",
        label_visibility="collapsed",
        key="voice_input"
    )

with col_chat:

    chat_data = st.chat_input(
        "A Talent AI-কে মেসেজ করুন...",
        accept_file=True,
        file_type=["jpg", "jpeg", "png"]
    )


# =========================
# PROCESS MESSAGE
# =========================

question = ""
image_file = None
audio_file = None

if chat_data:

    question = chat_data.text or ""

    if chat_data.files:

        image_file = chat_data.files[0]

if audio_msg:

    audio_hash = hashlib.sha256(
        audio_msg.getvalue()
    ).hexdigest()

    if audio_hash != st.session_state.processed_audio:

        audio_file = audio_msg

        st.session_state.processed_audio = audio_hash


# =========================
# SEND TO AI
# =========================

if question or image_file or audio_file:

    user_display = question or "ছবি / ভয়েস পাঠিয়েছেন।"

    st.session_state.messages.append({
        "role": "user",
        "content": user_display
    })

    with st.chat_message("user"):

        st.markdown(user_display)

        if image_file:
            st.image(image_file, width=250)

    with st.chat_message("assistant"):

        with st.spinner("A Talent AI ভাবছে..."):

            try:

                answer = ask_ai(
                    question,
                    image_file,
                    audio_file
                )

                st.markdown(answer)

                voice_data = None

                if voice_enabled:

                    voice_data = generate_voice(answer)

                    if voice_data:
                        st.audio(
                            voice_data,
                            format="audio/mp3"
                        )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "audio": voice_data
                })

            except Exception:

                error_message = (
                    "দুঃখিত! এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। "
                    "অনুগ্রহ করে আবার চেষ্টা করুন।"
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })