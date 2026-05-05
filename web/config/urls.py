from django.urls import include, path

urlpatterns = [
    path("", include("apps.dashboard.urls")),
    path("auth/", include("apps.accounts.urls")),
    path("cemeteries/", include("apps.cemeteries.urls")),
    path("burials/", include("apps.burials.urls")),
]
