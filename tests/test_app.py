import os
import pytest
from fastapi.testclient import TestClient

# ستاپ متغیر محیطی برای تست با دیتابیس SQLite
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"

from app.main import app, init_models  # noqa: E402
from app.db.session import engine


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    import asyncio
    if os.path.exists("./test.db"):
        os.remove("./test.db")
    asyncio.get_event_loop().run_until_complete(init_models())
    yield


client = TestClient(app)


def test_health():
    response = client.get("/system/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_signup_and_login():
    payload = {
        "email": "test@example.com",
        "full_name": "Test User",
        "role": "admin",
        "password": "secret123",
    }
    # ثبت‌نام
    res = client.post("/auth/signup", json=payload)
    assert res.status_code == 200

    # ورود - داده باید به صورت فرم ارسال شود
    res = client.post(
        "/auth/login",
        data={"username": payload["email"], "password": payload["password"]},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert res.status_code == 200
    tokens = res.json()
    assert "access_token" in tokens

    # بررسی دسترسی به اطلاعات کاربر
    res = client.get("/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert res.status_code == 200


def test_long_password_round_trip():
    long_password = "p" * 150
    payload = {
        "email": "longpass@example.com",
        "full_name": "Long Password",
        "role": "admin",
        "password": long_password,
    }

    # ثبت‌نام با رمز بلند
    res = client.post("/auth/signup", json=payload)
    assert res.status_code == 200

    # ورود با همان رمز
    res = client.post(
        "/auth/login",
        data={"username": payload["email"], "password": long_password},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert res.status_code == 200
    tokens = res.json()
    assert "access_token" in tokens
