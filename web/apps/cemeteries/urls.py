from django.urls import path

from . import views

app_name = "cemeteries"

urlpatterns = [
    path("", views.cemetery_list_view, name="list"),
    path("create/", views.cemetery_create_view, name="create"),
    path("<int:cemetery_id>/", views.cemetery_detail_view, name="detail"),
    path("<int:cemetery_id>/edit/", views.cemetery_edit_view, name="edit"),
    path("<int:cemetery_id>/map/", views.cemetery_map_view, name="map"),
    path("<int:cemetery_id>/map-editor/", views.cemetery_map_editor_view, name="map-editor"),
    path("<int:cemetery_id>/map-editor/save/", views.cemetery_map_editor_save_view, name="map-editor-save"),
    path("<int:cemetery_id>/map-editor/save-quarter/", views.cemetery_map_editor_quarter_save_view, name="map-editor-quarter-save"),
    path("<int:cemetery_id>/quarters/create/", views.quarter_create_view, name="quarter-create"),
    path("quarters/<int:quarter_id>/", views.quarter_detail_view, name="quarter-detail"),
    path("quarters/<int:quarter_id>/edit/", views.quarter_edit_view, name="quarter-edit"),
    path("places/", views.burial_place_list_view, name="places"),
]
