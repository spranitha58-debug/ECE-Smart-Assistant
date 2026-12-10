import streamlit as st
import requests

st.set_page_config(
    page_title="ECE Smart Assistant",
    page_icon="🤖"
)

st.title("ECE Smart Assistant 🤖")
st.write("Your Engineering Learning Companion")

# Ollama configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:1.5b"

# System instructions
SYSTEM_PROMPT = """
You are an educational assistant specializing in
Electronics and Communication Engineering.

Explain Embedded Systems, VLSI, Electronics,
Python and AI in simple, accurate language.

Use examples when helpful.
Explain concepts step by step.
"""

# Store chat messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Clear chat option
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Prevent overlapping AI requests
if "processing" not in st.session_state:
    st.session_state.processing = False

# Get user question
prompt = st.chat_input("Ask an engineering question...")

if prompt and not st.session_state.processing:
    st.session_state.processing = True

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    # Prepare conversation history
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ] + st.session_state.messages

    try:
        with st.chat_message("assistant"):
            with st.spinner("AI is thinking..."):

                response = requests.post(
                    OLLAMA_URL,
                    json={
                        "model": MODEL_NAME,
                        "messages": messages,
                        "stream": False
                    },
                    timeout=180
                )

                response.raise_for_status()

                data = response.json()
                answer = data["message"]["content"]

            st.write(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to Ollama. "
            "Please open Ollama and try again."
        )

    except requests.exceptions.Timeout:
        st.error(
            "The AI is taking too long to respond. "
            "Please try again."
        )

    except Exception as e:
        st.error(f"Error: {e}")
    finally:
        st.session_state.processing = False
