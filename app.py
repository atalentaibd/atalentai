import streamlit as st
import requests
import base64
import io
import hashlib
from io import BytesIO
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder

st.set_page_config(page_title="A Talent AI Bangladesh", page_icon="✨", layout="centered")

# --- এই ছবির মতো ডিজাইন ---
st.markdown("""
<style>
header, footer { visibility: hidden; }
.stApp { background: #F6F3FF; }
.block-container { max-width: 480px !important; padding: 0 12px 10px 12px !important; }
.header-box { display:flex; align-items:center; justify-content:space-between; background:white; padding:14px 12px; border-radius:0 0 20px 20px; margin:0 -12px 12px -12px; box-shadow:0 2px 10px rgba(0,0,0,0.05); }
.logo { font-size:32px; font-weight:900; color:#1A0A4A; line-height:1; }
.logo span { color:#6C2BFF; }
.logo small { display:block; font-size:13px; color:#6C2BFF; font-weight:700; }
.ai-msg { background:white; padding:14px 16px; border-radius:18px 18px 18px 6px; margin:10px 30px 10px 0; box-shadow:0 3px 12px rgba(0,0,0,0.07); font-size:16px; line-height:1.6; color:#1A0A4A; }
.user-msg { background:#5B21FF; color:white; padding:12px 16px; border-radius:18px 18px 6px 18px; margin:10px 0 10px 40px; text-align:left; font-size:16px; line-height:1.5; }
.img-card { background:white; border-radius:18px; overflow:hidden; box-shadow:0 3px 12px rgba(0,0,0,0.08); margin:8px 30px 10px 0; }
.img-card img { width:100%; }
.img-footer { padding:10px 12px; display:flex; justify-content:space-between; align-items:center; }
.chip { display:inline-block; background:white; border:1px solid #E5DDFF; color:#333; padding:7px 10px; border-radius:20px; font-size:12px; margin:4px 4px 4px 0; }
div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap:6px !important; align-items:center !important; }
div[data-testid="stHorizontalBlock"] > div { min-width:0 !important; }
input { border-radius:25px !important; }
.bottom-nav { display:flex; justify-content:space-around; background:white; padding:10px 0 6px 0; border-radius:18px 18px 0 0; margin:12px -12px -10px -12px; font-size:12px; color:#666; text-align:center; }
.bottom-nav b { color:#5B21FF; display:block; font-size:18px; }
</style>
""", unsafe_allow_html=True)

SYSTEM_PROMPT = """তোমার নাম A Talent AI Bangladesh। তুমি একজন Advanced Professional AI Assistant। প্রধান ভাষা বাংলা। সবসময় আপনি বলে ভদ্রভাবে কথা বলবে। সঠিক, ছোট কিন্তু বুদ্ধিদীপ্ত উত্তর দেবে। ভুল তথ্য বানাবে না। কখনো নিজেকে ChatGPT বলবে না।"""

if "messages" not in st.session_state:
    st.session_state.messages = [{"role":"ai","text":"আসসালামু আলাইকুম! 👋<br>আমি আপনার AI সহকারী।<br><span style='color:#666; font-size:14px'>আমি কিভাবে আপনাকে আজ সাহায্য করতে পারি?</span>"}]
if "audio_hash" not in st.session_state:
    st.session_state.audio_hash = None
if "last_image" not in st.session_state:
    st.session_state.last_image = None

# --- উপরের হেডার - ছবির মতো ---
st.markdown("""
<div class="header-box">
  <div style="display:flex; gap:8px; align-items:center;">
    <div style="font-size:38px;">✨</div>
    <div class="logo">A Talent <span>AI</span><small>Bangladesh ✦</small></div>
  </div>
  <div style="font-size:20px;">🔍 &nbsp; ☰</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Settings")
    voice_enabled = st.checkbox("🔊 ভয়েসে উত্তর শুনতে চাই", value=True)
    if st.button("🗑️ নতুন কথোপকথন"):
        st.session_state.messages = [{"role":"ai","text":"আসসালামু আলাইকুম! 👋<br>আমি আপনার AI সহকারী।"}]
        st.session_state.last_image = None
        st.rerun()

def generate_voice(text):
    try:
        ek = st.secrets["ELEVENLABS_API_KEY"].strip()
        url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
        headers = {"xi-api-key": ek, "Content-Type": "application/json"}
        data = {"text": text, "model_id": "eleven_multilingual_v2"}
        r = requests.post(url, json=data, headers=headers, timeout=60)
        if r.status_code == 200: return r.content
    except Exception: pass
    try:
        tts = gTTS(text=text, lang="bn"); buf = io.BytesIO(); tts.write_to_fp(buf); return buf.getvalue()
    except Exception: return None

def ask_ai(question, image=None, audio=None):
    key = st.secrets["GEMINI_API_KEY"].strip()
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + key
    parts = [{"text": SYSTEM_PROMPT}]
    if image:
        b = base64.b64encode(image.getvalue()).decode()
        parts.append({"inline_data": {"mime_type": image.type, "data": b}})
    if audio:
        b = base64.b64encode(audio["bytes"]).decode()
        parts.append({"inline_data": {"mime_type": audio.get("mime_type","audio/wav"), "data": b}})
    if question: parts.append({"text": "ব্যবহারকারীর প্রশ্ন: " + question})
    elif image: parts.append({"text": "ছবিটি বিশ্লেষণ করে বুঝিয়ে বলুন।"})
    elif audio: parts.append({"text": "অডিওটি শুনে উত্তর দিন।"})
    contents=[]
    for m in st.session_state.messages:
        role="user" if m["role"]=="user" else "model"
        contents.append({"role":role,"parts":[{"text":m.get("text","")}]})
    contents.append({"role":"user","parts":parts})
    r=requests.post(url, json={"contents":contents}, timeout=60); r.raise_for_status()
    res=r.json(); ans="".join(p.get("text","") for p in res["candidates"][0]["content"]["parts"])
    return ans

# --- চ্যাট বাবল - ছবির মতো ---
for m in st.session_state.messages:
    if m["role"]=="user":
        st.markdown(f"<div class='user-msg'>{m['text']} ✓✓</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='ai-msg'>{m['text']}</div>", unsafe_allow_html=True)
        if m.get("audio"):
            st.audio(m["audio"], format="audio/mpeg")

# --- ছবি থাকলে কার্ড আকারে দেখানো - ছবির মতো ---
if st.session_state.last_image:
    st.markdown("<div class='img-card'>", unsafe_allow_html=True)
    st.image(st.session_state.last_image, use_container_width=True)
    st.markdown("<div class='img-footer'><div><b>ঢাকা, বাংলাদেশ</b><br><span style='font-size:12px;color:#888'>আপনার তৈরি ছবি</span></div><div>📥 ⬇️</div></div></div>", unsafe_allow_html=True)
    st.download_button("📥 ছবি ডাউনলোড করুন", data=st.session_state.last_image, file_name="a_talent_ai.png", mime="image/png", use_container_width=True)

# --- দ্রুত বাটন - ছবির মতো ---
st.markdown("<div><span class='chip'>💡 আইডিয়া দাও</span><span class='chip'>📝 লেখা লিখো</span><span class='chip'>🖼️ ছবি বানাও</span><span class='chip'>🎓 পড়াশোনায় সাহায্য করো</span></div>", unsafe_allow_html=True)

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

# --- নিচে এক লাইনে ইনপুট - ছবির মতো: + | লেখা | মাইক | পাঠানো ---
c1, c2, c3, c4 = st.columns([0.7, 4, 0.7, 0.7])
with c1:
    with st.popover("＋"):
        image_file = st.file_uploader("ছবি দিন", type=["jpg","jpeg","png"], key="chat_image")
        img_prompt = st.text_area("ছবির বর্ণনা", placeholder="ঢাকার সুন্দর ছবি বানাও...", key="img_prompt_box")
        make_img = st.button("🖼️ ছবি বানাও", use_container_width=True)
with c2:
    question = st.text_input("msg", placeholder="আপনার প্রশ্ন লিখুন...", label_visibility="collapsed", key="user_message")
with c3:
    audio_data = mic_recorder(start_prompt="🎤", stop_prompt="⏹️", key="talent_voice", format="wav")
with c4:
    send_button = st.button("➤")

# --- ছবি বানানোর বাটন ---
if 'make_img' in locals() and make_img and img_prompt:
    with st.spinner("ছবি বানাচ্ছি..."):
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-image:generateContent?key=" + st.secrets["GEMINI_API_KEY"]
            resp = requests.post(url, json={"contents":[{"parts":[{"text":"Generate a realistic high-quality image: "+img_prompt}]}], "generationConfig":{"responseModalities":["TEXT","IMAGE"]}}, timeout=180)
            resp.raise_for_status(); result = resp.json()
            for part in result["candidates"][0]["content"]["parts"]:
                if "inlineData" in part:
                    b = base64.b64decode(part["inlineData"]["data"])
                    st.session_state.last_image = b
                    st.session_state.messages.append({"role":"ai","text":"অবশ্যই! আপনার জন্য ঢাকার একটি ছবি তৈরি করেছি।"})
                    st.rerun()
        except Exception as e:
            st.error(f"ছবি হয়নি: {e}")

# --- মেসেজ পাঠানো ---
new_audio = None
if audio_data:
    h = hashlib.sha256(audio_data["bytes"]).hexdigest()
    if h != st.session_state.audio_hash:
        new_audio = audio_data; st.session_state.audio_hash = h

if send_button or new_audio:
    user_text = (question or "").strip()
    if not user_text and not image_file and not new_audio:
        st.warning("আগে মেসেজ লিখুন।")
    else:
        display = user_text if user_text else "ছবি / ভয়েস পাঠিয়েছেন।"
        st.session_state.messages.append({"role":"user","text":display})
        with st.spinner("A Talent AI ভাবছে..."):
            try:
                answer = ask_ai(user_text, image_file, new_audio)
                audio_out = None
                if voice_enabled:
                    audio_out = generate_voice(answer)
                st.session_state.messages.append({"role":"assistant","text":answer,"audio":audio_out})
            except Exception:
                st.session_state.messages.append({"role":"assistant","text":"দুঃখিত! এই মুহূর্তে উত্তর দেওয়া যাচ্ছে না। আবার চেষ্টা করুন।"})
        st.rerun()

# --- নিচে নেভিগেশন - ছবির মতো ---
st.markdown("""
<div class="bottom-nav">
  <div><b>🏠</b>হোম</div><div>💬<br>চ্যাট</div><div>⊞<br>টুলস</div><div>👤<br>প্রোফাইল</div>
</div>
""", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;font-size:11px;color:#999'>Made with ❤️ in Bangladesh</p>", unsafe_allow_html=True)