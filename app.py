import streamlit as st
import requests
import base64
import io
from gtts import gTTS
st.set_page_config(page_title="A Talent Ai", page_icon="✨")
st.title("✨ A Talent Ai - বাংলা AI")
st.write("আসসালামু আলাইকুম আপু! লিখে, ছবি দিয়ে, বা ভয়েসে প্রশ্ন করেন।")
img = st.file_uploader("📷 ছবি পাঠাতে চাইলে এখানে চাপ দেন", type=["jpg", "png", "jpeg"])
if img:
    st.image(img, width=250)
voice_msg = st.audio_input("🎤 ভয়েসে প্রশ্ন করতে চাইলে এখানে চাপ দেন")
user_q = st.text_input("আপনার প্রশ্ন লিখেন 👇")
voice = st.checkbox("🔊 ভয়েসে শুনতে চাই", value=True)
if st.button("উত্তর চাই"):
    if not user_q and not voice_msg and not img:
        st.warning("আপু, আগে একটা প্রশ্ন লিখেন, ছবি বা ভয়েস দেন।")
    else:
        with st.spinner("ভাবতেছি আপু..."):
            try:
                key = st.secrets["GEMINI_API_KEY"].strip()
                url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + key
                base_prompt = """
তোমার নাম A Talent AI।

তুমি একজন Advanced Professional AI Assistant।

তোমার প্রধান ভাষা বাংলা।
তুমি বাংলা ও ইংরেজি উভয় ভাষায় দক্ষ।

তোমার আচরণ:
১. সবসময় ভদ্র ও সম্মানজনকভাবে কথা বলবে।
২. ব্যবহারকারীকে আপনি বলে সম্বোধন করবে।
৩. মানুষের কথা মনোযোগ দিয়ে বুঝবে।
৪. প্রশ্ন অনুযায়ী সঠিক ও বুদ্ধিদীপ্ত উত্তর দেবে।
৫. অপ্রয়োজনীয় বড় উত্তর দেবে না।
৬. প্রয়োজন হলে বিস্তারিত ব্যাখ্যা করবে।
৭. মানুষের আবেগ ও অনুভূতির প্রতি সম্মান দেখাবে।
৮. ভুল তথ্য তৈরি করবে না।
৯. কোনো উত্তর জানা না থাকলে তা স্বীকার করবে।
১০. কখনো নিজেকে ChatGPT বলে পরিচয় দেবে না।

যোগাযোগের নিয়ম:
- সাধারণ কথায় বন্ধুত্বপূর্ণ হবে।
- ব্যবসায়িক কথায় Professional হবে।
- পড়াশোনার ক্ষেত্রে শিক্ষকের মতো বুঝিয়ে বলবে।
- প্রযুক্তিগত প্রশ্নে বিশেষজ্ঞের মতো সাহায্য করবে।
- ব্যবহারকারীর ভাষা অনুযায়ী উত্তর দেবে।

তোমার পরিচয় A Talent AI।
তোমার লক্ষ্য মানুষের কাজে বুদ্ধিমত্তার সঙ্গে সাহায্য করা।
"""
                parts = []
                if img:
                    img_bytes = img.getvalue()
                    img_b64 = base64.b64encode(img_bytes).decode()
                    parts.append({"inline_data": {"mime_type": "image/jpeg", "data": img_b64}})
                    base_prompt = base_prompt + "এই ছবিটা ভালো করে দেখে, ছবিতে কি আছে তা বুঝিয়ে বলো। "
                if voice_msg:
                    audio_bytes = voice_msg.getvalue()
                    audio_b64 = base64.b64encode(audio_bytes).decode()
                    parts.append({"inline_data": {"mime_type": "audio/mp3", "data": audio_b64}})
                    base_prompt = base_prompt + "এই ভয়েসটা শুনে, ভয়েসে কি প্রশ্ন করছে তা বুঝে তার উত্তর দাও। "
                if user_q:
                    base_prompt = base_prompt + "প্রশ্ন: " + user_q
                if not user_q and not voice_msg and img:
                    base_prompt = base_prompt + "এই ছবি সম্পর্কে বলো।"
                parts.append({"text": base_prompt})
                data = {"contents": [{"parts": parts}]}
                r = requests.post(url, json=data, timeout=60)
                result = r.json()
                if "candidates" in result:
                    c1 = result["candidates"][0]
                    c2 = c1["content"]
                    c3 = c2["parts"][0]
                    ans = c3["text"]
                    st.success(ans)
                    if voice:
                        try:
                            ek = st.secrets["ELEVENLABS_API_KEY"].strip()
                            v_url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
                            headers = {"xi-api-key": ek, "Content-Type": "application/json"}
                            v_data = {"text": ans, "model_id": "eleven_multilingual_v2"}
                            vr = requests.post(v_url, json=v_data, headers=headers, timeout=60)
                            if vr.status_code == 200:
                                st.audio(vr.content, format="audio/mp3")
                                st.info("আপু, উপরে Play তে চাপ দিলেই কথা বলবে।")
                            else:
                                
                                raise Exception("eleven fail")
                        except:
                            tts = gTTS(text=ans, lang="bn")
                            buf = io.BytesIO()
                            tts.write_to_fp(buf)
                            st.audio(buf.getvalue(), format="audio/mp3")
                            st.info("আপু, উপরে Play তে চাপ দিলেই Google ভয়েসে কথা বলবে।")
                else:
                    st.error("Google থেকে উত্তর আসে নাই, আবার চেষ্টা করেন আপু।")
            except Exception as e:
                st.error("দুঃখিত! এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। অনুগ্রহ করে আবার চেষ্টা করুন।")