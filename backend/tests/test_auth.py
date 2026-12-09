from rest_framework.test import APIClient

from conftest import PASSWORD


def test_login_without_a_csrf_token_is_refused(radiologists: list) -> None:
    client = APIClient(enforce_csrf_checks=True)
    response = client.post("/api/auth/login/", {"username": "rad1", "password": PASSWORD}, format="json")
    assert response.status_code == 403


def test_login_with_a_csrf_token_works_and_logout_ends_the_session(radiologists: list) -> None:
    client = APIClient(enforce_csrf_checks=True)
    token = client.get("/api/auth/csrf/").json()["csrfToken"]
    login = client.post(
        "/api/auth/login/", {"username": "rad1", "password": PASSWORD}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert login.status_code == 200
    assert login.json() == {"username": "rad1", "role": "radiologist"}
    assert client.get("/api/auth/me/").status_code == 200

    token = client.cookies["csrftoken"].value
    assert client.post("/api/auth/logout/", format="json", HTTP_X_CSRFTOKEN=token).status_code == 204
    assert client.get("/api/auth/me/").status_code in (401, 403)


def test_wrong_password_is_a_plain_error(radiologists: list) -> None:
    client = APIClient(enforce_csrf_checks=True)
    token = client.get("/api/auth/csrf/").json()["csrfToken"]
    response = client.post(
        "/api/auth/login/", {"username": "rad1", "password": "wrong"}, format="json", HTTP_X_CSRFTOKEN=token
    )
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_credentials"
