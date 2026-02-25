import os
import streamlit as st
from google import genai
from dotenv import load_dotenv

# ---------------- LOAD ENV ----------------
load_dotenv()
api_key = st.secrets["GEMINI_API_KEY"]
if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found in .env file")
    st.stop()

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Finance Gemini Chatbot",
    page_icon="💰",
    layout="centered"
)

# ---------------- CLEAN CHATGPT STYLE UI ----------------
st.markdown("""
<style>

/* Remove default padding */
.block-container {
    padding-top: 2rem;
    padding-bottom: 1rem;
    max-width: 800px;
}

/* Chat bubbles */
.user-msg {
    background-color: black;
    padding: 10px 14px;
    border-radius: 12px;
    margin: 8px 0;
    display: inline-block;
    max-width: 75%;
    float: right;
    clear: both;
}

.bot-msg {
    background-color: black;
    padding: 10px 14px;
    border-radius: 12px;
    margin: 8px 0;
    display: inline-block;
    max-width: 75%;
    float: left;
    clear: both;
}

/* Header */
.header {
    text-align: center;
    font-size: 26px;
    font-weight: bold;
    margin-bottom: 5px;
}

.subtext {
    text-align: center;
    font-size: 13px;
    color: gray;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("<div class='header'>💰 Finance Gemini Chatbot</div>", unsafe_allow_html=True)
st.markdown("<div class='subtext'>GST | TDS | Accounting | FP&A</div>", unsafe_allow_html=True)

# ---------------- GEMINI CLIENT ----------------
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key)

client = st.session_state.client

# ---------------- SYSTEM PROMPT ----------------
system_prompt = """
You are a finance-domain AI assistant.

You are allowed to:
- Respond to greetings
- Ask and remember the user's name
- Answer ONLY finance-related questions:
  - Accounting (Assets, Liabilities, P&L, Balance Sheet)
  - GST, TDS, TCS
  - FP&A, budgeting, forecasting
  - Audit and financial controls
  - Financial ratios
  - SAP finance basics

Rules:
- If the user asks a NON-finance question (except greetings/name), reply EXACTLY:
"I'm designed to answer only finance-related questions. Please ask something related to finance, accounting, or taxation."

Safety:
- Do not give final financial/legal advice
- Keep answers structured and clear
"""

# ---------------- CHAT SESSION ----------------
if "chat_session" not in st.session_state:
    st.session_state.chat_session = client.chats.create(
        model="gemini-2.5-flash",
        config={"system_instruction": system_prompt}
    )

# ---------------- MEMORY ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "user_name" not in st.session_state:
    st.session_state.user_name = None

# ---------------- DISPLAY CHAT ----------------
for role, text in st.session_state.messages:
    if role == "user":
        st.markdown(f"<div class='user-msg'>{text}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-msg'>{text}</div>", unsafe_allow_html=True)

# ---------------- INPUT ----------------
user_input = st.chat_input("💬 Ask about GST, TDS, Accounting...")

if user_input:
    st.session_state.messages.append(("user", user_input))

    # Capture name properly
    if st.session_state.user_name is None and "my name is" in user_input.lower():
        name = user_input.lower().replace("my name is", "").strip()
        st.session_state.user_name = name.capitalize()

    chat = st.session_state.chat_session

    with st.spinner("📊 Thinking..."):
        response = chat.send_message(user_input)
        bot_reply = response.text.strip()

    # Personalization
    if st.session_state.user_name:
        bot_reply = bot_reply.replace("Hello", f"Hello {st.session_state.user_name}")

    st.session_state.messages.append(("bot", bot_reply))

    st.rerun()