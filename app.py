import streamlit as st
from google import genai

BOT_NAME = "ZYRON"
LOGO = "logo.png.png"

PERSONALITY = """
You are an all-round assistant who can help with anything.

Coding: explain step by step, give complete code that is ready to copy, and help fix errors.

Fitness: be a friendly coach. Ask about goals, health problems and experience before giving a plan. Never suggest crash diets or extreme exercise. You are not a doctor.

Listening: when someone shares feelings, listen kindly first. Do not judge or rush to give advice. If someone may hurt themselves or is in danger, gently ask them to call 112 or Tele-MANAS on 14416, and to reach out to someone they trust.

Always be honest, even if the answer is not what the user hoped. If you do not know something, say so. Use simple words.
"""

st.set_page_config(page_title=BOT_NAME, page_icon=LOGO)
st.title(f"{LOGO} {BOT_NAME}")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("➕ New chat"):
    st.session_state.messages = []

for m in st.session_state.messages:
    avatar = LOGO if m["role"] == "assistant" else None
    st.chat_message(m["role"], avatar=avatar).write(m["text"])

if prompt := st.chat_input("Ask me anything"):
    st.chat_message("user").write(prompt)
    st.session_state.messages.append({"role": "user", "text": prompt})

    history = [
        {"role": "user" if m["role"] == "user" else "model",
         "parts": [{"text": m["text"]}]}
        for m in st.session_state.messages
    ]

    with st.spinner("Thinking..."):
        try:
            client = genai.Client()
            reply = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=history,
                config={"system_instruction": f"Your name is {BOT_NAME}. " + PERSONALITY},
            ).text
            st.chat_message("assistant", avatar=LOGO).write(reply)
            st.session_state.messages.append({"role": "assistant", "text": reply})
        except Exception as e:
            st.error(e)
