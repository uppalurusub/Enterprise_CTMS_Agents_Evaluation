import streamlit as st


MODULES = [
    "trial_planning",
    "budget_management",
    "monitoring",
    "site_management",
    "patient_recruitment",
]


def render_sidebar() -> str:
    st.sidebar.title("Enterprise CTMS Copilot")

    module = st.sidebar.selectbox(
        "Select Module",
        MODULES,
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

    return module
