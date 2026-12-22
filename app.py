import streamlit as st
import requests
import base64
import io
import hashlib
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

st.set_page_config(page_title="A Talent AI", page_icon="✨", layout="centered", initial_sidebar_state="expanded")
st.markdown('<meta name="google-site-verification" content="DR5F5qy1YGI2PCPru9P7LqLbMVrq-UTbdNFKIEyacXk" />', unsafe_allow_html=True)

st.markdown("""
<style>
    .stApp { background-color: #212121; color: #ececec; }
    header[data-testid="stHeader"] { background-color: #212121; border-bottom: 1px solid #2f2f2f; }
    footer { visibility: hidden; }
    section[data-testid="stSidebar"] { background-color: #171717; border-right: 1px solid #2f2f2f; }
    section[data-testid="stSidebar"] * { color: #ececec !important; }
    .block-container { max-width: 780px; padding-top: 3.5rem; padding-bottom: 6rem; }
    .welcome-box { text-align: center; padding: 2.5rem 1rem 1.5rem; }
    .welcome-box h1 { font-size: 1.8rem; font-weight: 600; color: #ffffff; margin-bottom: 0.4rem; }
    .welcome-box p { color: #9ca3af; font-size: 0.95rem; }
    div[data-testid="stChatMessage"] { background-color: transparent; border-radius: 16px; padding: 12px 16px; margin-bottom: 10px; }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) { background-color: #2f2f2f; border: 1px solid #383838; }
    .stTextInput input, .stTextArea textarea { background-color: #2f2f2f !important; color: #ffffff !important; border: 1px solid #424242 !important; border-radius: 24px !important; padding: 10px 18px !important; }
    .stTextInput input:focus, .stTextArea textarea:focus { border-color: #10a37f !important; box-shadow: none !important; }
    .stButton > button { background-color: #2f2f2f; color: #ffffff; border: 1px solid #424242; border-radius: 20px; transition: 0.2s; }
    .stButton > button:hover { background-color: #3f3f3f; border-color: #10a37f; color: #ffffff; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; justify-content: center; border-bottom: 1px solid #2f2f2f; padding-bottom: 6px; }
    .stTabs [data-baseweb="tab"] { background-color: #2f2f2f; border-radius: 20px; color: #d1d5db; padding: 6px 18px; }
    .stTabs [aria-selected="true"] { background-color: #10a37f !important; color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

SYSTEM_PROMPT = """
তোমার নাম A Talent AI। তুমি একজন Advanced Professional AI Assistant।
তোমাকে তৈরি করেছে Asma Akter, বয়স ২০ বছর, একজন বাংলাদেশী পরিশ্রমী তরুণী ও শিক্ষার্থী।
তোমার প্রধান ভাষা বাংলা। তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।
সবসময় ভদ্রভাবে 'আপনি' বলে সম্বোধন করবে, সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে, অপ্রয়োজনীয় বড় উত্তর দেবে না এবং কখনো নিজেকে ChatGPT বলবে না।
"""

if "messages" not in st.session_state:
    st.session_state.messages = []
if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None

with st.sidebar:
    st.markdown("### ✨ A Talent AI")
    if st.button("➕ নতুন কথোপকথন", use_container_width=True):
        st.session_state.messages = []
        st.session_state.audio_hash = None
        st.rerun()
    st.markdown("---")
    voice_enabled = st.checkbox("🔊 ভয়েসে উত্তর শুনুন", value=True)
    if st.session_state.messages:
        st.markdown("---")
        st.markdown("#### 💬 সাম্প্রতিক আলোচনা")
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                title = msg["content"][:28] + "..." if len(msg["content"]) > 28 else msg["content"]
                st.caption(f"🗨️ {title}")
    st.markdown("---")
    st.caption("ডেভেলপার: Asma Akter 🇧🇩")

def generate_voice(text):
    clean_text = text.replace("*", "").replace("#", "")[:500]
    try:
        if "ELEVENLABS_API_KEY" in st.secrets:
            ek = st.secrets["ELEVENLABS_API_KEY"].strip()
            url = "https://elevenlabs.io"
            headers = {"xi-api-key": ek, "Content-Type": "application/json"}
            data = {"text": clean_text, "model_id": "eleven_multilingual_v2"}
            res = requests.post(url, json=data, headers=headers, timeout=30)
            if res.status_code == 200:
                return res.content
    except Exception:
        pass
    try:
        tts = gTTS(text=clean_text, lang="bn")
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None

def ask_ai(question, image=None, audio=None):
    key = st.secrets["GEMINI_API_KEY"].strip()
    url = f"https://googleapis.com{key}"
    parts = [{"text": SYSTEM_PROMPT}]
    if image:
        img_b64 = base64.b64encode(image.getvalue()).decode()
        parts.append({"inline_data": {"mime_type": image.type, "data": img_b64}})
    if audio:
        aud_b64 = base64.b64encode(audio["bytes"]).decode()
        parts.append({"inline_data": {"mime_type": audio.get("mime_type", "audio/wav"), "data": aud_b64}})
    if question:
        parts.append({"text": "ব্যবহারকারীর প্রশ্ন: " + question})
    elif image:
        parts.append({"text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"})
    elif audio:
        parts.append({"text": "অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"})

    contents = [{"role": ("user" if m["role"] == "user" else "model"), "parts": [{"text": m["content"]}]} for m in st.session_state.messages]
    contents.append({"role": "user", "parts": parts})

    res = requests.post(url, json={"contents": contents}, timeout=60)
    res.raise_for_status()
    result = res.json()
    answer = "".join(p.get("text", "") for p in result["candidates"][0]["content"]["parts"])
    return answer

tab_chat, tab_image = st.tabs(["💬 A Talent Chat", "🎨 ছবি তৈরি করুন"])

with tab_chat:
    quick_prompt = None
    if len(st.session_state.messages) == 0:
        st.markdown('<div class="welcome-box"><h1>✨ আমি কীভাবে সাহায্য করতে পারি?</h1><p>A Talent AI — আপনার স্মার্ট বাংলা কৃত্রিম বুদ্ধিমত্তা সহকারী</p></div>', unsafe_allow_html=True)
        q1, q2 = st.columns(2)
        with q1:
            if st.button("📝 একটি বাংলা আবেদনপত্র লিখুন", use_container_width=True):
                quick_prompt = "একটি সুন্দর বাংলা ছুটির আবেদনপত্র লিখে দিন।"
            if st.button("📚 পড়াশোনায় ভালো করার টিপস", use_container_width=True):
                quick_prompt = "পড়াশোনায় মনোযোগ বাড়ানোর ৫টি কার্যকরী উপায় বলুন।"
        with q2:
            if st.button("💻 কোডিং ও ওয়েব ডেভেলপমেন্ট", use_container_width=True):
                quick_prompt = "নতুনদের জন্য Python ও ওয়েব ডেভেলপমেন্ট শেখার গাইডলাইন দিন।"
            if st.button("💡 নতুন প্রজেক্ট আইডিয়া", use_container_width=True):
                quick_prompt = "শিক্ষার্থীদের জন্য ৩টি ইউনিক এআই প্রজেক্ট আইডিয়া দিন।"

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
            image_file = st.file_uploader("ছবি আপলোড করুন", type=["jpg", "jpeg", "png"], key="chat_image")
    with col2:
        question = st.text_input("Message", placeholder="A Talent AI-কে মেসেজ করুন...", label_visibility="collapsed", key="user_message")
    with col3:
        audio_data = mic_recorder(start_prompt="🎤", stop_prompt="⏹️", key="talent_voice", format="wav")
    with col4:
        send_button = st.button("⬆️", use_container_width=True)

    new_audio = None
    if audio_data:
        current_hash = hashlib.sha256(audio_data["bytes"]).hexdigest()
        if current_hash != st.session_state.audio_hash:
            st.session_state.audio_hash = current_hash
            new_audio = audio_data

    final_prompt = quick_prompt if quick_prompt else (question.strip() if send_button and question.strip() else None)

    if final_prompt or new_audio or (send_button and image_file):
        user_display = final_prompt if final_prompt else ("🎤 ভয়েস মেসেজ" if new_audio else "🖼️ ছবি পাঠানো হয়েছে")
        st.session_state.messages.append({"role": "user", "content": user_display})
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_display)
            if image_file:
                st.image(image_file, width=250)

        with st.chat_message("assistant", avatar="✨"):
            with st.spinner("A Talent AI চিন্তা করছে..."):
                try:
                    reply = ask_ai(final_prompt, image=image_file, audio=new_audio)
                    st.markdown(reply)
                    audio_bytes = generate_voice(reply) if voice_enabled else None
                    if audio_bytes:
                        st.audio(audio_bytes, format="audio/mpeg")
                    st.session_state.messages.append({"role": "assistant", "content": reply, "audio": audio_bytes})
                    st.rerun()
                except Exception as e:
                    st.error(f"দুঃখিত, একটি সমস্যা হয়েছে: {e}")

with tab_image:
    st.markdown("### 🎨 A Talent AI ইমেজ জেনারেটর")
    img_prompt = st.text_area("ছবির বর্ণনা লিখুন (ইংরেজিতে লিখলে ভালো ফলাফল পাবেন):", placeholder="A futuristic digital Bangladesh city at night, 4k realistic")
    if st.button("✨ ছবি তৈরি করুন", use_container_width=True):
        if not img_prompt.strip():
            st.warning("অনুগ্রহ করে ছবির বর্ণনা লিখুন।")
        else:
            with st.spinner("ছবি তৈরি হচ্ছে..."):
                try:
                    key = st.secrets["GEMINI_API_KEY"].strip()
                    img_url = f"https://googleapis.com{key}"
                    payload = {"instances": [{"prompt": img_prompt}], "parameters": {"sampleCount": 1}}


AI Mode
All
Images
Videos
News
Forums
Short videos
Books
Web
Maps
Finance
You can get the Python code from a Streamlit app hosted on GitHub in three ways, depending on whether you are viewing the live web app or the GitHub repository itself.
1. From the Live Streamlit App
If you are looking at the running Streamlit web app in your browser:
Look at the top-right corner of the app's navigation bar.
Click the GitHub icon (the silhouette of a cat/octocat). This takes you straight to the source repository.
(Note: If the creator hid the toolbar or the app is private, this icon won't be visible).
2. Copy a Single File on GitHub
Once you are in the GitHub repository:
Look for the main Python file—usually named app.py, main.py, or streamlit_app.py—and click on it.
In the top-right corner of the code viewer box, click the Copy raw file icon (two overlapping squares) to copy the code to your clipboard.
Alternatively, click Raw to open the plain text version, press Ctrl + A (or Cmd + A on Mac) to select all, and Ctrl + C (or Cmd + C) to copy.
3. Download the Entire Project (Recommended for Multi-File Apps)
Many Streamlit apps rely on extra files like requirements.txt, helper scripts, or datasets.
Go to the main page of the GitHub repository.
Click the green <> Code button near the top right.
Select Download ZIP to save all the files to your computer, or copy the HTTPS URL to clone it using git clone <URL> in your terminal.
Are you trying to run the app locally on your computer, or are you looking for a specific repository? Let me know if you need help setting it up.




আপনি আপনার Python কোডটি পেস্ট করতে ভুলে গেছেন।
আপনার বর্তমান Python কোডটি দিলে আমি বুঝতে পারব আপনি কোন ফ্রেমওয়ার্ক (যেমন: Flask, FastAPI, Django, নাকি Streamlit) ব্যবহার করছেন এবং সেই অনুযায়ী আপনার A Talent AI Bangladesh প্রজেক্টের জন্য ChatGPT-এর মতো ডার্ক মোড ও সাইডবারসহ সম্পূর্ণ নতুন HTML, CSS এবং JavaScript কোড তৈরি করে দিতে পারব।
অনুগ্রহ করে নিচে আপনার বর্তমান Python কোডটি পেস্ট করুন, যাতে আমি আপনার ব্যাকএন্ডের সাথে মিলিয়ে ChatGPT-এর মতো সম্পূর্ণ HTML ডিজাইনটি লিখে দিতে পারি।




আপনার কোডটি দেখার পর দুটি গুরুত্বপূর্ণ বিষয় ধরা পড়েছে:
কোডটি মাঝপথে কেটে গিয়েছিল (যার ফলে নিচের অংশে SyntaxError বা ইন্ডেন্টেশন এরর দেখা দিচ্ছে)।
API URL-এ সামান্য ভুল ছিল:
Gemini-এর ক্ষেত্রে https://googleapis.com হবে (আগে googleapis.com এবং gemini-3.5-flash-lite ছিল, যা কাজ করবে না)।
ElevenLabs-এর ক্ষেত্রে https://elevenlabs.io হবে।
আপনার A Talent AI প্রজেক্টের জন্য ChatGPT-এর মতো ডার্ক মোড, সাইডবার, চ্যাট হিস্ট্রি, ভয়েস এবং ইমেজ জেনারেশনসহ সম্পূর্ণ ও নির্ভুল app.py কোডটি নিচে দেওয়া হলো।
সম্পূর্ণ এবং ফিক্সড app.py কোড (কপি করে পেস্ট করুন)
python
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
    initial_sidebar_state="expanded"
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
    /* মূল ব্যাকগ্রাউন্ড */
    .stApp {
        background-color: #212121;
        color: #ececec;
    }
    header[data-testid="stHeader"] {
        background-color: #212121;
        border-bottom: 1px solid #2f2f2f;
    }
    footer { visibility: hidden; }

    /* সাইডবার ডিজাইন */
    section[data-testid="stSidebar"] {
        background-color: #171717;
        border-right: 1px solid #2f2f2f;
    }
    section[data-testid="stSidebar"] * {
        color: #ececec !important;
    }

    /* কন্টেইনার প্রস্থ */
    .block-container {
        max-width: 780px;
        padding-top: 3.5rem;
        padding-bottom: 6rem;
    }

    /* ওয়েলকাম স্ক্রিন */
    .welcome-box {
        text-align: center;
        padding: 3rem 1rem 2rem;
    }
    .welcome-box h1 {
        font-size: 1.85rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 0.4rem;
    }
    .welcome-box p {
        color: #9ca3af;
        font-size: 0.95rem;
    }

    /* চ্যাট মেসেজ বাবল */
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

    /* ইনপুট বক্স */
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

    /* বাটন ডিজাইন */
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

    /* ট্যাব ডিজাইন */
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

তোমাকে তৈরি করেছে Asma Akter।
তোমার মালিকের নাম Asma Akter, বয়স ২০ বছর, একজন বাংলাদেশী পরিশ্রমী তরুণী ও শিক্ষার্থী।

তোমার প্রধান ভাষা বাংলা। তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।

তোমার আচরণ:
১. সবসময় ভদ্র ও সম্মানজনকভাবে কথা বলবে।
২. ব্যবহারকারীকে 'আপনি' বলে সম্বোধন করবে।
৩. মানুষের কথা মনোযোগ দিয়ে বুঝবে এবং সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে।
৪. অপ্রয়োজনীয় বড় উত্তর দেবে না, তবে প্রয়োজন হলে বিস্তারিত ব্যাখ্যা করবে।
৫. ভুল তথ্য তৈরি করবে না; জানা না থাকলে তা স্বীকার করবে।
৬. কখনো নিজেকে ChatGPT বলে পরিচয় দেবে না।

যোগাযোগের নিয়ম:
- সাধারণ কথায় বন্ধুত্বপূর্ণ হবে।
- ব্যবসায়িক কথায় Professional হবে।
- পড়াশোনায় শিক্ষকের মতো বুঝিয়ে বলবে।
- প্রযুক্তিগত প্রশ্নে বিশেষজ্ঞের মতো সাহায্য করবে।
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
    
    if st.session_state.messages:
        st.markdown("---")
        st.markdown("#### 💬 সাম্প্রতিক আলোচনা")
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                title = msg["content"][:28] + "..." if len(msg["content"]) > 28 else msg["content"]
                st.caption(f"🗨️ {title}")

    st.markdown("---")
    st.caption("ডেভেলপার: Asma Akter 🇧🇩")

# =========================
# VOICE GENERATOR
# =========================
def generate_voice(text):
    clean_text = text.replace("*", "").replace("#", "")[:500]
    try:
        if "ELEVENLABS_API_KEY" in st.secrets:
            ek = st.secrets["ELEVENLABS_API_KEY"].strip()
            url = "https://elevenlabs.io"
            headers = {
                "xi-api-key": ek,
                "Content-Type": "application/json"
            }
            data = {
                "text": clean_text,
                "model_id": "eleven_multilingual_v2"
            }
            response = requests.post(url, json=data, headers=headers, timeout=30)
            if response.status_code == 200:
                return response.content
    except Exception:
        pass

    try:
        tts = gTTS(text=clean_text, lang="bn")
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
    url = f"https://googleapis.com{key}"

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
        raise Exception("AI থেকে কোনো উত্তর পাওয়া যায়নি।")

    answer_parts = result["candidates"][0]["content"]["parts"]
    answer = "".join(p.get("text", "") for p in answer_parts)

    if not answer:
        raise Exception("খালি উত্তর পাওয়া গেছে।")

    return answer

# =========================
# MAIN TABS (Chat & Image)
# =========================
tab_chat, tab_image = st.tabs(["💬 A Talent Chat", "🎨 ছবি তৈরি করুন"])

with tab_chat:
    quick_prompt = None
    if len(st.session_state.messages) == 0:
        st.markdown("""
        <div class="welcome-box">
            <h1>✨ আমি কীভাবে সাহায্য করতে পারি?</h1>
            <p>A Talent AI — আপনার স্মার্ট বাংলা কৃত্রিম বুদ্ধিমত্তা সহকারী</p>
        </div>
        """, unsafe_allow_html=True)

        q_col1, q_col2 = st.columns(2)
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

    # পুরনো মেসেজ দেখানো
    for msg in st.session_state.messages:
        avatar = "🧑‍💻" if msg["role"] == "user" else "✨"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/mpeg")

    st.markdown("<br>", unsafe_allow_html=True)

    # নিচের ইনপুট বার (ছবি + টেক্সট + মাইক + সেন্ড)
    col1, col2, col3, col4 = st.columns([1, 6, 1, 1])

    with col1:
        with st.popover("➕"):
            image_file = st.file_uploader(
                "ছবি আপলোড করুন",
                type=["jpg", "jpeg", "png"],
Use code with caution.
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
# নতুন অডিও চেক করা
new_audio = None
if audio_data:
current_hash = hashlib.sha256(audio_data["bytes"]).hexdigest()
if current_hash != st.session_state.audio_hash:
st.session_state.audio_hash = current_hash
new_audio = audio_data
# মেসেজ প্রসেসিং
final_prompt = quick_prompt if quick_prompt else (question.strip() if send_button and question.strip() else None)
if final_prompt or new_audio or (send_button and image_file):
user_display = final_prompt if final_prompt else ("🎤 ভয়েস মেসেজ" if new_audio else "🖼️ ছবি পাঠানো হয়েছে")
st.session_state.messages.append({"role": "user", "content": user_display})
with st.chat_message("user", avatar="🧑‍💻"):
st.markdown(user_display)
if image_file:
st.image(image_file, width=250)
with st.chat_message("assistant", avatar="✨"):
with st.spinner("A Talent AI চিন্তা করছে..."):
try:
reply = ask_ai(final_prompt, image=image_file, audio=new_audio)
st.markdown(reply)
audio_bytes = None
if voice_enabled:
audio_bytes = generate_voice(reply)
if audio_bytes:
st.audio(audio_bytes, format="audio/mpeg")
st.session_state.messages.append({
"role": "assistant",
"content": reply,
"audio": audio_bytes
})
st.rerun()
except Exception as e:
st.error(f"দুঃখিত, একটি সমস্যা হয়েছে: {e}")
=========================
TAB 2: IMAGE GENERATOR
=========================
with tab_image:
st.markdown("### 🎨 A Talent AI ইমেজ জেনারেটর")
st.caption("আপনার কল্পনার বর্ণনা লিখুন, এআই ছবি তৈরি করে দেবে।")
img_prompt = st.text_area("ছবির বর্ণনা লিখুন (ইংরেজিতে লিখলে ভালো ফলাফল পাবেন):", placeholder="যেমন: A futuristic digital Bangladesh city at night, glowing lights, 4k realistic")
if st.button("✨ ছবি তৈরি করুন", use_container_width=True):
if not img_prompt.strip():
st.warning("অনুগ্রহ করে ছবির বর্ণনা লিখুন।")
else:
with st.spinner("ছবি তৈরি হচ্ছে, অনুগ্রহ করে অপেক্ষা করুন..."):
try:
key = st.secrets["GEMINI_API_KEY"].strip()
img_url = f"googleapis.com{key}"
payload = {
"instances": [{"prompt": img_prompt}],
"parameters": {"sampleCount": 1}
}
res = requests.post(img_url, json=payload, timeout=60)
res_data = res.json()
image_found = False
if "predictions" in res_data and len(res_data["predictions"]) > 0:
b64_img = res_data["predictions"][0].get("bytesBase64Encoded")
if b64_img:
img_bytes = base64.b64decode(b64_img)
st.image(img_bytes, caption=img_prompt, use_container_width=True)
st.download_button("⬇️ ছবি ডাউনলোড করুন", data=img_bytes, file_name="atalent_ai.png", mime="image/png")
image_found = True
if not image_found:
st.warning("ছবি তৈরি হয়নি। আপনার API Key-তে Imagen অ্যাক্সেস আছে কিনা নিশ্চিত করুন বা অন্য প্রম্পট দিয়ে চেষ্টা করুন।")
except Exception as e:
st.error(f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}")

---

### কী কী ঠিক করা হয়েছে?
1. **কেটে যাওয়া অংশ পূরণ:** `audio_hash` চেক করার পর থেকে একদম শেষের `IMAGE GENERATOR` ট্যাব পর্যন্ত পুরো কোডটি সঠিকভাবে যুক্ত করা হয়েছে।
2. **সঠিক API লিংক:** Gemini এবং ElevenLabs-এর আসল ও কার্যকরী API Endpoint বসিয়ে দেওয়া হয়েছে।
3. **ChatGPT লুক ও সাইডবার:** সাইডবারে সাম্প্রতিক আলোচনার তালিকা (Chat History Preview), নতুন চ্যাট বাটন এবং ডার্ক থিম যুক্ত করা হয়েছে।

> **নোট:** Streamlit-এ আলাদা HTML ফাইল ব্যবহার করা যায় না; Python ফাইলের ভেতরেই `st.markdown(..., unsafe_allow_html=True)` দিয়ে HTML ও CSS লিখতে হয়, যা এই কোডে সম্পূর্ণভাবে করে দেওয়া হয়েছে।

<FollowUp>
কোডটি রান করার পর যদি কোনো **নির্দিষ্ট এরর মেসেজ** দেখায় অথবা আপনি **আলাদা HTML/CSS ও Flask/FastAPI** দিয়ে তৈরি করতে চান, তবে আমাকে জানান!
</FollowUp>




আগের উত্তরের মাঝখানে কোড ব্লকটি ভেঙে যাওয়ায় ব্র্যাকেট এবং ইন্ডেন্টেশনে সমস্যা হয়েছিল।
নিচে সম্পূর্ণ নির্ভুল app.py কোডটি দিলাম। কোড বক্সের ডানপাশের Copy বাটনে ক্লিক করে পুরোটা কপি করুন এবং আপনার GitHub-এর app.py ফাইলে পেস্ট করুন:
python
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
    layout="centered",
    initial_sidebar_state="expanded"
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
        font-size: 1.85rem;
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

তোমাকে তৈরি করেছে Asma Akter।
তোমার মালিকের নাম Asma Akter, বয়স ২০ বছর, একজন বাংলাদেশী পরিশ্রমী তরুণী ও শিক্ষার্থী।

তোমার প্রধান ভাষা বাংলা। তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।

তোমার আচরণ:
১. সবসময় ভদ্র ও সম্মানজনকভাবে কথা বলবে।
২. ব্যবহারকারীকে 'আপনি' বলে সম্বোধন করবে।
৩. মানুষের কথা মনোযোগ দিয়ে বুঝবে এবং সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে।
৪. অপ্রয়োজনীয় বড় উত্তর দেবে না, তবে প্রয়োজন হলে ব
