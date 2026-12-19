import streamlit as st
import requests
import base64
import io
import hashlib
import html
import json

from gtts import gTTS
from streamlit_mic_recorder import mic_recorder
import streamlit.components.v1 as components


# =====================================================
# PAGE SETTINGS
# =====================================================

st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown(
    '<meta name="google-site-verification" '
    'content="DR5F5qy1YGI2PCPru9P7LqLbMVrq-UTbdNFKIEyacXk" />',
    unsafe_allow_html=True
)


# =====================================================
# PREMIUM DESIGN
# =====================================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background:
        radial-gradient(circle at 5% 5%,
        #eee7ff 0%, transparent 25%),
        radial-gradient(circle at 95% 90%,
        #eee5ff 0%, transparent 25%),
        #faf9ff;
    color: #17152c;
}

/* REMOVE DEFAULT HEADER */

header {
    visibility: hidden;
    height: 0;
}

footer {
    visibility: hidden;
}

/* MAIN CONTAINER */

.block-container {
    max-width: 760px;
    padding-top: 0.8rem;
    padding-bottom: 1rem;
}

/* HEADER */

.main-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(255,255,255,0.96);
    padding: 12px 15px;
    border-radius: 22px;
    border: 1px solid #eeeafa;
    box-shadow: 0 4px 18px rgba(75,40,150,0.07);
    margin-bottom: 20px;
}

.logo-area {
    display: flex;
    align-items: center;
    gap: 10px;
}

.logo-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg,#7137ed,#4920bd);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 28px;
    font-weight: bold;
}

.logo-title {
    font-size: 21px;
    font-weight: 800;
    color: #17152c;
    line-height: 1.2;
}

.logo-subtitle {
    color: #7044ce;
    font-size: 13px;
}

/* CHAT */

[data-testid="stChatMessage"] {
    border-radius: 20px;
    padding: 13px;
    margin-bottom: 13px;
    border: 1px solid #eeeafa;
    background: white;
    box-shadow: 0 3px 12px rgba(60,40,100,0.04);
}

/* CHAT TEXT */

[data-testid="stChatMessage"] p {
    font-size: 16px;
    line-height: 1.7;
}

/* BUTTON DESIGN */

.stButton > button {
    border-radius: 15px;
    border: 1px solid #e7defe;
    background: white;
    color: #6232c9;
    font-weight: 600;
    min-height: 40px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #eee7ff;
    color: #5122bc;
    border-color: #a98aee;
}

/* SEND BUTTON */

.send-button .stButton > button {
    background: linear-gradient(135deg,#7139ed,#5120c9);
    color: white;
    border-radius: 50%;
    height: 48px;
    width: 48px;
    border: none;
    font-size: 21px;
}

/* INPUT */

.stTextInput input,
.stTextArea textarea {
    border-radius: 17px;
    border: 1px solid #ded5f5;
    background: white;
    padding: 12px;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    border-radius: 15px;
}

/* IMAGE CARD */

.image-card {
    background: white;
    border: 1px solid #e9e2fa;
    border-radius: 20px;
    padding: 10px;
    margin: 12px 0;
    box-shadow: 0 4px 15px rgba(50,30,100,0.07);
}

.image-title {
    font-size: 18px;
    font-weight: 700;
    color: #312052;
    padding: 8px;
}

/* QUICK ACTION */

.quick-title {
    color: #55427c;
    font-size: 14px;
    font-weight: 600;
    margin-top: 18px;
    margin-bottom: 8px;
}

/* NAVIGATION */

.nav-divider {
    border-top: 1px solid #eae4f7;
    margin-top: 15px;
    margin-bottom: 10px;
}

.nav-label {
    font-size: 12px;
    color: #625b70;
    text-align: center;
}

/* SECTION TITLE */

.section-title {
    font-size: 22px;
    font-weight: 800;
    color: #30204e;
    margin: 15px 0;
}

/* RESPONSIVE */

@media (max-width: 600px) {

    .block-container {
        padding-left: 10px;
        padding-right: 10px;
    }

    .logo-title {
        font-size: 18px;
    }

    [data-testid="stChatMessage"] p {
        font-size: 15px;
    }

}

</style>
""", unsafe_allow_html=True)


# =====================================================
# AI PERSONALITY
# =====================================================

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


# =====================================================
# SESSION MANAGEMENT
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Home"

if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = True

if "feedback" not in st.session_state:
    st.session_state.feedback = {}

if "regenerate" not in st.session_state:
    st.session_state.regenerate = False

if "generated_image" not in st.session_state:
    st.session_state.generated_image = None

if "search_query" not in st.session_state:
    st.session_state.search_query = ""


# =====================================================
# VOICE GENERATOR
# =====================================================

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

    # GTTS BACKUP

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


# =====================================================
# GEMINI AI
# =====================================================

def ask_ai(question, image=None, audio=None, history=None):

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

        if isinstance(image, dict):
            image_bytes = image["bytes"]
            image_type = image["type"]
        else:
            image_bytes = image.getvalue()
            image_type = image.type

        image_base64 = base64.b64encode(
            image_bytes
        ).decode()

        parts.append({
            "inline_data": {
                "mime_type": image_type,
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

    # HISTORY

    if history is None:
        history = st.session_state.messages

    contents = []

    for msg in history:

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


# =====================================================
# COPY FUNCTION
# =====================================================

def copy_text(text):

    safe_text = json.dumps(text, ensure_ascii=False)

    components.html(
        f"""
        <script>
        navigator.clipboard.writeText({safe_text});
        </script>
        """,
        height=0
    )


# =====================================================
# SIDEBAR MENU
# =====================================================

with st.sidebar:

    st.markdown("## ✨ A Talent AI")

    st.markdown("---")

    st.session_state.voice_enabled = st.checkbox(
        "🔊 ভয়েসে উত্তর শুনতে চাই",
        value=st.session_state.voice_enabled
    )

    st.markdown("---")

    if st.button(
        "🗑️ নতুন কথোপকথন",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.session_state.audio_hash = None

        st.session_state.feedback = {}

        st.rerun()

    st.markdown("---")

    st.caption("A Talent AI - Your Smart Assistant")


# =====================================================
# HEADER
# =====================================================

header_left, header_search, header_menu = st.columns(
    [6, 1, 1]
)

with header_left:

    st.markdown("""
    <div class="main-header">
        <div class="logo-area">
            <div class="logo-icon">A✦</div>
            <div>
                <div class="logo-title">A Talent AI</div>
                <div class="logo-subtitle">Bangladesh ✦</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


with header_search:

    with st.popover("🔍"):

        st.session_state.search_query = st.text_input(
            "চ্যাট খুঁজুন",
            value=st.session_state.search_query
        )


with header_menu:

    with st.popover("☰"):

        st.markdown("### Menu")

        if st.button("🏠 Home"):
            st.session_state.active_tab = "Home"
            st.rerun()

        if st.button("💬 Chat"):
            st.session_state.active_tab = "Chat"
            st.rerun()

        if st.button("▦ Tools"):
            st.session_state.active_tab = "Tools"
            st.rerun()

        if st.button("👤 Profile"):
            st.session_state.active_tab = "Profile"
            st.rerun()


# =====================================================
# REGENERATE LAST ANSWER
# =====================================================

if st.session_state.regenerate:

    st.session_state.regenerate = False

    if len(st.session_state.messages) >= 2:

        last_user = st.session_state.messages[-2]
        last_assistant = st.session_state.messages[-1]

        if (
            last_user["role"] == "user"
            and last_assistant["role"] == "assistant"
        ):

            question = last_user["content"]

            history = st.session_state.messages[:-2]

            image_data = last_user.get("image")
            audio_data = last_user.get("audio")

            try:

                with st.spinner("নতুন উত্তর তৈরি হচ্ছে..."):

                    answer = ask_ai(
                        question,
                        image=image_data,
                        audio=audio_data,
                        history=history
                    )

                    audio_output = None

                    if st.session_state.voice_enabled:
                        audio_output = generate_voice(answer)

                    st.session_state.messages[-1] = {
                        "role": "assistant",
                        "content": answer,
                        "audio": audio_output
                    }

            except Exception:
                st.error("আবার উত্তর তৈরি করা সম্ভব হয়নি।")


# =====================================================
# HOME / CHAT
# =====================================================

if st.session_state.active_tab in ["Home", "Chat"]:

    # WELCOME

    if not st.session_state.messages:

        st.markdown("""
        <div style="
            background:white;
            padding:22px;
            border-radius:22px;
            border:1px solid #eee7fa;
            box-shadow:0 4px 15px rgba(60,30,100,.05);
            margin-bottom:20px;
        ">

        <div style="font-size:25px;font-weight:800;color:#30204e;">
        আসসালামু আলাইকুম! 👋
        </div>

        <div style="font-size:18px;color:#41355b;margin-top:8px;">
        আমি আপনার AI সহকারী।
        </div>

        <div style="color:#777;margin-top:10px;">
        আমি কীভাবে আপনাকে আজ সাহায্য করতে পারি?
        </div>

        </div>
        """, unsafe_allow_html=True)

    # SEARCH

    search_value = st.session_state.search_query.strip().lower()

    if search_value:

        st.markdown("### 🔍 Search Results")

        found = False

        for msg in st.session_state.messages:

            if search_value in msg["content"].lower():

                st.info(msg["content"])

                found = True

        if not found:
            st.caption("কোনো মেসেজ পাওয়া যায়নি।")

    else:

        # CHAT HISTORY

        for index, msg in enumerate(
            st.session_state.messages
        ):

            role = msg["role"]

            avatar = (
                "👤"
                if role == "user"
                else "✨"
            )

            with st.chat_message(
                role,
                avatar=avatar
            ):

                st.markdown(msg["content"])

                if msg.get("image"):

                    st.image(
                        io.BytesIO(msg["image"]["bytes"]),
                        width=250
                    )

                if msg.get("audio"):

                    st.audio(
                        msg["audio"],
                        format="audio/mpeg"
                    )

                # MESSAGE ACTIONS

                if role == "assistant":

                    c1, c2, c3, c4 = st.columns(4)

                    with c1:

                        if st.button(
                            "📋",
                            key=f"copy_{index}",
                            help="Copy"
                        ):

                            copy_text(msg["content"])

                            st.toast("কপি করা হয়েছে!")

                    with c2:

                        if st.button(
                            "👍",
                            key=f"like_{index}",
                            help="ভালো লেগেছে"
                        ):

                            st.session_state.feedback[index] = "like"

                            st.toast("ধন্যবাদ!")

                    with c3:

                        if st.button(
                            "👎",
                            key=f"dislike_{index}",
                            help="ভালো লাগেনি"
                        ):

                            st.session_state.feedback[index] = "dislike"

                            st.toast("আপনার মতামত গ্রহণ করা হয়েছে।")

                    with c4:

                        if index == len(st.session_state.messages) - 1:

                            if st.button(
                                "🔄",
                                key=f"refresh_{index}",
                                help="আবার উত্তর তৈরি করুন"
                            ):

                                st.session_state.regenerate = True

                                st.rerun()


# =====================================================
# TOOLS PAGE
# =====================================================

if st.session_state.active_tab == "Tools":

    st.markdown(
        '<div class="section-title">🎨 AI Tools</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 🖼️ AI Image Generator")

    image_prompt = st.text_area(
        "কী ধরনের ছবি তৈরি করতে চান লিখুন:",
        placeholder="একটি বাস্তব মানুষের মতো সুন্দর ছবি তৈরি করো...",
        height=110,
        key="image_prompt"
    )

    if st.button(
        "✨ ছবি তৈরি করুন",
        use_container_width=True
    ):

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

                for part in image_result[
                    "candidates"
                ][0]["content"]["parts"]:

                    if "inlineData" in part:

                        image_bytes = base64.b64decode(
                            part["inlineData"]["data"]
                        )

                        st.session_state.generated_image = (
                            image_bytes
                        )

                        image_found = True

                if not image_found:

                    st.warning(
                        "ছবি তৈরি হয়নি। আবার চেষ্টা করুন।"
                    )

            except Exception as e:

                st.error(
                    f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}"
                )

        # GENERATED IMAGE CARD

    if st.session_state.generated_image:

        st.markdown("""
        <div class="image-card">
            <div class="image-title">
                ✨ আপনার তৈরি ছবি
            </div>
        </div>
        """, unsafe_allow_html=True)

        image_bytes = st.session_state.generated_image

        st.image(
            io.BytesIO(image_bytes),
            use_container_width=True
        )