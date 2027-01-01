from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.session import get_db
from app.main import app
from app.models.user import User

client = TestClient(app)


def _delete_test_user(email: str) -> None:
    db_gen = get_db()
    db = next(db_gen)
    try:
        user = db.scalar(select(User).where(User.email == email))
        if user is not None:
            db.delete(user)
            db.commit()
    finally:
        db_gen.close()


def test_auth_full_flow() -> None:
    email = f"tabflow_test_{uuid4().hex[:10]}@example.com"
    password = "StrongPassword123!"

    try:
        # 1. Register new user
        reg_resp = client.post(
            "/auth/register",
            json={"email": email, "password": password},
        )
        assert reg_resp.status_code == 201
        reg_data = reg_resp.json()
        assert reg_data["email"] == email
        assert "id" in reg_data
        assert "hashed_password" not in reg_data

        # 2. Reject duplicate email (case-insensitive)
        dup_resp = client.post(
            "/auth/register",
            json={"email": email.upper(), "password": password},
        )
        assert dup_resp.status_code == 409

        # 3. Reject wrong password
        bad_login = client.post(
            "/auth/login",
            json={"email": email, "password": "WrongPassword999"},
        )
        assert bad_login.status_code == 401

        # 4. Login with valid credentials
        login_resp = client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
        assert login_resp.status_code == 200
        token_data = login_resp.json()
        assert token_data["token_type"] == "bearer"
        token = token_data["access_token"]
        assert isinstance(token, str) and len(token) > 20

        # 5. Reject /auth/me with no token or invalid token
        assert client.get("/auth/me").status_code == 401
        assert (
            client.get(
                "/auth/me",
                headers={"Authorization": "Bearer not-a-real-token"},
            ).status_code
            == 401
        )

        # 6. Accept /auth/me with valid Bearer token
        me_resp = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert me_resp.status_code == 200
        me_data = me_resp.json()
        assert me_data["id"] == reg_data["id"]
        assert me_data["email"] == email
    finally:
        _delete_test_user(email)