import streamlit as st
import requests
import base64
import io
import hashlib
from io import BytesIO
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

st.set_page_config(page_title="A Talent AI Bangladesh", page_icon="✨", layout="centered")

# --- ১ নম্বর ডিজাইন - বেগুনি, মোটা, পরিষ্কার ---
st.markdown("""
<style>
header, footer { visibility: hidden; }
.stApp { background: linear-gradient(180deg, #F5F0FF 0%, #FFFFFF 100%); }
.block-container { max-width: 850px; padding-top: 1rem; padding-bottom: 2rem; }
h1 { text-align: center; color: #4A00E0 !important; font-size: 38px !important; font-weight: 800 !important; }
.stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
.stTabs [data-baseweb="tab"] { background: white; border-radius: 25px; padding: 12px 24px; border: 2px solid #D9CFFF; font-weight: 700; color: #4A00E0; }
.stTabs [aria-selected="true"] { background: #6C2BFF !important; color: white !important; }
.stChatMessage { border-radius: 20px; padding: 14px; box-shadow: 0 2px 12px rgba(108,43,255,0.08); border: 1px solid #EDE8FF; }
.stChatMessage[data-testid="stChatMessage"] p { font-size: 16px; line-height: 1.6; }
.stButton > button { border-radius: 20px; border: 2px solid #D9CFFF; background: white; color: #4A00E0; font-weight: 700; padding: 10px; }
.stTextInput input { border-radius: 25px !important; border: 2px solid #D9CFFF !important; padding: 12px 16px !important; }
</style>
""", unsafe_allow_html=True)

SYSTEM_PROMPT = """তোমার নাম A Talent AI Bangladesh। তুমি একজন Advanced Professional AI Assistant। তোমার প্রধান ভাষা বাংলা। তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।
নিয়ম: ১. সবসময় ভদ্রভাবে আপনি বলে কথা বলবে। ২. সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে। ৩. অপ্রয়োজনীয় বড় উত্তর দেবে না। ৪. ভুল তথ্য বানাবে না। ৫. কখনো নিজেকে ChatGPT বলবে না। ব্যবহারকারীর ভাষা অনুযায়ী উত্তর দেবে।"""

if "messages" not in st.session_state:
    st.session_state.messages = []
if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None

st.title("✨ A Talent AI")
st.markdown("<p style='text-align:center; color:#6C2BFF; font-weight:700; font-size:18px; margin-top:-18px'>Bangladesh</p>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#666; margin-top:-10px'>আপনার স্মার্ট বাংলা AI Assistant</p>", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Settings")
    voice_enabled = st.checkbox("🔊 ভয়েসে উত্তর শুনতে চাই", value=True)
    if st.button("🗑️ নতুন কথোপকথন"):
        st.session_state.messages = []
        st.session_state.audio_hash = None
        st.rerun()

def generate_voice(text):
    try:
        ek = st.secrets["ELEVENLABS_API_KEY"].strip()
        url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
        headers = {"xi-api-key": ek, "Content-Type": "application/json"}
        data = {"text": text, "model_id": "eleven_multilingual_v2"}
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

def ask_ai(question, image=None, audio=None):
    key = st.secrets["GEMINI_API_KEY"].strip()
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + key
    parts = [{"text": SYSTEM_PROMPT}]
    if image:
        image_bytes = image.getvalue()
        image_base64 = base64.b64encode(image_bytes).decode()
        parts.append({"inline_data": {"mime_type": image.type, "data": image_base64}})
    if audio:
        audio_bytes = audio["bytes"]
        audio_base64 = base64.b64encode(audio_bytes).decode()
        parts.append({"inline_data": {"mime_type": audio.get("mime_type", "audio/wav"), "data": audio_base64}})
    if question:
        parts.append({"text": "ব্যবহারকারীর প্রশ্ন: " + question})
    elif image:
        parts.append({"text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"})
    elif audio:
        parts.append({"text": "অডিওটি শুনে ব্যবহারকারীর প্রশ্নের উত্তর দিন।"})
    contents = []
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    contents.append({"role": "user", "parts": parts})
    response = requests.post(url, json={"contents": contents}, timeout=60)
    response.raise_for_status()
    result = response.json()
    answer_parts = result["candidates"][0]["content"]["parts"]
    answer = "".join(p.get("text", "") for p in answer_parts)
    if not answer:
        raise Exception("Empty")
    return answer

tab_chat, tab_image = st.tabs(["💬 চ্যাট করুন", "🎨 ছবি তৈরি করুন"])

with tab_chat:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/mpeg")

    st.markdown("---")
    col1, col2, col3, col4 = st.columns([1, 5, 1, 1])
    with col1:
        with st.popover("➕"):
            image_file = st.file_uploader("ছবি নির্বাচন করুন", type=["jpg", "jpeg", "png"], key="chat_image")
    with col2:
        question = st.text_input("Message", placeholder="A Talent AI-কে মেসেজ করুন...", label_visibility="collapsed", key="user_message")
    with col3:
        audio_data = mic_recorder(start_prompt="🎤", stop_prompt="⏹️", key="talent_voice", format="wav")
    with col4:
        send_button = st.button("⬆️")

    new_audio = None
    if audio_data:
        current_hash = hashlib.sha256(audio_data["bytes"]).hexdigest()
        if current_hash != st.session_state.audio_hash:
            new_audio = audio_data
            st.session_state.audio_hash = current_hash

    if send_button or new_audio:
        if not question.strip() and not image_file and not new_audio:
            st.warning("অনুগ্রহ করে একটি মেসেজ লিখুন।")
        else:
            user_text = question.strip()
            display_text = user_text if user_text else "ছবি অথবা ভয়েস পাঠিয়েছেন।"
            st.session_state.messages.append({"role": "user", "content": display_text})
            with st.chat_message("assistant"):
                with st.spinner("A Talent AI ভাবছে..."):
                    try:
                        answer = ask_ai(user_text, image_file, new_audio)
                        st.markdown(answer)
                        audio_output = None
                        if voice_enabled:
                            audio_output = generate_voice(answer)
                            if audio_output:
                                st.audio(audio_output, format="audio/mpeg")
                        st.session_state.messages.append({"role": "assistant", "content": answer, "audio": audio_output})
                    except Exception as e:
                        error_text = "দুঃখিত! এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। অনুগ্রহ করে কিছুক্ষণ পর আবার চেষ্টা করুন।"
                        st.markdown(error_text)
                        st.session_state.messages.append({"role": "assistant", "content": error_text})
            st.rerun()

with tab_image:
    st.markdown("### 🎨 ছবি তৈরি করুন")
    st.caption("আপনার কল্পনাকে ছবিতে রূপ দিন")
    image_prompt = st.text_area("কী ধরনের ছবি তৈরি করতে চান লিখুন:", placeholder="একটি বাস্তব মানুষের মতো সুন্দর ছবি তৈরি করো...")
    if st.button("🖼️ ছবি তৈরি করুন", use_container_width=True):
        if not image_prompt.strip():
            st.warning("আগে ছবির বর্ণনা লিখুন।")
        else:
            try:
                image_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-image:generateContent?key=" + st.secrets["GEMINI_API_KEY"]
                image_response = requests.post(image_url, json={"contents": [{"parts": [{"text": "Generate a realistic high-quality image: " + image_prompt}]}], "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}, timeout=180)
                image_response.raise_for_status()
                image_result = image_response.json()
                image_found = False
                for part in image_result["candidates"][0]["content"]["parts"]:
                    if "inlineData" in part:
                        image_bytes = base64.b64decode(part["inlineData"]["data"])
                        st.image(BytesIO(image_bytes), caption="আপনার তৈরি ছবি")
                        st.download_button("📥 ছবি ডাউনলোড করুন", data=image_bytes, file_name="a_talent_ai_image.png", mime="image/png")
                        image_found = True
                if not image_found:
                    st.warning("ছবি তৈরি হয়নি। আবার চেষ্টা করুন।")
            except Exception as e:
                st.error(f"ছবি তৈরি করতে সমস্যা হয়েছে: {e}")

st.markdown("<p style='text-align:center; font-size:12px; color:#888; margin-top:20px'>Made with ❤️ in Bangladesh | by Md Alauddin</p>", unsafe_allow_html=True)