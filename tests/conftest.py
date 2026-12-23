import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from users.models import User

PASSWORD = "Str0ng-passphrase!"


@pytest.fixture(autouse=True)
def _clear_throttles() -> None:
    cache.clear()


@pytest.fixture
def client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db: None) -> User:
    return User.objects.create_user(email="ada@example.com", password=PASSWORD)
