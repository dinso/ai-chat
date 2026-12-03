from typing import Any

import streamlit as st

from app.ui.api_client import APIClient, APIError


def _save_login(response: dict[str, Any]) -> None:
    st.session_state["access_token"] = response["access_token"]
    st.session_state["account"] = response["user"]
    st.session_state["manage_account"] = False


def render_auth(api: APIClient) -> None:
    st.title("Welcome to AI Chat")
    login_tab, register_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            try:
                response = api.request(
                    "POST",
                    "/api/auth/login",
                    payload={"email": email, "password": password},
                )
                if response is not None:
                    _save_login(response)
                    st.rerun()
            except APIError as exc:
                st.error(str(exc))

    with register_tab:
        with st.form("register_form"):
            first_name = st.text_input("First name", key="register_first_name")
            last_name = st.text_input("Last name", key="register_last_name")
            email = st.text_input("Email", key="register_email")
            password = st.text_input(
                "Password (at least 8 characters)",
                type="password",
                key="register_password",
            )
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            try:
                response = api.request(
                    "POST",
                    "/api/auth/register",
                    payload={
                        "first_name": first_name,
                        "last_name": last_name,
                        "email": email,
                        "password": password,
                    },
                )
                if response is not None:
                    _save_login(response)
                    st.rerun()
            except APIError as exc:
                st.error(str(exc))
