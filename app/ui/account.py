from typing import Any

import streamlit as st

from app.ui.api_client import APIClient, APIError


def render_account(api: APIClient, user: dict[str, Any], token: str) -> None:
    st.title("Manage account")
    with st.form("account_form"):
        first_name = st.text_input("First name", value=user.get("first_name") or "")
        last_name = st.text_input("Last name", value=user.get("last_name") or "")
        email = st.text_input("Email", value=user.get("email") or "")
        password = st.text_input(
            "New password (leave blank to keep current)",
            type="password",
        )
        submitted = st.form_submit_button("Save changes", type="primary")

    if submitted:
        payload: dict[str, Any] = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
        }
        if password:
            payload["password"] = password
        try:
            updated_user = api.request(
                "PATCH",
                "/api/users/me",
                token=token,
                payload=payload,
            )
            if updated_user is not None:
                st.session_state["account"] = updated_user
                st.success("Account updated.")
                st.rerun()
        except APIError as exc:
            st.error(str(exc))

    st.divider()
    st.subheader("Delete account")
    confirmed = st.checkbox(
        "I understand this permanently deletes my account and its data."
    )
    if st.button("Delete account", type="secondary", disabled=not confirmed):
        try:
            api.request("DELETE", "/api/users/me", token=token)
            st.session_state.clear()
            st.rerun()
        except APIError as exc:
            st.error(str(exc))
