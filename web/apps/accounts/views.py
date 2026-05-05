from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from integrations.api_client.auth import AuthApiClient
from integrations.api_client.exceptions import ApiClientError

from .forms import LoginForm


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.session.get("access_token"):
        return redirect("dashboard:home")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        client = AuthApiClient()
        try:
            auth_payload = client.login(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
        except ApiClientError as exc:
            messages.error(request, exc.message)
        else:
            request.session["access_token"] = auth_payload["access_token"]
            request.session["refresh_token"] = auth_payload["refresh_token"]
            request.session["current_user"] = auth_payload["user"]
            return redirect("dashboard:home")

    return render(request, "accounts/login.html", {"form": form})


@require_http_methods(["POST"])
def logout_view(request):
    refresh_token = request.session.get("refresh_token")
    if refresh_token:
        client = AuthApiClient()
        try:
            client.logout(refresh_token=refresh_token)
        except ApiClientError:
            pass
    request.session.flush()
    return redirect("accounts:login")
