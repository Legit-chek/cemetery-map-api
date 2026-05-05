from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from integrations.api_client.exceptions import ApiClientError


def api_login_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.session.get("access_token"):
            return redirect("accounts:login")
        return view_func(request, *args, **kwargs)

    return wrapped


def api_error_redirect(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except ApiClientError as exc:
            if exc.status_code == 401:
                request.session.flush()
                messages.error(request, "Сессия истекла. Войдите снова.")
                return redirect("accounts:login")
            messages.error(request, exc.message)
            return redirect("dashboard:home")

    return wrapped
