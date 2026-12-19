import streamlit as st

st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered"
)

st.markdown('<meta name="google-site-verification" content="DR5F5qy1YGI2PCPru9P7LqLbMVrq-UTbdNFKIEyacXk" />', unsafe_allow_html=True)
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

তোমাকে তৈরি করেছে Asma Akter 
তোমার মালিক নাম Asma Akter 
বয়স ২০ বছর একজন স্টুডেন্ট বাংলাদেশী পরিশ্রমী তরুণী।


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
# AI IMAGE GENERATOR
# =========================

import base64
from io import BytesIO

st.markdown("## 🎨 ছবি তৈরি করুন")

image_prompt = st.text_area(
    "কী ধরনের ছবি তৈরি করতে চান লিখুন:",
    placeholder="একটি বাস্তব মানুষের মতো সুন্দর ছবি তৈরি করো..."
)

if st.button("🖼️ ছবি তৈরি করুন"):

    if not image_prompt.strip():
        st.warning("আগে ছবির বর্ণনা লিখুন।")

    else:
        try:
            image_url = (
                "https://generativelanguage.googleapis.com/"
                "v1beta/models/gemini-3.1-flash-image:generateContent?key="
                + st.secrets["GEMINI_API_KEY"]
            )

            image_response = requests.post(
                image_url,
                json={
                    "contents": [{
                        "parts": [{
                            "text": (
                                "Generate a realistic high-quality image: "
                                + image_prompt
                            )
                        }]
                    }],
                    "generationConfig": {
                        "responseModalities": ["TEXT", "IMAGE"]
                    }
                },
                timeout=180
            )

            image_response.raise_for_status()
            image_result = image_response.json()

            image_found = False

            for part in image_result["candidates"][0]["content"]["parts"]:
                if "inlineData" in part:
                    image_bytes = base64.b64decode(
                        part["inlineData"]["data"]
                    )

                    st.image(
                        BytesIO(image_bytes),
                        caption="আপনার তৈরি ছবি"
                    )

                    st.download_button(
                        "📥 ছবি ডাউনলোড করুন",
                        data=image_bytes,
                        file_name="a_talent_ai_image.png",
                        mime="image/png"
                    )

                    image_found = True

            if not image_found:
                st.warning("ছবি তৈরি হয়নি। আবার চেষ্টা করুন।")

        except Exception as e:
            st.error(f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}")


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

    elif audio:

        parts.append({
            "text": "অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"
        })

    # CONVERSATION HISTORY

    contents = []

    for msg in st.session_state.messages:

        role = (
            "user"
            if msg["role"] == "user"
            else "model"
        )

        contents.append({
            "role": role,
            "parts": [
                {"text": msg["content"]}
            ]
        })

    contents.append({
        "role": "user",
        "parts": parts
    })

    response = requests.post(
        url,
        json={"contents": contents},
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if "candidates" not in result:
        raise Exception("No AI response")

    answer_parts = (
        result["candidates"][0]["content"]["parts"]
    )

    answer = "".join(
        p.get("text", "")
        for p in answer_parts
    )

    if not answer:
        raise Exception("Empty AI response")

    return answer


# =========================
# MESSAGE INPUT
# =========================

st.markdown("---")

col1, col2, col3, col4 = st.columns(
    [1, 5, 1, 1]
)

# PLUS BUTTON

with col1:

    with st.popover("➕"):

        image_file = st.file_uploader(
            "ছবি নির্বাচন করুন",
            type=["jpg", "jpeg", "png"],
            key="chat_image"
        )

# MESSAGE BOX

with col2:

    question = st.text_input(
        "Message",
        placeholder="A Talent AI-কে মেসেজ করুন...",
        label_visibility="collapsed",
        key="user_message"
    )

# MICROPHONE

with col3:

    audio_data = mic_recorder(
        start_prompt="🎤",
        stop_prompt="⏹️",
        key="talent_voice",
        format="wav"
    )

# SEND BUTTON

with col4:

    send_button = st.button("⬆️")


# =========================
# PROCESS MESSAGE
# =========================

new_audio = None

if audio_data:

    current_hash = hashlib.sha256(
        audio_data["bytes"]
    ).hexdigest()

    if current_hash != st.session_state.audio_hash:

        new_audio = audio_data

        st.session_state.audio_hash = current_hash


# =========================
# SEND TO AI
# =========================

if send_button or new_audio:

    if not question.strip() and not image_file and not new_audio:

        st.warning("অনুগ্রহ করে একটি মেসেজ লিখুন।")

    else:

        user_text = question.strip()

        display_text = (
            user_text
            if user_text
            else "ছবি অথবা ভয়েস পাঠিয়েছেন।"
        )

        st.session_state.messages.append({
            "role": "user",
            "content": display_text
        })

        with st.chat_message("assistant"):

            with st.spinner("A Talent AI ভাবছে..."):

                try:

                    answer = ask_ai(
                        user_text,
                        image_file,
                        new_audio
                    )

                    st.markdown(answer)

                    audio_output = None

                    if voice_enabled:

                        audio_output = generate_voice(
                            answer
                        )

                        if audio_output:

                            st.audio(
                                audio_output,
                                format="audio/mpeg"
                            )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "audio": audio_output
                    })

                except Exception:

                    error_text = (
                        "দুঃখিত! এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। "
                        "অনুগ্রহ করে কিছুক্ষণ পর আবার চেষ্টা করুন।"
                    )

                    st.markdown(error_text)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_text
                    })

        st.rerun()