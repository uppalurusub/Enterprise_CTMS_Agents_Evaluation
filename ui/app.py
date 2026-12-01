import streamlit as st
import requests
import uuid
import json

# ==========================================================
# Configuration
# ==========================================================

CHAT_ENDPOINT = "http://127.0.0.1:8000/api/v1/ctms/copilot"

st.set_page_config(
    page_title="Enterprise CTMS Copilot",
    page_icon="🏥",
    layout="wide"
)

# ==========================================================
# Session State
# ==========================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ==========================================================
# Sidebar
# ==========================================================

st.sidebar.title("Enterprise CTMS Copilot")

module = st.sidebar.selectbox(
    "Select Module",
    [
        "trial_planning",
        "budget_management",
        "monitoring",
        "site_management",
        "patient_recruitment"
    ]
)

st.sidebar.markdown("---")

st.sidebar.info(
"""
### Available Agents

- Trial Planning Agent
- Budget Management Agent
- Monitoring Agent
- Site Management Agent
- Patient Recruitment Agent
- SQL Agent
- RAG Agent
"""
)

# ==========================================================
# Header
# ==========================================================

st.title("🏥 Enterprise CTMS Copilot")

st.caption(
    "AI Powered Clinical Trial Management System"
)

# ==========================================================
# User Information
# ==========================================================

col1, col2 = st.columns(2)

with col1:
    user_id = st.text_input(
        "User ID",
        value="admin"
    )

with col2:
    st.text_input(
        "Session ID",
        value=st.session_state.session_id,
        disabled=True
    )

# ==========================================================
# Question
# ==========================================================

question = st.text_area(
    "Ask your question",
    height=170,
    placeholder="Example: Show trial budget for Oncology Phase III study."
)

# ==========================================================
# Ask Copilot
# ==========================================================

if st.button("Ask Copilot", use_container_width=True):

    if not question.strip():
        st.warning("Please enter a question.")
        st.stop()

    payload = {

        "session_id": st.session_state.session_id,

        "user_id": user_id,

        "module": module,

        "question": question

    }

    with st.spinner("Thinking..."):

        try:

            response = requests.post(
                CHAT_ENDPOINT,
                json=payload,
                timeout=300
            )

            response.raise_for_status()

            result = response.json()

            st.session_state.chat_history.append({

                "question": question,

                "response": result

            })

        except requests.exceptions.RequestException as ex:

            st.error(f"API Error : {ex}")

        except Exception as ex:

            st.error(str(ex))

# ==========================================================
# Chat History
# ==========================================================

st.markdown("---")

st.subheader("Conversation")

for chat in reversed(st.session_state.chat_history):

    with st.chat_message("user"):
        st.markdown(chat["question"])

    with st.chat_message("assistant"):

        response = chat["response"]

        if isinstance(response, dict):

            #
            # Common Response Fields
            #
            if "answer" in response:
                st.markdown(response["answer"])

            elif "response" in response:
                st.markdown(response["response"])

            elif "message" in response:
                st.markdown(response["message"])

            elif "result" in response:
                st.markdown(response["result"])

            #
            # Show remaining JSON
            #
            with st.expander("View Complete Response"):

                st.json(response)

        else:

            st.write(response)