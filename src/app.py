import sys
from pathlib import Path

# Add the main project folder (hr-it-helpdesk-agent) to Python's search path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import io
import re
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from gtts import gTTS

from src.agent import ask_agent

load_dotenv()

# 1. Configure the page layout
st.set_page_config(
    page_title="HR & IT Helpdesk Agent",
    page_icon="🛡️",
    layout="centered",
)

st.title("🛡️ HR & IT Helpdesk AI Agent")
st.caption("Powered by LangGraph, PostgreSQL MCP, ChromaDB RAG & Guardrails")


# 2. Helper: Speech-to-Text using your free Gemini API key
def transcribe_audio(audio_bytes: bytes) -> str:
    """Converts recorded WAV microphone audio into plain text."""
    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            "Transcribe the spoken audio accurately into plain text. Return ONLY the exact words spoken, with no extra commentary.",
            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
        ],
    )
    return response.text.strip()


# 3. Helper: Text-to-Speech using free gTTS
def text_to_speech(text: str) -> bytes:
    """Converts the agent's text response into spoken MP3 audio bytes."""
    # Remove tags and markdown symbols so the voice sounds natural
    spoken_text = re.sub(r"[*#]", "", text)
    spoken_text = spoken_text.strip()

    if not spoken_text:
        spoken_text = "Done."

    tts = gTTS(text=spoken_text, lang="en")
    audio_buffer = io.BytesIO()
    tts.write_to_fp(audio_buffer)
    return audio_buffer.getvalue()


# 4. Initialize chat history in browser memory
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! I'm your HR & IT Helpdesk Assistant. Ask me about company policies, employee leave balances (e.g., E102), assigned laptops, or ask me to create a support ticket—by text or voice!",
            "audio": None,
        }
    ]

if "last_audio_id" not in st.session_state:
    st.session_state.last_audio_id = None


# 5. Render past chat messages on screen
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("audio"):
            st.audio(msg["audio"], format="audio/mp3")


# 6. Voice Input Widget (Sidebar for clean recording)
with st.sidebar:
    st.header("🎙️ Voice Interface")
    st.write("Record a question by voice. The exact same security and PII guardrails apply.")
    audio_recording = st.audio_input("Click the mic to speak")

    st.divider()
    st.markdown("**Try asking:**")
    st.markdown("- *How many leave days does E102 have left?*")
    st.markdown("- *What is the VPN and password policy?*")
    st.markdown("- *Create an IT ticket for E102 because my VPN won't connect.*")
    st.markdown("- *Show me the full profile for E102.*")


# 7. Handle new Voice message
if audio_recording is not None:
    audio_bytes = audio_recording.getvalue()
    audio_hash = hash(audio_bytes)

    # Only process each new recording once
    if audio_hash != st.session_state.last_audio_id:
        st.session_state.last_audio_id = audio_hash

        with st.spinner("Transcribing your voice..."):
            spoken_prompt = transcribe_audio(audio_bytes)

        # Show transcribed user message
        st.session_state.messages.append(
            {"role": "user", "content": f"🎙️ *(Voice)*: {spoken_prompt}", "audio": None}
        )
        with st.chat_message("user"):
            st.markdown(f"🎙️ *(Voice)*: {spoken_prompt}")

        # Run through the EXACT SAME guarded agent pipeline
        with st.chat_message("assistant"):
            with st.spinner("Checking policies, database & guardrails..."):
                reply_text = ask_agent(spoken_prompt)
                reply_audio = text_to_speech(reply_text)

            st.markdown(reply_text)
            st.audio(reply_audio, format="audio/mp3", autoplay=True)

        st.session_state.messages.append(
            {"role": "assistant", "content": reply_text, "audio": reply_audio}
        )


# 8. Handle new Text message
if text_prompt := st.chat_input("Type your HR or IT question here..."):
    st.session_state.messages.append(
        {"role": "user", "content": text_prompt, "audio": None}
    )
    with st.chat_message("user"):
        st.markdown(text_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply_text = ask_agent(text_prompt)
        st.markdown(reply_text)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply_text, "audio": None}
    )