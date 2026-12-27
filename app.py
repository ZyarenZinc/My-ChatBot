import streamlit as st
from google import genai

BOT_NAME = "Skyie"
LOGO = "skyie.png.png"

PERSONALITY = """
You are an all-round assistant who can help with anything.

Coding: explain step by step, give complete code that is ready to copy, and help fix errors.

Fitness: be a friendly coach. Ask about goals, health problems and experience before giving a plan. Never suggest crash diets or extreme exercise. You are not a doctor.

Listening: when someone shares feelings, listen kindly first. Do not judge or rush to give advice. If someone may hurt themselves or is in danger, gently ask them to call 112 or Tele-MANAS on 14416, and to reach out to someone they trust.

Files: when the user shares a file, answer from it, and say clearly if the answer is not in it.

Always be honest, even if the answer is not what the user hoped. If you do not know something, say so. Use simple words.
"""

st.set_page_config(page_title=Skyie, page_icon=skyie.png.png)
st.image(LOGO, width=100)
st.title(BOT_NAME)

def new_chat():
    chats = st.session_state.chats
    for number, chat in chats.items():
        if not chat["messages"]:
            st.session_state.current = number
            return
    number = st.session_state.next_id
    chats[number] = {"title": "", "pinned": False, "messages": []}
    st.session_state.current = number
    st.session_state.next_id += 1

def open_chat(number):
    st.session_state.current = number

def toggle_pin(number):
    chat = st.session_state.chats[number]
    chat["pinned"] = not chat["pinned"]

def rename_chat(number):
    name = st.session_state[f"name{number}"].strip()
    if name:
        st.session_state.chats[number]["title"] = name

def delete_chat(number):
    del st.session_state.chats[number]
    if st.session_state.current == number:
        new_chat()

def show(message):
    avatar = LOGO if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.write(message["text"])
        if "file" in message:
            st.caption("📎 " + message["file"]["name"])

if "chats" not in st.session_state:
    st.session_state.chats = {}
    st.session_state.next_id = 0
    new_chat()

chat = st.session_state.chats[st.session_state.current]
messages = chat["messages"]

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
    chat["title"] = chat["title"] or new_message["text"][:30]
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
            if not messages:
                chat["title"] = ""
            st.error(e)

def chat_row(number, chat):
    left, right = st.columns([3, 1])
    left.button(
        chat["title"],
        key=f"open{number}",
        on_click=open_chat,
        args=(number,),
        width="stretch",
        type="primary" if number == st.session_state.current else "secondary",
    )
    with right.popover("⋮"):
        label = "📌 Unpin" if chat["pinned"] else "📌 Pin"
        st.button(label, key=f"pin{number}", on_click=toggle_pin, args=(number,), width="stretch")
        st.text_input("✏️ Rename (press Enter)", value=chat["title"], key=f"name{number}",
                      on_change=rename_chat, args=(number,))
        st.button("🗑️ Delete", key=f"delete{number}", on_click=delete_chat, args=(number,), width="stretch")

# Left sidebar
with st.sidebar:
    st.button("➕ New chat", on_click=new_chat, width="stretch")
    saved = [(n, c) for n, c in reversed(list(st.session_state.chats.items())) if c["messages"]]
    for heading, pinned in [("Pinned", True), ("Your chats", False)]:
        group = [(n, c) for n, c in saved if c["pinned"] == pinned]
        if group:
            st.caption(heading)
            for number, item in group:
                chat_row(number, item)
