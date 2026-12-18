import streamlit as st

st.set_page_config(page_title="A Talent AI Bangladesh", page_icon="✨", layout="centered")

# --- বেগুনি পরিষ্কার ডিজাইন ---
st.markdown("""
<style>
.stApp { background: #F5F0FF; }
h1 { color: #4A00E0 !important; font-size: 32px !important; text-align: center; }
.user-msg { background: #6C2BFF; color: white; padding: 12px 16px; border-radius: 18px 18px 4px 18px; margin: 8px 0 8px 40px; text-align: right; }
.ai-msg { background: white; color: #222; padding: 14px 16px; border-radius: 18px 18px 18px 4px; margin: 8px 40px 8px 0; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
.stButton button { border-radius: 20px; border: 1px solid #D9CFFF; background: white; color: #4A00E0; }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "ai", "text": "আসসালামু আলাইকুম! 👋\nআমি আপনার AI সহকারী।\nআমি কিভাবে আপনাকে আজ সাহায্য করতে পারি?"}]

st.markdown("<h1>✨ A Talent AI<br><span style='font-size:18px'>Bangladesh</span></h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#666'>আপনার স্মার্ট বাংলা AI Assistant</p>", unsafe_allow_html=True)

# --- পুরান চ্যাট দেখানো ---
for m in st.session_state.messages:
    if m["role"] == "user":
        st.markdown(f"<div class='user-msg'>{m['text']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='ai-msg'>{m['text']}</div>", unsafe_allow_html=True)

# --- দ্রুত বাটন ---
c1, c2, c3, c4 = st.columns(4)
if c1.button("💡 আইডিয়া দাও"): st.session_state.messages.append({"role":"user","text":"আমাকে একটা ভালো আইডিয়া দাও"})
if c2.button("📝 লেখা লিখো"): st.session_state.messages.append({"role":"user","text":"আমার জন্য একটা সুন্দর লেখা লিখে দাও"})
if c3.button("🖼️ ছবি বানাও"): st.session_state.messages.append({"role":"user","text":"আমার জন্য একটা সুন্দর ছবি তৈরি করে দাও"})
if c4.button("📚 পড়াশোনা"): st.session_state.messages.append({"role":"user","text":"আমাকে পড়াশোনায় সাহায্য করো"})
st.divider()

# --- নিচে লেখার বক্স ---
user_input = st.chat_input("আপনার প্রশ্ন লিখুন...")
if user_input:
    st.session_state.messages.append({"role": "user", "text": user_input})
    st.session_state.messages.append({"role": "ai", "text": f"খুব সুন্দর প্রশ্ন! আপনি বলছেন: '{user_input}'\n\nআমি আপনার জন্য এই বিষয়ে সাহায্য করছি... আপনি আর কি জানতে চান?"})
    st.rerun()

st.markdown("<p style='text-align:center; font-size:12px; color:#888'>Made with ❤️ in Bangladesh | by Md Alauddin</p>", unsafe_allow_html=True)