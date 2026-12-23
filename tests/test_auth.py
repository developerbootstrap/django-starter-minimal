import pytest
from rest_framework.test import APIClient

from users.models import User

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db

REGISTER = "/api/v1/auth/register/"
LOGIN = "/api/v1/auth/login/"
REFRESH = "/api/v1/auth/refresh/"
LOGOUT = "/api/v1/auth/logout/"


def login(client: APIClient, email: str = "ada@example.com") -> dict[str, str]:
    response = client.post(LOGIN, {"email": email, "password": PASSWORD})
    assert response.status_code == 200
    tokens: dict[str, str] = response.json()
    return tokens


def test_register_creates_user_and_hides_password(client: APIClient) -> None:
    response = client.post(REGISTER, {"email": "New@Example.com", "password": PASSWORD})
    assert response.status_code == 201
    assert response.json()["email"] == "new@example.com"
    assert "password" not in response.json()
    assert User.objects.get().check_password(PASSWORD)


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": PASSWORD},
        {"email": "a@example.com", "password": "123"},
        {"email": "ADA@example.com", "password": PASSWORD},
        {},
    ],
)
def test_register_rejects_bad_input(
    client: APIClient, user: User, payload: dict[str, str]
) -> None:
    assert client.post(REGISTER, payload).status_code == 400
    assert User.objects.count() == 1


def test_register_cannot_grant_staff(client: APIClient) -> None:
    data = {"email": "x@example.com", "password": PASSWORD, "is_staff": True}
    assert client.post(REGISTER, data).status_code == 201
    assert User.objects.get().is_staff is False


def test_login_ignores_email_case(client: APIClient, user: User) -> None:
    assert set(login(client, "ADA@example.com")) == {"access", "refresh"}


def test_login_rejects_wrong_password(client: APIClient, user: User) -> None:
    response = client.post(LOGIN, {"email": user.email, "password": "wrong"})
    assert response.status_code == 401


def test_refresh_rotates_and_blacklists_old_token(
    client: APIClient, user: User
) -> None:
    old = login(client)["refresh"]
    first = client.post(REFRESH, {"refresh": old})
    assert first.status_code == 200
    assert first.json()["refresh"] != old
    assert client.post(REFRESH, {"refresh": old}).status_code == 401


def test_logout_revokes_refresh_token(client: APIClient, user: User) -> None:
    token = login(client)["refresh"]
    assert client.post(LOGOUT, {"refresh": token}).status_code == 200
    assert client.post(REFRESH, {"refresh": token}).status_code == 401


def test_login_is_rate_limited(client: APIClient, user: User) -> None:
    payload = {"email": user.email, "password": "wrong"}
    codes = [client.post(LOGIN, payload).status_code for _ in range(11)]
    assert codes[-1] == 429
