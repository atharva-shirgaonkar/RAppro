from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.main import app, validate_secret_key
from app.models.user import User, UserRole


def add_user(
    db: Session,
    *,
    email: str = "ra@example.com",
    password: str = "a-long-test-password",
    role: UserRole = UserRole.india_ra,
    active: bool = True,
) -> User:
    user = User(
        email=email,
        full_name="Test User",
        hashed_password=hash_password(password),
        role=role,
        timezone="UTC",
        is_active=active,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_header(user: User, role: str | None = None) -> dict[str, str]:
    token = create_access_token(user.id, role or user.role)
    return {"Authorization": f"Bearer {token}"}


def assert_no_password_hash(response) -> None:
    assert "hashed_password" not in response.text


def test_login_success_and_me_never_exposes_hash(client: TestClient, db_session: Session) -> None:
    user = add_user(db_session)
    response = client.post("/api/auth/login", data={"username": user.email, "password": "a-long-test-password"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert_no_password_hash(response)

    me_response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {response.json()['access_token']}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == user.email
    assert_no_password_hash(me_response)


def test_login_failure_message_is_same_for_unknown_email_and_wrong_password(
    client: TestClient, db_session: Session
) -> None:
    add_user(db_session)
    unknown = client.post("/api/auth/login", data={"username": "missing@example.com", "password": "bad-password"})
    wrong_password = client.post("/api/auth/login", data={"username": "ra@example.com", "password": "bad-password"})
    assert unknown.status_code == wrong_password.status_code == 401
    assert unknown.json() == wrong_password.json()


def test_inactive_user_is_rejected(client: TestClient, db_session: Session) -> None:
    user = add_user(db_session, active=False)
    response = client.get("/api/auth/me", headers=auth_header(user))
    assert response.status_code == 401


def test_expired_token_is_rejected(client: TestClient, db_session: Session) -> None:
    user = add_user(db_session)
    now = datetime.now(timezone.utc)
    expired = jwt.encode(
        {"sub": str(user.id), "role": "admin", "iat": now - timedelta(hours=2), "exp": now - timedelta(hours=1)},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_token_for_deleted_user_is_rejected(client: TestClient, db_session: Session) -> None:
    user = add_user(db_session)
    token = create_access_token(user.id, user.role)
    db_session.delete(user)
    db_session.commit()
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_non_admin_cannot_list_users(client: TestClient, db_session: Session) -> None:
    user = add_user(db_session, role=UserRole.latam_ra)
    response = client.get("/api/users", headers=auth_header(user, role="admin"))
    assert response.status_code == 403


def test_admin_can_create_update_and_list_users_without_hashes(client: TestClient, db_session: Session) -> None:
    admin = add_user(db_session, email="admin@example.com", role=UserRole.admin)
    headers = auth_header(admin)
    created = client.post(
        "/api/users",
        headers=headers,
        json={
            "email": "  NEW.USER@EXAMPLE.COM ",
            "full_name": "New User",
            "password": "new-user-password",
            "role": "latam_ra",
            "timezone": "America/Sao_Paulo",
        },
    )
    assert created.status_code == 201
    assert created.json()["email"] == "new.user@example.com"
    assert_no_password_hash(created)

    duplicate = client.post(
        "/api/users",
        headers=headers,
        json={
            "email": "NEW.USER@example.com",
            "full_name": "Duplicate",
            "password": "another-long-password",
            "role": "india_ra",
        },
    )
    assert duplicate.status_code == 409
    assert_no_password_hash(duplicate)

    user_id = created.json()["id"]
    updated = client.patch(
        f"/api/users/{user_id}",
        headers=headers,
        json={"full_name": "Updated Name", "timezone": "Asia/Kolkata"},
    )
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "Updated Name"
    assert updated.json()["timezone"] == "Asia/Kolkata"
    assert_no_password_hash(updated)

    listed = client.get("/api/users", headers=headers)
    assert listed.status_code == 200
    assert_no_password_hash(listed)


@pytest.mark.parametrize("change", [{"is_active": False}, {"role": "india_ra"}])
def test_admin_cannot_deactivate_or_demote_self(client: TestClient, db_session: Session, change: dict[str, object]) -> None:
    admin = add_user(db_session, role=UserRole.admin)
    response = client.patch(f"/api/users/{admin.id}", headers=auth_header(admin), json=change)
    assert response.status_code == 400


def test_startup_secret_key_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        validate_secret_key("production", "short")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        validate_secret_key("staging", "change-me-before-deployment")
    validate_secret_key("development", "short")


def test_valid_token_subject_is_a_user_id() -> None:
    user_id = uuid4()
    token = create_access_token(user_id, UserRole.admin)
    claims = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    assert claims["sub"] == str(user_id)
    assert claims["role"] == "admin"
    assert "exp" in claims and "iat" in claims


def test_production_secret_guard_runs_at_app_startup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "secret_key", "short")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        with TestClient(app):
            pass
