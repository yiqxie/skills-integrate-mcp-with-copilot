from fastapi.testclient import TestClient

from src.app import active_sessions, app


client = TestClient(app)


def setup_function():
    active_sessions.clear()
    client.cookies.clear()


def test_activities_remain_public():
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_anonymous_user_cannot_change_registrations():
    signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "anonymous@mergington.edu"},
    )
    unregister_response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "michael@mergington.edu"},
    )

    assert signup_response.status_code == 401
    assert unregister_response.status_code == 401


def test_invalid_teacher_credentials_are_rejected():
    response = client.post(
        "/auth/login",
        json={"username": "teacher", "password": "wrong"},
    )

    assert response.status_code == 401
    assert client.get("/auth/status").json() == {"authenticated": False}


def test_teacher_can_register_and_unregister_student():
    email = "teacher-test@mergington.edu"
    login_response = client.post(
        "/auth/login",
        json={"username": "teacher", "password": "mergington2026"},
    )

    assert login_response.status_code == 200
    assert client.get("/auth/status").json() == {"authenticated": True}

    signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )
    assert signup_response.status_code == 200

    unregister_response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": email},
    )
    assert unregister_response.status_code == 200


def test_logout_revokes_teacher_session():
    client.post(
        "/auth/login",
        json={"username": "teacher", "password": "mergington2026"},
    )

    assert client.post("/auth/logout").status_code == 200
    assert client.get("/auth/status").json() == {"authenticated": False}