import pytest
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.test import APIClient

from users.models import User
from users.serializers import RegisterSerializer

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
REFRESH = "/api/v1/auth/refresh/"


def refresh_token(client: APIClient, user: User) -> str:
    credentials = {"email": user.email, "password": PASSWORD}
    token: str = client.post(LOGIN, credentials).json()["refresh"]
    return token


def test_rate_limit_ignores_forged_forwarded_header(client: APIClient) -> None:
    payload = {"email": "ada@example.com", "password": "wrong"}
    codes = [
        client.post(LOGIN, payload, HTTP_X_FORWARDED_FOR=f"10.0.0.{i}").status_code
        for i in range(11)
    ]
    assert codes[-1] == 429


def test_refresh_for_deleted_user_is_rejected(client: APIClient, user: User) -> None:
    token = refresh_token(client, user)
    user.delete()
    assert client.post(REFRESH, {"refresh": token}).status_code == 401


def test_password_change_revokes_tokens(client: APIClient, user: User) -> None:
    token = refresh_token(client, user)
    user.set_password("An0ther-passphrase!")
    user.save()
    assert client.post(REFRESH, {"refresh": token}).status_code == 401


def test_password_spaces_are_kept(client: APIClient) -> None:
    data = {"email": "pad@example.com", "password": f"  {PASSWORD}  "}
    assert client.post("/api/v1/auth/register/", data).status_code == 201
    assert User.objects.get().check_password(data["password"])
    assert client.post(LOGIN, data).status_code == 200


def test_model_validation_catches_case_variant_email(user: User) -> None:
    duplicate = User(email="ADA@example.com", password="x")
    with pytest.raises(ValidationError):
        duplicate.full_clean()


def test_duplicate_created_after_validation_is_a_validation_error(
    user: User,
) -> None:
    with pytest.raises(serializers.ValidationError):
        RegisterSerializer().create({"email": user.email, "password": PASSWORD})
