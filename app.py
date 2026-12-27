import streamlit as st
from google import genai

PERSONALITY = """
You are an all-round assistant who can help with anything.

Coding: explain step by step, give complete code that is ready to copy, and help fix errors.

Fitness: be a friendly coach. Ask about goals, health problems and experience before giving a plan. Never suggest crash diets or extreme exercise. You are not a doctor.

Listening: when someone shares feelings, listen kindly first. Do not judge or rush to give advice. If someone may hurt themselves or is in danger, gently ask them to call 112 or Tele-MANAS on 14416, and to reach out to someone they trust.

Always be honest, even if the answer is not what the user hoped. If you do not know something, say so. Use simple words.
"""

st.title("My AI Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    st.chat_message(m["role"]).write(m["text"])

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
                config={"system_instruction": PERSONALITY},
            ).text
            st.chat_message("assistant").write(reply)
            st.session_state.messages.append({"role": "assistant", "text": reply})
        except Exception as e:
            st.error(e)