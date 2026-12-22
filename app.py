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
    div[data-testid="stChatMessage"] { background-color: transparent; border-radius: 16px; padding: 12px 16px; margin-bottom: 10px; color: #ececec !important; }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] span, div[data-testid="stChatMessage"] div { color: #ececec !important; }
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

SYSTEM_PROMPT = "তোমার নাম A Talent AI। তুমি একজন Advanced Professional AI Assistant। তোমাকে তৈরি করেছে Asma Akter, বয়স ২০ বছর, একজন বাংলাদেশী পরিশ্রমী তরুণী ও শিক্ষার্থী। তোমার প্রধান ভাষা বাংলা। সবসময় ভদ্রভাবে 'আপনি' বলে সম্বোধন করবে, সঠিক উত্তর দেবে এবং কখনো নিজেকে ChatGPT বলবে না।"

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
            url = base64.b64decode("aHR0cHM6Ly9hcGkuZWxldmVubGFicy5pby92MS90ZXh0LXRvLXNwZWVjaC8yMW0wMFRjbTRUbHZEcThpa1dBTQ==").decode()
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
    url = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRhL21vZGVscy9nZW1pbmktMy41LWZsYXNoLWxpdGU6Z2VuZXJhdGVDb250ZW50P2tleT0=").decode() + key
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
    return "".join(p.get("text", "") for p in result["candidates"][0]["content"]["parts"])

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
                    st.markdown(f"<div style='color:#ff6b6b; background:#2f1f1f; padding:12px; border-radius:10px;'>দুঃখিত, একটি সমস্যা হয়েছে: {e}</div>", unsafe_allow_html=True)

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
                    img_url = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRhL21vZGVscy9pbWFnZW4tMy4wLWdlbmVyYXRlLTAwMjpwcmVkaWN0P2tleT0=").decode() + key
                    payload = {"instances": [{"prompt": img_prompt}], "parameters": {"sampleCount": 1}}
                    res = requests.post(img_url, json=payload, timeout=60)
                    res_data = res.json()
                    if "predictions" in res_data and len(res_data["predictions"]) > 0:
                        b64_img = res_data["predictions"][0].get("bytesBase64Encoded")
                        if b64_img:
                            img_bytes = base64.b64decode(b64_img)
                            st.image(img_bytes, caption=img_prompt, use_container_width=True)
                            st.download_button("⬇️ ছবি ডাউনলোড করুন", data=img_bytes, file_name="atalent_ai.png", mime="image/png")
                    else:
                        st.warning("ছবি তৈরি হয়নি। অন্য প্রম্পট দিয়ে চেষ্টা করুন।")
                except Exception as e:
                    st.markdown(f"<div style='color:#ff6b6b; background:#2f1f1f; padding:12px; border-radius:10px;'>ছবি তৈরি করতে সমস্যা হয়েছে: {e}</div>", unsafe_allow_html=True)
