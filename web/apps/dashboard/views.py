from django.contrib import messages
from django.shortcuts import redirect, render

from apps.accounts.session_auth import api_login_required
from integrations.api_client.auth import AuthApiClient
from integrations.api_client.dashboard import DashboardApiClient
from integrations.api_client.exceptions import ApiClientError


@api_login_required
def home_view(request):
    auth_client = AuthApiClient(access_token=request.session.get("access_token"))
    dashboard_client = DashboardApiClient(access_token=request.session.get("access_token"))
    try:
        user = auth_client.me()
        request.session["current_user"] = user
    except ApiClientError as exc:
        if exc.status_code == 401:
            request.session.flush()
            messages.error(request, "Сессия истекла. Войдите снова.")
            return redirect("accounts:login")
        user = request.session.get("current_user")
        messages.warning(request, exc.message)

    dashboard = None
    try:
        dashboard = dashboard_client.get_dashboard()
    except ApiClientError as exc:
        messages.warning(request, f"Не удалось загрузить дашборд: {exc.message}")

    return render(request, "dashboard/home.html", {"current_user": user, "dashboard": dashboard})
