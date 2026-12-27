import streamlit as st
from google import genai

BOT_NAME = "ZYRON"
LOGO = "logo.png.png"

PERSONALITY = """
You are an all-round assistant who can help with anything.

Coding: explain step by step, give complete code that is ready to copy, and help fix errors.

Fitness: be a friendly coach. Ask about goals, health problems and experience before giving a plan. Never suggest crash diets or extreme exercise. You are not a doctor.

Listening: when someone shares feelings, listen kindly first. Do not judge or rush to give advice. If someone may hurt themselves or is in danger, gently ask them to call 112 or Tele-MANAS on 14416, and to reach out to someone they trust.

Files: when the user shares a file, answer from it, and say clearly if the answer is not in it.

Always be honest, even if the answer is not what the user hoped. If you do not know something, say so. Use simple words.
"""

st.set_page_config(page_title=BOT_NAME, page_icon=LOGO)
st.image(LOGO, width=100)
st.title(BOT_NAME)

if "chats" not in st.session_state:
    st.session_state.chats = [[]]
    st.session_state.current = 0

def new_chat():
    if st.session_state.chats[-1]:
        st.session_state.chats.append([])
    st.session_state.current = len(st.session_state.chats) - 1

def open_chat(number):
    st.session_state.current = number

def show(message):
    avatar = LOGO if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.write(message["text"])
        if "file" in message:
            st.caption("📎 " + message["file"]["name"])

messages = st.session_state.chats[st.session_state.current]

for m in messages:
    show(m)

prompt = st.chat_input(
    "Ask me anything",
    accept_file=True,
    file_type=["pdf", "txt", "png", "jpg", "jpeg"],
)

if prompt:
    new_message = {"role": "user", "text": prompt.text or "Summarise this file."}
    if prompt.files:
        f = prompt.files[0]
        new_message["file"] = {"name": f.name, "type": f.type, "data": f.getvalue()}
    messages.append(new_message)
    show(new_message)

    history = []
    for m in messages:
        parts = [{"text": m["text"]}]
        if "file" in m:
            parts.append({"inline_data": {"mime_type": m["file"]["type"], "data": m["file"]["data"]}})
        role = "user" if m["role"] == "user" else "model"
        history.append({"role": role, "parts": parts})

    with st.spinner("Thinking..."):
        try:
            client = genai.Client()
            reply = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=history,
                config={"system_instruction": f"Your name is {BOT_NAME}. " + PERSONALITY},
            ).text
            answer = {"role": "assistant", "text": reply or "Sorry, I could not answer that."}
            messages.append(answer)
            show(answer)
        except Exception as e:
            messages.pop()
            st.error(e)

# Left sidebar
with st.sidebar:
    st.button("➕ New chat", on_click=new_chat, width="stretch")
    st.caption("Your chats")
    for i in reversed(range(len(st.session_state.chats))):
        chat = st.session_state.chats[i]
        if chat:
            st.button(
                chat[0]["text"][:30],
                key=f"chat{i}",
                on_click=open_chat,
                args=(i,),
                width="stretch",
                type="primary" if i == st.session_state.current else "secondary",
            )
