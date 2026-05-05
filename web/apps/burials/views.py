from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods
from django.urls import reverse

from apps.accounts.session_auth import api_error_redirect, api_login_required
from integrations.api_client.commands import BurialCommandApiClient
from integrations.api_client.exceptions import ApiClientError
from integrations.api_client.queries import QueryApiClient

from .forms import BurialForm

DRAFT_SESSION_KEY = "burial_form_drafts"
STATUS_LABELS = {
    "free": "Свободно",
    "occupied": "Занято",
    "open": "Открыто",
    "restricted": "Ограничено",
    "closed": "Закрыто",
    "archived": "Архив",
}
PLACE_TYPE_LABELS = {
    "single": "Одиночное",
    "family": "Семейное",
}


def _draft_key(mode: str, burial_id: int | None = None) -> str:
    return f"{mode}:{burial_id}" if burial_id is not None else mode


def _load_draft(request, key: str) -> dict:
    return request.session.get(DRAFT_SESSION_KEY, {}).get(key, {}).copy()


def _save_draft(request, key: str, draft: dict) -> None:
    drafts = request.session.get(DRAFT_SESSION_KEY, {})
    drafts[key] = draft
    request.session[DRAFT_SESSION_KEY] = drafts
    request.session.modified = True


def _clear_draft(request, key: str) -> None:
    drafts = request.session.get(DRAFT_SESSION_KEY, {})
    if key in drafts:
        drafts.pop(key)
        request.session[DRAFT_SESSION_KEY] = drafts
        request.session.modified = True


def _clean_draft_payload(raw_data: dict) -> dict:
    return {
        key: value
        for key, value in raw_data.items()
        if key not in {"csrfmiddlewaretoken", "action"} and value is not None
    }


def _build_form_options(access_token: str, current_place_id: int | None = None) -> tuple[list[tuple[str, str]], list[tuple[str, str]], list[tuple[str, str]]]:
    client = QueryApiClient(access_token=access_token)
    cemeteries_payload = client.list_cemeteries(page_size=100)
    quarters_payload = []
    for cemetery in cemeteries_payload["items"]:
        quarter_payload = client.list_cemetery_quarters(cemetery["id"], page=1, page_size=100)
        quarters_payload.extend(quarter_payload["items"])

    places_payload = client.list_burial_places(page=1, page_size=500)
    place_items = []
    for item in places_payload["items"]:
        if item["status"] == "free" or item["id"] == current_place_id:
            place_items.append(item)
    if current_place_id and not any(item["id"] == current_place_id for item in place_items):
        place_items.append(client.get_burial_place(current_place_id))

    cemetery_choices = [(str(item["id"]), item["name"]) for item in cemeteries_payload["items"]]
    quarter_choices = [
        (str(item["id"]), f"{item['cemetery_name']} / {item['name']}")
        for item in quarters_payload
    ]
    place_choices = [
        (
            str(item["id"]),
            f"{item['cemetery_name']} / {item.get('quarter_name') or 'Без квартала'} / "
            f"{item['place_number']} ({STATUS_LABELS.get(item['status'], item['status'])}, "
            f"{PLACE_TYPE_LABELS.get(item['place_type'], item['place_type'])})",
        )
        for item in place_items
    ]
    return cemetery_choices, quarter_choices, place_choices


def _apply_api_errors(form: BurialForm, exc: ApiClientError) -> str:
    if exc.code == "validation_error":
        for error in exc.details.get("errors", []):
            loc = error.get("loc", [])
            field_name = loc[-1] if loc else None
            message = error.get("msg", exc.message)
            if field_name in form.fields:
                form.add_error(field_name, message)
            else:
                form.add_error(None, message)
        return "validation"
    if exc.code == "burial_place_occupied":
        form.add_error("burial_place_id", exc.message)
        return "conflict"
    if exc.code == "burial_revision_conflict":
        form.add_error(None, exc.message)
        return "conflict"
    form.add_error(None, exc.message)
    return "api"


def _map_redirect(mode: str, burial_id: int | None, draft: dict) -> str:
    cemetery_id = draft.get("cemetery_id")
    if not cemetery_id:
        return ""
    params = [f"mode={mode}", f"cemetery_id={cemetery_id}"]
    if burial_id is not None:
        params.append(f"burial_id={burial_id}")
    if draft.get("quarter_id"):
        params.append(f"quarter_id={draft['quarter_id']}")
    if draft.get("burial_place_id"):
        params.append(f"current_place_id={draft['burial_place_id']}")
    return f"{reverse('burials:map-select')}?{'&'.join(params)}"


@api_login_required
@api_error_redirect
def burial_list_view(request):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    data = client.list_burials(
        q=request.GET.get("q") or None,
        cemetery_id=int(request.GET["cemetery_id"]) if request.GET.get("cemetery_id") else None,
        quarter_id=int(request.GET["quarter_id"]) if request.GET.get("quarter_id") else None,
        status=request.GET.get("status") or None,
        page=int(request.GET.get("page", 1)),
    )
    return render(request, "burials/list.html", {"data": data})


@api_login_required
@api_error_redirect
def burial_detail_view(request, burial_id: int):
    client = QueryApiClient(access_token=request.session.get("access_token"))
    burial = client.get_burial(burial_id)
    return render(request, "burials/detail.html", {"burial": burial})


@api_login_required
@require_http_methods(["GET", "POST"])
@api_error_redirect
def burial_create_view(request):
    access_token = request.session.get("access_token")
    draft_key = _draft_key("create")
    draft = _load_draft(request, draft_key)
    if request.method == "POST" and request.POST.get("action") == "open_map":
        draft = _clean_draft_payload(request.POST.dict())
        _save_draft(request, draft_key, draft)
        redirect_url = _map_redirect("create", None, draft)
        if redirect_url:
            return redirect(redirect_url)
        messages.error(request, "Сначала выберите кладбище для открытия карты.")

    initial = draft if request.method == "GET" else None
    submitted_place_id = int(request.POST["burial_place_id"]) if request.method == "POST" and request.POST.get("burial_place_id") else int(draft["burial_place_id"]) if draft.get("burial_place_id") else None
    cemetery_choices, quarter_choices, place_choices = _build_form_options(access_token, current_place_id=submitted_place_id)
    form = BurialForm(
        request.POST or None,
        initial=initial,
        cemetery_choices=cemetery_choices,
        quarter_choices=quarter_choices,
        place_choices=place_choices,
    )
    api_error_kind = None

    if request.method == "POST" and request.POST.get("action") != "open_map" and form.is_valid():
        client = BurialCommandApiClient(access_token=access_token)
        try:
            burial, meta = client.create_burial_with_meta(form.to_payload())
        except ApiClientError as exc:
            api_error_kind = _apply_api_errors(form, exc)
        else:
            _clear_draft(request, draft_key)
            messages.success(request, "Захоронение создано")
            if meta.get("x-stats-task-id"):
                messages.info(request, f"Фоновый пересчет статистики запущен: {meta['x-stats-task-id']}")
            return redirect("burials:detail", burial_id=burial["id"])

    return render(request, "burials/form.html", {"form": form, "mode": "create", "api_error_kind": api_error_kind})


@api_login_required
@require_http_methods(["GET", "POST"])
@api_error_redirect
def burial_edit_view(request, burial_id: int):
    access_token = request.session.get("access_token")
    draft_key = _draft_key("edit", burial_id)
    draft = _load_draft(request, draft_key)
    query_client = QueryApiClient(access_token=access_token)
    burial = query_client.get_burial(burial_id)
    if request.method == "POST" and request.POST.get("action") == "open_map":
        draft = _clean_draft_payload(request.POST.dict())
        _save_draft(request, draft_key, draft)
        redirect_url = _map_redirect("edit", burial_id, draft)
        if redirect_url:
            return redirect(redirect_url)
        messages.error(request, "Сначала выберите кладбище для открытия карты.")

    submitted_place_id = int(request.POST["burial_place_id"]) if request.method == "POST" and request.POST.get("burial_place_id") else int(draft["burial_place_id"]) if draft.get("burial_place_id") else burial.get("burial_place_id")
    cemetery_choices, quarter_choices, place_choices = _build_form_options(access_token, current_place_id=submitted_place_id)
    initial = {
        "expected_version": burial.get("version"),
        "cemetery_id": str(burial["cemetery_id"]),
        "quarter_id": str(burial["quarter_id"]) if burial.get("quarter_id") else "",
        "burial_place_id": str(burial["burial_place_id"]) if burial.get("burial_place_id") else "",
        "burial_number": burial["burial_number"],
        "type": burial["type"],
        "status": burial["status"],
        "deceased_full_name": burial["deceased_full_name"],
        "deceased_birth_date": burial.get("deceased_birth_date"),
        "deceased_death_date": burial.get("deceased_death_date"),
        "burial_date": burial.get("burial_date"),
        "responsible_person_full_name": burial.get("responsible_person_full_name"),
        "responsible_person_phone": burial.get("responsible_person_phone"),
        "funeral_company": burial.get("funeral_company"),
        "notes": burial.get("notes"),
    }
    initial.update(draft)
    form = BurialForm(
        request.POST or None,
        initial=initial,
        cemetery_choices=cemetery_choices,
        quarter_choices=quarter_choices,
        place_choices=place_choices,
    )
    api_error_kind = None

    if request.method == "POST" and request.POST.get("action") != "open_map" and form.is_valid():
        client = BurialCommandApiClient(access_token=access_token)
        try:
            updated, meta = client.update_burial_with_meta(burial_id, form.to_payload())
        except ApiClientError as exc:
            api_error_kind = _apply_api_errors(form, exc)
        else:
            _clear_draft(request, draft_key)
            messages.success(request, "Данные захоронения обновлены")
            if meta.get("x-stats-task-id"):
                messages.info(request, f"Фоновый пересчет статистики запущен: {meta['x-stats-task-id']}")
            return redirect("burials:detail", burial_id=updated["id"])

    return render(request, "burials/form.html", {"form": form, "mode": "edit", "burial": burial, "api_error_kind": api_error_kind})


@api_login_required
@api_error_redirect
def burial_map_select_view(request):
    access_token = request.session.get("access_token")
    mode = request.GET.get("mode", "create")
    burial_id = int(request.GET["burial_id"]) if request.GET.get("burial_id") else None
    draft_key = _draft_key(mode, burial_id)
    draft = _load_draft(request, draft_key)
    cemetery_id = int(request.GET["cemetery_id"]) if request.GET.get("cemetery_id") else int(draft["cemetery_id"]) if draft.get("cemetery_id") else None
    if cemetery_id is None:
        messages.error(request, "Не удалось определить кладбище для карты.")
        return redirect("burials:create" if mode == "create" else "burials:edit", burial_id=burial_id) if burial_id else redirect("burials:create")

    quarter_id = int(request.GET["quarter_id"]) if request.GET.get("quarter_id") else int(draft["quarter_id"]) if draft.get("quarter_id") else None
    current_place_id = int(request.GET["current_place_id"]) if request.GET.get("current_place_id") else int(draft["burial_place_id"]) if draft.get("burial_place_id") else None
    client = QueryApiClient(access_token=access_token)
    cemetery = client.get_cemetery(cemetery_id)
    map_data = client.get_cemetery_map(cemetery_id, quarter_id=quarter_id, current_place_id=current_place_id)
    return render(
        request,
        "burials/map_select.html",
        {
            "cemetery": cemetery,
            "map_data": map_data,
            "mode": mode,
            "burial_id": burial_id,
            "selection_mode": True,
            "draft": draft,
            "current_place_id": current_place_id,
        },
    )


@api_login_required
@require_http_methods(["POST"])
@api_error_redirect
def burial_map_choose_view(request):
    access_token = request.session.get("access_token")
    mode = request.POST.get("mode", "create")
    burial_id = int(request.POST["burial_id"]) if request.POST.get("burial_id") else None
    place_id = int(request.POST["place_id"])
    draft_key = _draft_key(mode, burial_id)
    draft = _load_draft(request, draft_key)
    client = QueryApiClient(access_token=access_token)
    place = client.get_burial_place(place_id)
    draft["cemetery_id"] = str(place["cemetery_id"])
    draft["quarter_id"] = str(place["quarter_id"]) if place.get("quarter_id") else ""
    draft["burial_place_id"] = str(place["id"])
    _save_draft(request, draft_key, draft)
    if mode == "edit" and burial_id is not None:
        return redirect("burials:edit", burial_id=burial_id)
    return redirect("burials:create")
