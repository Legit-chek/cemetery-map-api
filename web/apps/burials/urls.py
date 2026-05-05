from django.urls import path

from . import views

app_name = "burials"

urlpatterns = [
    path("", views.burial_list_view, name="list"),
    path("create/", views.burial_create_view, name="create"),
    path("map-select/", views.burial_map_select_view, name="map-select"),
    path("map-choose/", views.burial_map_choose_view, name="map-choose"),
    path("<int:burial_id>/", views.burial_detail_view, name="detail"),
    path("<int:burial_id>/edit/", views.burial_edit_view, name="edit"),
]
