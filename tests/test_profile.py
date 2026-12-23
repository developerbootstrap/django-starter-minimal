import pytest
from rest_framework.test import APIClient

from users.models import User

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db

ME = "/api/v1/users/me/"


def test_health(client: APIClient) -> None:
    response = client.get("/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_profile_requires_token(client: APIClient) -> None:
    assert client.get(ME).status_code == 401


def test_profile_with_real_token(client: APIClient, user: User) -> None:
    credentials = {"email": user.email, "password": PASSWORD}
    tokens = client.post("/api/v1/auth/login/", credentials).json()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    assert client.get(ME).json()["email"] == user.email


def test_profile_update_changes_names_only(client: APIClient, user: User) -> None:
    client.force_authenticate(user)
    data = {"first_name": "Ada", "email": "evil@example.com", "is_staff": True}
    assert client.patch(ME, data).status_code == 200
    user.refresh_from_db()
    assert user.first_name == "Ada"
    assert user.email == "ada@example.com"
    assert user.is_staff is False


def test_superuser_and_admin_pages(client: APIClient) -> None:
    admin = User.objects.create_superuser(email="root@example.com", password=PASSWORD)
    assert str(admin) == "root@example.com"
    client.force_login(admin)
    assert client.get("/admin/users/user/").status_code == 200
    assert client.get("/admin/users/user/add/").status_code == 200


def test_user_requires_email() -> None:
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password=PASSWORD)


@pytest.mark.parametrize("flag", ["is_staff", "is_superuser"])
def test_superuser_flags_cannot_be_disabled(flag: str) -> None:
    with pytest.raises(ValueError):
        User.objects.create_superuser(
            email="root@example.com", password=PASSWORD, **{flag: False}
        )
