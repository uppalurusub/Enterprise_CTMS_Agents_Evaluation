import streamlit as st


def render_request_form(session_id: str, module: str) -> dict | None:
    col1, col2 = st.columns(2)

    with col1:
        user_id = st.text_input("User ID", value="admin")

    with col2:
        st.text_input("Session ID", value=session_id, disabled=True)

    question = st.text_area(
        "Ask your question",
        height=170,
        placeholder="Example: Show trial budget for Oncology Phase III study.",
    )

    if not st.button("Ask Copilot", use_container_width=True):
        return None

    if not question.strip():
        st.warning("Please enter a question.")
        return None

    return {
        "session_id": session_id,
        "user_id": user_id,
        "module": module,
        "question": question.strip(),
    }
