import base64
import hashlib
import io
import urllib.parse

import requests
import streamlit as st
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

st.set_page_config(
    page_title="A Talent AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    '<meta name="google-site-verification" content="DR5F5qy1YGI2PCPru9P7LqLbMVrq-UTbdNFKIEyacXk" />',
    unsafe_allow_html=True,
)

st.markdown(
    """
<style>
.stApp { background-color: #212121; color: #ececec; }
header[data-testid="stHeader"] { background-color: #212121; border-bottom: 1px solid #2f2f2f; }
footer { visibility: hidden; }
section[data-testid="stSidebar"] { background-color: #171717; border-right: 1px solid #2f2f2f; }
.block-container { max-width: 780px; padding-top: 2.5rem; padding-bottom: 5rem; }

.welcome-box { text-align: center; padding: 2rem 1rem 1.2rem; }
.welcome-box h1 { font-size: 1.8rem; font-weight: 600; color: #ffffff; margin-bottom: 0.4rem; }
.welcome-box p { color: #9ca3af; font-size: 0.95rem; }

div[data-testid="stChatMessage"] {
    background-color: #262626;
    border: 1px solid #323232;
    border-radius: 16px;
    padding: 12px 16px;
    margin-bottom: 10px;
}

.stButton > button {
    background-color: #2f2f2f;
    color: #ffffff;
    border: 1px solid #424242;
    border-radius: 14px;
    transition: 0.2s;
}
.stButton > button:hover {
    background-color: #3a3a3a;
    border-color: #10a37f;
    color: #ffffff;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    justify-content: center;
    border-bottom: 1px solid #2f2f2f;
    padding-bottom: 8px;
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
""",
    unsafe_allow_html=True,
)

SYSTEM_PROMPT = (
    "তোমার নাম A Talent AI। তুমি একজন Advanced Professional AI Assistant। "
    "তোমাকে তৈরি করেছে Asma Akter, একজন বাংলাদেশী শিক্ষার্থী। তোমার প্রধান ভাষা বাংলা। "
    "সবসময় ভদ্রভাবে 'আপনি' বলে সম্বোধন করবে, সঠিক উত্তর দেবে এবং কখনো নিজেকে ChatGPT বলবে না।"
)

# ==========================================
# এখানে আপনার FAQ (প্রশ্ন: উত্তর) এডিট করুন
# ==========================================
FAQ_DATA = {
    "তোমার নাম কী": "আমার নাম A Talent AI। আমি আপনাকে বাংলায় বিভিন্ন কাজে সাহায্য করার জন্য তৈরি।",
    "তোমাকে কে তৈরি করেছে": "আমাকে তৈরি করেছেন Asma Akter, একজন বাংলাদেশী শিক্ষার্থী।",
    "তুমি কী কী করতে পারো": "আমি প্রশ্নের উত্তর দিতে, লেখালেখি ও কোডিংয়ে সাহায্য করতে, ছবি বিশ্লেষণ করতে এবং ছবি তৈরি করতে পারি।",
}


def find_faq_answer(question: str | None):
    if not question:
        return None
    q = question.strip().lower()
    for faq_q, faq_a in FAQ_DATA.items():
        key = faq_q.strip().lower()
        if q == key or key in q:
            return faq_a
    return None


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

    user_msgs = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
    if user_msgs:
        st.markdown("---")
        st.markdown("#### 💬 সাম্প্রতিক আলোচনা")
        for title in user_msgs[-8:]:
            short = title[:28] + "..." if len(title) > 28 else title
            st.caption(f"🗨️ {short}")

    st.markdown("---")
    st.caption("ডেভেলপার: Asma Akter 🇧🇩")


def generate_voice(text: str):
    clean_text = text.replace("*", "").replace("#", "")[:500]
    try:
        if "ELEVENLABS_API_KEY" in st.secrets:
            ek = st.secrets["ELEVENLABS_API_KEY"].strip()
            url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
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


def ask_ai(question=None, image_bytes=None, image_mime=None, audio=None):
    faq_reply = find_faq_answer(question)
    if faq_reply and not image_bytes and not audio:
        return faq_reply

    if "GEMINI_API_KEY" not in st.secrets:
        raise RuntimeError("st.secrets-এ GEMINI_API_KEY সেট করা নেই।")

    key = st.secrets["GEMINI_API_KEY"].strip()
    model = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"

    contents = []
    for m in st.session_state.messages[-10:]:
        role = "user" if m["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": m["content"]}]})

    parts = []
    if image_bytes:
        img_b64 = base64.b64encode(image_bytes).decode()
        parts.append({"inline_data": {"mime_type": image_mime or "image/png", "data": img_b64}})
    if audio:
        aud_b64 = base64.b64encode(audio["bytes"]).decode()
        parts.append({"inline_data": {"mime_type": audio.get("mime_type", "audio/wav"), "data": aud_b64}})

    if question:
        parts.append({"text": question})
    elif image_bytes:
        parts.append({"text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"})
    elif audio:
        parts.append({"text": "অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"})

    contents.append({"role": "user", "parts": parts})

    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
    }
    res = requests.post(url, json=payload, timeout=60)
    res.raise_for_status()
    result = res.json()
    candidates = result.get("candidates", [])
    if not candidates:
        raise RuntimeError("মডেল থেকে কোনো উত্তর আসেনি।")
    return "".join(p.get("text", "") for p in candidates[0]["content"]["parts"])


tab_chat, tab_faq, tab_image = st.tabs(["💬 A Talent Chat", "❓ FAQ", "🎨 ছবি তৈরি করুন"])

with tab_chat:
    quick_prompt = None
    if len(st.session_state.messages) == 0:
        st.markdown(
            '<div class="welcome-box"><h1>✨ আমি কীভাবে সাহায্য করতে পারি?</h1>'
            "<p>A Talent AI — আপনার স্মার্ট বাংলা কৃত্রিম বুদ্ধিমত্তা সহকারী</p></div>",
            unsafe_allow_html=True,
        )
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
            if msg.get("image"):
                st.image(msg["image"], width=260)
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/mpeg")

    with st.expander("📎 ছবি বা ভয়েস যুক্ত করুন"):
        c1, c2 = st.columns(2)
        with c1:
            image_file = st.file_uploader("ছবি আপলোড করুন", type=["jpg", "jpeg", "png"], key="chat_image")
        with c2:
            audio_data = mic_recorder(start_prompt="🎤 রেকর্ড শুরু", stop_prompt="⏹️ থামান", key="talent_voice", format="wav")

    new_audio = None
    if audio_data and audio_data.get("bytes"):
        current_hash = hashlib.sha256(audio_data["bytes"]).hexdigest()
        if current_hash != st.session_state.audio_hash:
            st.session_state.audio_hash = current_hash
            new_audio = audio_data

    typed_prompt = st.chat_input("A Talent AI-কে মেসেজ করুন...")
    final_prompt = quick_prompt or (typed_prompt.strip() if typed_prompt and typed_prompt.strip() else None)

    if final_prompt or new_audio or image_file:
        img_bytes = image_file.getvalue() if image_file else None
        img_mime = image_file.type if image_file else None

        user_display = final_prompt or ("🎤 ভয়েস মেসেজ" if new_audio else "🖼️ ছবি পাঠানো হয়েছে")
        st.session_state.messages.append(
            {"role": "user", "content": user_display, "image": img_bytes}
        )

        try:
            with st.spinner("A Talent AI চিন্তা করছে..."):
                reply = ask_ai(
                    question=final_prompt,
                    image_bytes=img_bytes,
                    image_mime=img_mime,
                    audio=new_audio,
                )
                audio_bytes = generate_voice(reply) if voice_enabled else None
                st.session_state.messages.append(
                    {"role": "assistant", "content": reply, "audio": audio_bytes}
                )
            st.rerun()
        except Exception as e:
            st.error(f"দুঃখিত, একটি সমস্যা হয়েছে: {e}")

with tab_faq:
    st.markdown("### ❓ সাধারণ জিজ্ঞাসা (FAQ)")
    st.caption("কোডের উপরের `FAQ_DATA` ডিকশনারি বদলালে এখানেও আপডেট হবে।")
    for q_text, a_text in FAQ_DATA.items():
        with st.expander(q_text):
            st.write(a_text)

with tab_image:
    st.markdown("### 🎨 A Talent AI ইমেজ জেনারেটর")
    img_prompt = st.text_area(
        "ছবির বর্ণনা লিখুন (ইংরেজিতে লিখলে ভালো ফলাফল পাবেন):",
        placeholder="A futuristic digital Bangladesh city at night, 4k realistic",
    )
    if st.button("✨ ছবি তৈরি করুন", use_container_width=True):
        if not img_prompt.strip():
            st.warning("অনুগ্রহ করে ছবির বর্ণনা লিখুন।")
        else:
            with st.spinner("ছবি তৈরি হচ্ছে..."):
                try:
                    safe_prompt = urllib.parse.quote(img_prompt.strip())
                    img_url = f"https://image.pollinations.ai/prompt/{safe_prompt}?width=1024&height=1024&seed=42&nologo=true"
                    res = requests.get(img_url, timeout=60)
                    if res.status_code == 200:
                        st.image(res.content, caption=img_prompt, width="stretch")
                        st.download_button(
                            "⬇️ ছবি ডাউনলোড করুন",
                            data=res.content,
                            file_name="atalent_ai.png",
                            mime="image/png",
                        )
                    else:
                        st.warning("ছবি তৈরি হয়নি। আবার চেষ্টা করুন।")
                except Exception as e:
                    st.error(f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}")
