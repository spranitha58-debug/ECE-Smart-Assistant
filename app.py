import streamlit as st
from google import genai

st.set_page_config(
    page_title="ECE Smart Assistant",
    page_icon="🤖"
)

st.title("ECE Smart Assistant 🤖")
st.write("Your Engineering Learning Companion")

SYSTEM_PROMPT = """
You are an educational assistant specializing in
Electronics and Communication Engineering.

Explain Embedded Systems, VLSI, Electronics,
Python and AI in simple, accurate language.

Use examples when helpful.
Explain concepts step by step.
"""

MODEL_NAME = "gemini-3.5-flash-lite"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "processing" not in st.session_state:
    st.session_state.processing = False

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

prompt = st.chat_input("Ask an engineering question...")

if prompt and not st.session_state.processing:
    st.session_state.processing = True

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    try:
        api_key = st.secrets["GEMINI_API_KEY"]
        client = genai.Client(api_key=api_key)

        contents = []

        for msg in st.session_state.messages:
            role = "user" if msg["role"] == "user" else "model"

            contents.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })

        with st.chat_message("assistant"):
            with st.spinner("AI is thinking..."):
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=contents,
                    config={
                        "system_instruction": SYSTEM_PROMPT
                    }
                )

                answer = response.text or "No response received."
                st.write(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except KeyError:
        st.error("Gemini API key is missing. Check Streamlit Secrets.")

    except Exception as e:
        st.error(f"Gemini API error: {e}")

    finally:
        st.session_state.processing = False