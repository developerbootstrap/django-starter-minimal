import math
from typing import Any

from django.contrib import admin
from django.http import HttpRequest, HttpResponse
from django.views.decorators.cache import never_cache
from rest_framework.throttling import SimpleRateThrottle


class AdminLoginThrottle(SimpleRateThrottle):
    """Limit admin sign-in attempts per client, at the API's auth rate."""

    scope = "auth"

    def get_cache_key(self, request: Any, view: Any) -> str:
        return f"throttle_admin_login_{self.get_ident(request)}"


@never_cache
def admin_login(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        throttle = AdminLoginThrottle()
        if not throttle.allow_request(request, None):  # type: ignore[arg-type]
            response = HttpResponse("Too many attempts. Try again later.", status=429)
            response["Retry-After"] = str(math.ceil(throttle.wait() or 60))
            return response
    return admin.site.login(request)
