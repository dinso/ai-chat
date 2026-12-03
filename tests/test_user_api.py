import os
import unittest
from collections.abc import Generator
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth.routes import auth_router
from app.db.models import Base
from app.db.session import get_db
from app.users.routes import users_router


class UserAPITest(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        @event.listens_for(self.engine, "connect")
        def enable_foreign_keys(connection, _record) -> None:
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        Base.metadata.create_all(self.engine)
        self.app = FastAPI()
        self.app.include_router(auth_router)
        self.app.include_router(users_router)

        def override_get_db() -> Generator[Session, None, None]:
            with Session(self.engine, expire_on_commit=False) as session:
                yield session

        self.app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(self.app)
        self.secret = patch.dict(os.environ, {"JWT_SECRET_KEY": "test-secret-key"})
        self.secret.start()
        self.addCleanup(self.secret.stop)
        self.addCleanup(self.engine.dispose)

    def test_registration_login_account_update_and_delete(self) -> None:
        registration = self.client.post(
            "/api/auth/register",
            json={
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "  Ada@example.com ",
                "password": "correct horse battery",
            },
        )
        self.assertEqual(registration.status_code, 201)
        created = registration.json()
        self.assertEqual(created["user"]["email"], "ada@example.com")
        token = created["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        profile = self.client.get("/api/users/me", headers=headers)
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.json()["first_name"], "Ada")
        self.assertNotIn("password_hash", profile.json())

        login = self.client.post(
            "/api/auth/login",
            json={"email": "ADA@example.com", "password": "correct horse battery"},
        )
        self.assertEqual(login.status_code, 200)

        updated = self.client.patch(
            "/api/users/me",
            headers=headers,
            json={"first_name": "Augusta", "password": "another secure password"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["first_name"], "Augusta")
        self.assertEqual(
            self.client.post(
                "/api/auth/login",
                json={
                    "email": "ada@example.com",
                    "password": "another secure password",
                },
            ).status_code,
            200,
        )

        deleted = self.client.delete("/api/users/me", headers=headers)
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(
            self.client.get("/api/users/me", headers=headers).status_code, 401
        )

    def test_rejects_duplicate_email_and_invalid_login(self) -> None:
        payload = {
            "first_name": "Ada",
            "last_name": "Lovelace",
            "email": "ada@example.com",
            "password": "correct horse battery",
        }
        self.assertEqual(
            self.client.post("/api/auth/register", json=payload).status_code, 201
        )
        duplicate = {**payload, "email": "ADA@example.com"}
        self.assertEqual(
            self.client.post("/api/auth/register", json=duplicate).status_code, 409
        )
        invalid_login = self.client.post(
            "/api/auth/login",
            json={"email": payload["email"], "password": "wrong password"},
        )
        self.assertEqual(invalid_login.status_code, 401)


if __name__ == "__main__":
    unittest.main()
