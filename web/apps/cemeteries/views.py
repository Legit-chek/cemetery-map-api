from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.session_auth import api_error_redirect, api_login_required
from apps.cemeteries.forms import CemeteryForm, QuarterForm
from integrations.api_client.commands import BurialCommandApiClient
from integrations.api_client.exceptions import ApiClientError
from integrations.api_client.queries import QueryApiClient


@api_login_required
@api_error_redirect
def cemetery_list_view(request):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    data = client.list_cemeteries(
        search=request.GET.get("search") or None,
        status=request.GET.get("status") or None,
        page=int(request.GET.get("page", 1)),
    )
    return render(request, "cemeteries/list.html", {"data": data})


@api_login_required
def cemetery_create_view(request):
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    form = CemeteryForm(request.POST or None, initial={"status": "open", "has_quarters": True, "area": "0.00"})
    if request.method == "POST" and form.is_valid():
        payload = {
            "name": form.cleaned_data["name"],
            "status": form.cleaned_data["status"],
            "area": str(form.cleaned_data["area"]),
            "has_quarters": form.cleaned_data["has_quarters"],
            "address": form.cleaned_data["address"] or None,
            "notes": form.cleaned_data["notes"] or None,
        }
        try:
            cemetery = command_client.create_cemetery(payload)
        except ApiClientError as exc:
            form.add_error(None, exc.message)
        else:
            messages.success(request, "Кладбище создано.")
            return redirect("cemeteries:detail", cemetery_id=cemetery["id"])
    return render(request, "cemeteries/cemetery_form.html", {"form": form, "mode": "create", "cemetery": None})


@api_login_required
def cemetery_edit_view(request, cemetery_id: int):
    query_client = QueryApiClient(access_token=request.session.get("access_token"))
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    cemetery = query_client.get_cemetery(cemetery_id)
    form = CemeteryForm(
        request.POST or None,
        initial={
            "name": cemetery["name"],
            "status": cemetery["status"],
            "address": cemetery.get("address") or "",
            "area": cemetery["area"],
            "has_quarters": cemetery["has_quarters"],
            "notes": cemetery.get("notes") or "",
        },
    )
    if request.method == "POST" and form.is_valid():
        payload = {
            "name": form.cleaned_data["name"],
            "status": form.cleaned_data["status"],
            "area": str(form.cleaned_data["area"]),
            "has_quarters": form.cleaned_data["has_quarters"],
            "address": form.cleaned_data["address"] or None,
            "notes": form.cleaned_data["notes"] or None,
        }
        try:
            command_client.update_cemetery(cemetery_id, payload)
        except ApiClientError as exc:
            form.add_error(None, exc.message)
        else:
            messages.success(request, "Кладбище обновлено.")
            return redirect("cemeteries:detail", cemetery_id=cemetery_id)
    return render(request, "cemeteries/cemetery_form.html", {"form": form, "mode": "edit", "cemetery": cemetery})


@api_login_required
@api_error_redirect
def cemetery_detail_view(request, cemetery_id: int):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    cemetery = client.get_cemetery(cemetery_id)
    quarters = client.list_cemetery_quarters(cemetery_id, page=1, page_size=50)
    places = client.list_burial_places(cemetery_id=cemetery_id, page=1, page_size=20)
    return render(
        request,
        "cemeteries/detail.html",
        {"cemetery": cemetery, "quarters": quarters, "places": places},
    )


@api_login_required
def quarter_create_view(request, cemetery_id: int):
    query_client = QueryApiClient(access_token=request.session.get("access_token"))
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    cemetery = query_client.get_cemetery(cemetery_id)
    form = QuarterForm(
        request.POST or None,
        initial={"cemetery_id": cemetery_id, "status": "active", "x": "1.0", "y": "1.0", "width": "9.2", "height": "6.8"},
    )
    if request.method == "POST" and form.is_valid():
        payload = {
            "cemetery_id": cemetery_id,
            "name": form.cleaned_data["name"],
            "status": form.cleaned_data["status"],
            "x": str(form.cleaned_data["x"]),
            "y": str(form.cleaned_data["y"]),
            "width": str(form.cleaned_data["width"]),
            "height": str(form.cleaned_data["height"]),
            "notes": form.cleaned_data["notes"] or None,
        }
        try:
            quarter = command_client.create_quarter(payload)
        except ApiClientError as exc:
            form.add_error(None, exc.message)
        else:
            messages.success(request, "Квартал создан.")
            return redirect("cemeteries:quarter-detail", quarter_id=quarter["id"])
    return render(
        request,
        "cemeteries/quarter_form.html",
        {"form": form, "mode": "create", "cemetery": cemetery, "quarter": None},
    )


@api_login_required
def quarter_edit_view(request, quarter_id: int):
    query_client = QueryApiClient(access_token=request.session.get("access_token"))
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    quarter = query_client.get_quarter(quarter_id)
    cemetery = query_client.get_cemetery(quarter["cemetery_id"])
    form = QuarterForm(
        request.POST or None,
        initial={
            "cemetery_id": quarter["cemetery_id"],
            "name": quarter["name"],
            "status": quarter["status"],
            "x": quarter["x"],
            "y": quarter["y"],
            "width": quarter["width"],
            "height": quarter["height"],
            "notes": quarter.get("notes") or "",
        },
    )
    if request.method == "POST" and form.is_valid():
        payload = {
            "cemetery_id": quarter["cemetery_id"],
            "name": form.cleaned_data["name"],
            "status": form.cleaned_data["status"],
            "x": str(form.cleaned_data["x"]),
            "y": str(form.cleaned_data["y"]),
            "width": str(form.cleaned_data["width"]),
            "height": str(form.cleaned_data["height"]),
            "notes": form.cleaned_data["notes"] or None,
        }
        try:
            command_client.update_quarter(quarter_id, payload)
        except ApiClientError as exc:
            form.add_error(None, exc.message)
        else:
            messages.success(request, "Квартал обновлён.")
            return redirect("cemeteries:quarter-detail", quarter_id=quarter_id)
    return render(
        request,
        "cemeteries/quarter_form.html",
        {"form": form, "mode": "edit", "cemetery": cemetery, "quarter": quarter},
    )


@api_login_required
@api_error_redirect
def cemetery_map_view(request, cemetery_id: int):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    cemetery = client.get_cemetery(cemetery_id)
    selected_place_id = int(request.GET["selected_place_id"]) if request.GET.get("selected_place_id") else None
    selected_quarter_id = int(request.GET["quarter_id"]) if request.GET.get("quarter_id") else None
    map_data = client.get_cemetery_map(
        cemetery_id,
        quarter_id=selected_quarter_id,
    )
    return render(
        request,
        "cemeteries/map.html",
        {
            "cemetery": cemetery,
            "map_data": map_data,
            "selection_mode": False,
            "selected_place_id": selected_place_id,
            "selected_quarter_id": selected_quarter_id,
        },
    )


@api_login_required
@api_error_redirect
def quarter_detail_view(request, quarter_id: int):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    quarter = client.get_quarter(quarter_id)
    places = client.list_burial_places(quarter_id=quarter_id, page=1, page_size=50)
    return render(request, "cemeteries/quarter_detail.html", {"quarter": quarter, "places": places})


@api_login_required
@api_error_redirect
def burial_place_list_view(request):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    data = client.list_burial_places(
        cemetery_id=int(request.GET["cemetery_id"]) if request.GET.get("cemetery_id") else None,
        quarter_id=int(request.GET["quarter_id"]) if request.GET.get("quarter_id") else None,
        status=request.GET.get("status") or None,
        q=request.GET.get("q") or None,
        page=int(request.GET.get("page", 1)),
        page_size=50,
    )
    return render(request, "cemeteries/places.html", {"data": data})


def _coerce_decimal(value: str, default: str = "0") -> str:
    raw = value if value not in (None, "") else default
    try:
        return str(Decimal(raw))
    except (InvalidOperation, ValueError):
        return default


def _humanize_validation_error(exc: ApiClientError) -> str:
    if exc.code != "validation_error":
        return exc.message
    errors = exc.details.get("errors") or []
    if not errors:
        return exc.message
    first_error = errors[0]
    location = first_error.get("loc") or []
    field_name = location[-1] if location else "поле"
    field_labels = {
        "place_number": "номер места",
        "quarter_id": "квартал",
        "shape": "форма",
        "width_m": "ширина",
        "height_m": "длина",
        "deceased_full_name": "ФИО умершего",
        "deceased_birth_date": "дата рождения",
        "deceased_death_date": "дата смерти",
        "burial_date": "дата захоронения",
        "responsible_person_full_name": "ФИО ответственного лица",
        "responsible_person_phone": "телефон ответственного лица",
        "funeral_company": "ритуальная компания",
    }
    field_label = field_labels.get(field_name, str(field_name))
    message = first_error.get("msg") or "Проверьте корректность значения."
    return f"Поле «{field_label}»: {message}"


def _render_map_editor(
    request,
    cemetery_id: int,
    *,
    quarter_id: int | None = None,
    selected_place_id: int | None = None,
    editor_draft: dict | None = None,
    save_error: dict | None = None,
):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    cemetery = client.get_cemetery(cemetery_id)
    workspace = client.get_map_editor_workspace(cemetery_id, quarter_id=quarter_id)
    return render(
        request,
        "cemeteries/map_editor.html",
        {
            "cemetery": cemetery,
            "workspace": workspace,
            "selected_place_id": selected_place_id,
            "selected_quarter_id": quarter_id,
            "editor_draft": editor_draft or {},
            "save_error": save_error,
        },
    )


@api_login_required
@require_http_methods(["POST"])
def cemetery_map_editor_quarter_save_view(request, cemetery_id: int):
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    quarter_id = int(request.POST["quarter_id"]) if request.POST.get("quarter_id") else None
    payload = {
        "cemetery_id": cemetery_id,
        "name": request.POST.get("name", "").strip(),
        "status": request.POST.get("status", "active").strip() or "active",
        "x": _coerce_decimal(request.POST.get("x"), "0"),
        "y": _coerce_decimal(request.POST.get("y"), "0"),
        "width": _coerce_decimal(request.POST.get("width"), "1"),
        "height": _coerce_decimal(request.POST.get("height"), "1"),
        "notes": request.POST.get("notes", "").strip() or None,
    }
    try:
        if quarter_id:
            quarter = command_client.update_quarter(quarter_id, payload)
            messages.success(request, "Квартал обновлён на схеме.")
        else:
            quarter = command_client.create_quarter(payload)
            messages.success(request, "Квартал добавлен на схему.")
    except ApiClientError as exc:
        try:
            return _render_map_editor(
                request,
                cemetery_id,
                quarter_id=quarter_id or (int(request.POST["selected_quarter_id"]) if request.POST.get("selected_quarter_id") else None),
                save_error={"code": exc.code, "message": exc.message, "details": exc.details},
            )
        except ApiClientError:
            return _render_map_editor_unavailable(request, cemetery_id)

    redirect_url = f"/cemeteries/{cemetery_id}/map-editor/?quarter_id={quarter['id']}"
    return redirect(redirect_url)


def _render_map_editor_unavailable(request, cemetery_id: int, *, status_code: int = 502):
    cemetery = {"id": cemetery_id, "name": "Кладбище"}
    try:
        client = QueryApiClient(access_token=request.session.get("access_token"))
        cemetery = client.get_cemetery(cemetery_id)
    except ApiClientError:
        pass
    return render(
        request,
        "cemeteries/map_editor_unavailable.html",
        {"cemetery": cemetery},
        status=status_code,
    )


@api_login_required
def cemetery_map_editor_view(request, cemetery_id: int):
    quarter_id = int(request.GET["quarter_id"]) if request.GET.get("quarter_id") else None
    selected_place_id = int(request.GET["selected_place_id"]) if request.GET.get("selected_place_id") else None
    try:
        return _render_map_editor(request, cemetery_id, quarter_id=quarter_id, selected_place_id=selected_place_id)
    except ApiClientError:
        return _render_map_editor_unavailable(request, cemetery_id)


@api_login_required
@require_http_methods(["POST"])
def cemetery_map_editor_save_view(request, cemetery_id: int):
    payload = {
        "cemetery_id": cemetery_id,
        "existing_burial_place_id": int(request.POST["existing_burial_place_id"]) if request.POST.get("existing_burial_place_id") else None,
        "quarter_id": int(request.POST["quarter_id"]) if request.POST.get("quarter_id") else None,
        "place_number": request.POST.get("place_number", "").strip(),
        "place_type": request.POST.get("place_type", "single").strip() or "single",
        "width_m": _coerce_decimal(request.POST.get("width_m"), "1"),
        "height_m": _coerce_decimal(request.POST.get("height_m"), "1"),
        "x": _coerce_decimal(request.POST.get("x")),
        "y": _coerce_decimal(request.POST.get("y")),
        "width": _coerce_decimal(request.POST.get("width"), "1"),
        "height": _coerce_decimal(request.POST.get("height"), "1"),
        "rotation": _coerce_decimal(request.POST.get("rotation")),
        "shape": request.POST.get("shape", "rectangle").strip() or "rectangle",
        "deceased_full_name": request.POST.get("deceased_full_name", "").strip(),
        "deceased_birth_date": request.POST.get("deceased_birth_date") or None,
        "deceased_death_date": request.POST.get("deceased_death_date") or None,
        "burial_date": request.POST.get("burial_date") or None,
        "responsible_person_full_name": request.POST.get("responsible_person_full_name", "").strip() or None,
        "responsible_person_phone": request.POST.get("responsible_person_phone", "").strip() or None,
        "funeral_company": request.POST.get("funeral_company", "").strip() or None,
        "notes": request.POST.get("notes", "").strip() or None,
    }
    command_client = BurialCommandApiClient(access_token=request.session.get("access_token"))
    try:
        result, meta = command_client.create_map_burial_with_meta(payload)
        messages.success(request, "Захоронение создано и место закреплено на схеме.")
        if meta.get("x-stats-task-id"):
            messages.info(request, f"Фоновый пересчёт статистики запущен: {meta['x-stats-task-id']}")
    except ApiClientError as exc:
        save_error = {
            "code": exc.code,
            "message": _humanize_validation_error(exc),
            "details": exc.details,
        }
        draft = payload | {
            "id": payload["existing_burial_place_id"],
        }
        try:
            return _render_map_editor(
                request,
                cemetery_id,
                quarter_id=payload["quarter_id"],
                selected_place_id=payload["existing_burial_place_id"],
                editor_draft=draft,
                save_error=save_error,
            )
        except ApiClientError:
            return _render_map_editor_unavailable(request, cemetery_id)

    redirect_url = f"/cemeteries/{cemetery_id}/map-editor/?selected_place_id={result['burial_place_id']}"
    if result.get("quarter_id"):
        redirect_url += f"&quarter_id={result['quarter_id']}"
    return redirect(redirect_url)
