import os
from typing import Any

import streamlit as st

from app.ui.account import render_account
from app.ui.api_client import APIClient, APIError
from app.ui.auth import render_auth


def _render_sidebar(user: dict[str, Any]) -> None:
    with st.sidebar:
        st.title("AI Chat")
        st.subheader("Conversations")
        st.caption("Your conversations will appear here.")
        st.button("New chat", disabled=True, use_container_width=True)
        st.divider()
        name = " ".join(
            part for part in (user.get("first_name"), user.get("last_name")) if part
        )
        st.caption(name or user.get("email") or "Account")
        if st.button("Manage account", use_container_width=True):
            st.session_state["manage_account"] = True
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.rerun()


def _render_chat() -> None:
    st.title("How can I help?")
    st.caption("Conversation and messaging features are coming in a later step.")
    st.chat_input("Chat is not available yet", disabled=True)


def main() -> None:
    st.set_page_config(page_title="AI Chat", page_icon="💬", layout="wide")
    api = APIClient(os.getenv("API_BASE_URL", "http://localhost:8000"))
    token = st.session_state.get("access_token")
    if not token:
        render_auth(api)
        return

    try:
        user = api.request("GET", "/api/users/me", token=token)
    except APIError as exc:
        if exc.status_code == 401:
            st.session_state.clear()
            st.rerun()
        st.error(str(exc))
        st.stop()
    if user is None:
        st.error("The API returned no account information.")
        st.stop()
    st.session_state["account"] = user

    _render_sidebar(user)
    if st.session_state.get("manage_account"):
        render_account(api, user, token)
    else:
        _render_chat()


if __name__ == "__main__":
    main()
