import streamlit as st
import requests
import base64
import io
import hashlib
from io import BytesIO
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

# =========================
# PAGE SETTINGS
# =========================
st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown(
    '<meta name="google-site-verification" content="DR5F5qy1YGI2PCPru9P7LqLbMVrq-UTbdNFKIEyacXk" />',
    unsafe_allow_html=True
)

# =========================
# CHATGPT-STYLE DARK CSS
# =========================
st.markdown("""
<style>
    .stApp {
        background-color: #212121;
        color: #ececec;
    }
    header[data-testid="stHeader"] {
        background-color: #212121;
        border-bottom: 1px solid #2f2f2f;
    }
    footer { visibility: hidden; }

    section[data-testid="stSidebar"] {
        background-color: #171717;
        border-right: 1px solid #2f2f2f;
    }
    section[data-testid="stSidebar"] * {
        color: #ececec !important;
    }

    .block-container {
        max-width: 780px;
        padding-top: 3.5rem;
        padding-bottom: 6rem;
    }

    .welcome-box {
        text-align: center;
        padding: 3rem 1rem 2rem;
    }
    .welcome-box h1 {
        font-size: 1.8rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 0.4rem;
    }
    .welcome-box p {
        color: #9ca3af;
        font-size: 0.95rem;
    }

    div[data-testid="stChatMessage"] {
        background-color: transparent;
        border-radius: 16px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background-color: #2f2f2f;
        border: 1px solid #383838;
    }

    .stTextInput input, .stTextArea textarea {
        background-color: #2f2f2f !important;
        color: #ffffff !important;
        border: 1px solid #424242 !important;
        border-radius: 24px !important;
        padding: 10px 18px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #10a37f !important;
        box-shadow: none !important;
    }

    .stButton > button {
        background-color: #2f2f2f;
        color: #ffffff;
        border: 1px solid #424242;
        border-radius: 20px;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background-color: #3f3f3f;
        border-color: #10a37f;
        color: #ffffff;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        justify-content: center;
        border-bottom: 1px solid #2f2f2f;
        padding-bottom: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #2f2f2f;
        border-radius: 20px;
        color: #d1d5db;
        padding: 6px 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #10a37f !important;
        color: #ffffff !important;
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
# SESSION STATE
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None

# =========================
# SIDEBAR (ChatGPT Style)
# =========================
with st.sidebar:
    st.markdown("### ✨ A Talent AI")
    if st.button("➕ নতুন কথোপকথন", use_container_width=True):
        st.session_state.messages = []
        st.session_state.audio_hash = None
        st.rerun()

    st.markdown("---")
    st.markdown("#### ⚙️ সেটিংস")
    voice_enabled = st.checkbox("🔊 ভয়েসে উত্তর শুনুন", value=True)
    
    st.markdown("---")
    st.caption("ডেভেলপার: Asma Akter 🇧🇩")

# =========================
# VOICE GENERATOR
# =========================
def generate_voice(text):
    try:
        ek = st.secrets["ELEVENLABS_API_KEY"].strip()
        url = "https://elevenlabs.io"
        headers = {
            "xi-api-key": ek,
            "Content-Type": "application/json"
        }
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2"
        }
        response = requests.post(url, json=data, headers=headers, timeout=60)
        if response.status_code == 200:
            return response.content
    except Exception:
        pass

    try:
        tts = gTTS(text=text, lang="bn")
        buffer = io.BytesIO()
        tts.write_to_fp(buffer)
        return buffer.getvalue()
    except Exception:
        return None

# =========================
# GEMINI AI FUNCTION
# =========================
def ask_ai(question, image=None, audio=None):
    key = st.secrets["GEMINI_API_KEY"].strip()
    url = (
        "https://googleapis.com"
        "v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + key
    )

    parts = [{"text": SYSTEM_PROMPT}]

    if image:
        image_bytes = image.getvalue()
        image_base64 = base64.b64encode(image_bytes).decode()
        parts.append({
            "inline_data": {
                "mime_type": image.type,
                "data": image_base64
            }
        })

    if audio:
        audio_bytes = audio["bytes"]
        audio_base64 = base64.b64encode(audio_bytes).decode()
        parts.append({
            "inline_data": {
                "mime_type": audio.get("mime_type", "audio/wav"),
                "data": audio_base64
            }
        })

    if question:
        parts.append({"text": "ব্যবহারকারীর প্রশ্ন: " + question})
    elif image:
        parts.append({"text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"})
    elif audio:
        parts.append({"text": "অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"})

    contents = []
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({
            "role": role,
            "parts": [{"text": msg["content"]}]
        })

    contents.append({"role": "user", "parts": parts})

    response = requests.post(url, json={"contents": contents}, timeout=60)
    response.raise_for_status()
    result = response.json()

    if "candidates" not in result:
        raise Exception("No AI response")

    answer_parts = result["candidates"][0]["content"]["parts"]
    answer = "".join(p.get("text", "") for p in answer_parts)

    if not answer:
        raise Exception("Empty AI response")

    return answer

# =========================
# MAIN TABS (Chat & Image)
# =========================
tab_chat, tab_image = st.tabs(["💬 A Talent Chat", "🎨 ছবি তৈরি করুন"])

with tab_chat:
    if len(st.session_state.messages) == 0:
        st.markdown("""
        <div class="welcome-box">
            <h1>✨ আমি কীভাবে সাহায্য করতে পারি?</h1>
            <p>A Talent AI — আপনার স্মার্ট বাংলা কৃত্রিম বুদ্ধিমত্তা সহকারী</p>
        </div>
        """, unsafe_allow_html=True)

        q_col1, q_col2 = st.columns(2)
        quick_prompt = None
        with q_col1:
            if st.button("📝 একটি বাংলা আবেদনপত্র লিখুন", use_container_width=True):
                quick_prompt = "একটি সুন্দর বাংলা ছুটির আবেদনপত্র লিখে দিন।"
            if st.button("📚 পড়াশোনায় ভালো করার টিপস", use_container_width=True):
                quick_prompt = "পড়াশোনায় মনোযোগ বাড়ানোর ৫টি কার্যকরী উপায় বলুন।"
        with q_col2:
            if st.button("💻 কোডিং ও ওয়েব ডেভেলপমেন্ট", use_container_width=True):
                quick_prompt = "নতুনদের জন্য Python ও ওয়েব ডেভেলপমেন্ট শেখার গাইডলাইন দিন।"
            if st.button("💡 নতুন প্রজেক্ট আইডিয়া", use_container_width=True):
                quick_prompt = "শিক্ষার্থীদের জন্য ৩টি ইউনিক এআই প্রজেক্ট আইডিয়া দিন।"
    else:
        quick_prompt = None

    for msg in st.session_state.messages:
        avatar = "🧑‍💻" if msg["role"] == "user" else "✨"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/mpeg")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns([1, 6, 1, 1])

    with col1:
        with st.popover("➕"):
            image_file = st.file_uploader(
                "ছবি আপলোড করুন",
                type=["jpg", "jpeg", "png"],
                key="chat_image"
            )

    with col2:
        question = st.text_input(
            "Message",
            placeholder="A Talent AI-কে মেসেজ করুন...",
            label_visibility="collapsed",
            key="user_message"
        )

    with col3:
        audio_data = mic_recorder(
            start_prompt="🎤",
            stop_prompt="⏹️",
            key="talent_voice",
            format="wav"
        )

    with col4:
        send_button = st.button("⬆️", use_container_width=True)

    new_audio = None
    if audio_data:
        current_hash = hashlib.sha256(audio_data["bytes"]).hexdigest()
        if current_hash != st.session_state.audio_hash:
image_found = True
if not image_found:
st.warning("ছবি তৈরি হয়নি। আবার চেষ্টা করুন।")
except Exception as e:
st.error(f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}")
