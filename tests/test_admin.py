import pytest
from django.test import Client

pytestmark = pytest.mark.django_db

ADMIN_LOGIN = "/admin/login/"
ATTEMPT = {"username": "ada@example.com", "password": "wrong"}


def test_admin_login_is_rate_limited() -> None:
    client = Client()
    codes = [client.post(ADMIN_LOGIN, ATTEMPT).status_code for _ in range(11)]
    assert codes[:10] == [200] * 10
    assert codes[-1] == 429


def test_admin_limit_ignores_forged_forwarded_header() -> None:
    client = Client()
    codes = [
        client.post(
            ADMIN_LOGIN, ATTEMPT, headers={"x-forwarded-for": f"10.0.0.{i}"}
        ).status_code
        for i in range(11)
    ]
    assert codes[-1] == 429


def test_admin_login_page_views_are_not_limited() -> None:
    client = Client()
    codes = {client.get(ADMIN_LOGIN).status_code for _ in range(15)}
    assert codes == {200}
