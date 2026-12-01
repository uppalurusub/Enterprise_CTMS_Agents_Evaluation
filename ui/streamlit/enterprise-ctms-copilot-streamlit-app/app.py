import requests
import streamlit as st

from api.ctms_api import ask_ctms
from components.request_form import render_request_form
from components.response_view import render_chat_history
from components.sidebar import render_sidebar
from utils.formatters import generate_session


st.set_page_config(
    page_title="Enterprise CTMS Copilot",
    page_icon="🏥",
    layout="wide",
)


def initialize_session_state() -> None:
    if "session_id" not in st.session_state:
        st.session_state.session_id = generate_session()

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def main() -> None:
    initialize_session_state()
    module = render_sidebar()

    st.title("🏥 Enterprise CTMS Copilot")
    st.caption("AI Powered Clinical Trial Management System")

    payload = render_request_form(
        session_id=st.session_state.session_id,
        module=module,
    )

    if payload is not None:
        with st.spinner("Thinking..."):
            try:
                result = ask_ctms(payload)

                st.session_state.chat_history.append(
                    {
                        "question": payload["question"],
                        "response": result,
                    }
                )

            except requests.exceptions.RequestException as ex:
                st.error(f"API Error: {ex}")

            except Exception as ex:
                st.error(str(ex))

    render_chat_history(st.session_state.chat_history)


if __name__ == "__main__":
    main()
