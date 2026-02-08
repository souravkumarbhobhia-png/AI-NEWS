import streamlit as st
import requests
import urllib.parse
from groq import Groq
from elevenlabs.client import ElevenLabs
from datetime import datetime

# --- 1. CONFIGURATION (ENTER YOUR KEYS HERE) ---
GROQ_API_KEY = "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"
ELEVENLABS_API_KEY = "c326593c9a8d19effe408569f7dbd94e3287833ac6373963eec51fb01501d3c6"
NEWS_API_KEY = "4a97024c45b14ba397b8aff8e63ab439"

st.set_page_config(page_title="Global AI Radio DJ", layout="wide", page_icon="📻")

def format_date(iso_string):
    try:
        dt = datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
        return dt.strftime("%b %d, %I:%M %p")
    except: return "Recent"

def get_live_news(category):
    url = f"https://newsapi.org/v2/top-headlines?category={category}&language=en&apiKey={NEWS_API_KEY}"
    return requests.get(url).json().get("articles", [])[:3]

# --- 2. SIDEBAR ---
with st.sidebar:
    st.title("📻 Station Control")
    target_lang = st.selectbox("Broadcast Language", ["English", "Spanish", "French", "German", "Hindi"])
    news_cat = st.selectbox("News Category", ["technology", "business", "science", "sports", "health"])
    st.info("The DJ summaries and translates news instantly.")

# --- 3. MAIN INTERFACE ---
st.title("📡 AI Radio One: Live Global Broadcast")

if st.button("🔴 START LIVE BROADCAST"):
    try:
        articles = get_live_news(news_cat)
        if not articles:
            st.warning("No news found. Check your API keys.")
        else:
            headlines = []
            cols = st.columns(len(articles))
            for i, art in enumerate(articles):
                with cols[i]:
                    if art.get("urlToImage"): st.image(art["urlToImage"], use_container_width=True)
                    st.subheader(art.get("title")[:60] + "...")
                    headlines.append(art.get("title"))

            with st.status("🎙️ AI DJ is preparing the script..."):
                client_groq = Groq(api_key=GROQ_API_KEY)
                prompt = f"Summarize into a 30-sec radio script in {target_lang}: {' . '.join(headlines)}. Output ONLY the spoken words."
                completion = client_groq.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="llama-3.1-8b-instant"
                )
                script = completion.choices[0].message.content
                st.write(f"**Script:** {script}")

                client_el = ElevenLabs(api_key=ELEVENLABS_API_KEY)
                audio_iterator = client_el.text_to_speech.convert(
                    text=script, voice_id="JBFqnCBsd6RMkjVDRZzb",
                    model_id="eleven_multilingual_v2"
                )
                audio_bytes = b"".join(list(audio_iterator))
                st.audio(audio_bytes, format="audio/mp3")
                st.download_button("💾 Save Broadcast", data=audio_bytes, file_name="radio.mp3")
    except Exception as e:
        st.error(f"Error: {e}")