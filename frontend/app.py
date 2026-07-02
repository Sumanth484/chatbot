import streamlit as st
import httpx
import os
import json

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="DevOps Log Analyzer", page_icon="💬")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("DevOps Log Analyzer + Assistant")

with st.expander("Backend URL", expanded=False):
    st.write(BACKEND_URL)

mode = st.radio("Select mode", ["Chat", "Log Analyzer"])

if mode == "Chat":
    user_input = st.text_area("Ask the DevOps assistant", height=120)
    uploaded_file = st.file_uploader("Upload a PDF (optional)", type=["pdf"])
    if st.button("Send", key="chat_send") and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        # Prepare payload either as JSON or multipart if file was uploaded
        if uploaded_file is not None:
            # send as multipart/form-data: messages as JSON string and file in files
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            data = {"messages": json.dumps(st.session_state.chat_history)}
            with st.spinner("Contacting LLM with uploaded file..."):
                resp = httpx.post(f"{BACKEND_URL}/chat", data=data, files=files, timeout=240)
        else:
            payload = {"messages": st.session_state.chat_history}
            with st.spinner("Contacting LLM..."):
                resp = httpx.post(f"{BACKEND_URL}/chat", json=payload, timeout=120)
        if resp.status_code == 200:
            answer = resp.json().get("reply", "")
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
        else:
            st.error(f"Error: {resp.status_code} {resp.text}")

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"**User:** {msg['content']}")
        else:
            st.markdown(f"**Assistant:** {msg['content']}")

if mode == "Log Analyzer":
    logs = st.text_area("Paste DevOps logs (systemd, kubernetes, nginx, etc)", height=240)
    context = st.text_input("Environment context (optional)")
    if st.button("Analyze logs", key="log_analyze") and logs.strip():
        payload = {"logs": logs, "context": context}
        with st.spinner("Analyzing logs..."):
            resp = httpx.post(f"{BACKEND_URL}/analyze-logs", json=payload, timeout=160)
        if resp.status_code == 200:
            data = resp.json()
            st.subheader("Summary")
            st.write(data.get("summary", "N/A"))
            st.subheader("Root cause")
            st.write(data.get("root_cause", "N/A"))
            st.subheader("Remediation")
            st.write(data.get("remediation", "N/A"))
            st.subheader("Next steps")
            st.write(data.get("next_steps", "N/A"))
        else:
            st.error(f"Error: {resp.status_code} {resp.text}")
