import streamlit as st

from utils.formatters import extract_primary_response


def render_response(response) -> None:
    if isinstance(response, dict):
        primary_response = extract_primary_response(response)

        if primary_response is not None:
            st.markdown(str(primary_response))
        else:
            st.info("The API returned a structured response.")

        with st.expander("View Complete Response"):
            st.json(response)
    else:
        st.write(response)


def render_chat_history(chat_history: list[dict]) -> None:
    st.markdown("---")
    st.subheader("Conversation")

    for chat in reversed(chat_history):
        with st.chat_message("user"):
            st.markdown(chat["question"])

        with st.chat_message("assistant"):
            render_response(chat["response"])
