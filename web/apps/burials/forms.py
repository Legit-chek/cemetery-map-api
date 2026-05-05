from __future__ import annotations

from django import forms


BURIAL_TYPE_CHOICES = [
    ("single", "Одиночное"),
    ("family", "Семейное"),
]

BURIAL_STATUS_CHOICES = [
    ("occupied", "Занято"),
    ("archived", "Архив"),
]


class BurialForm(forms.Form):
    expected_version = forms.IntegerField(required=False, widget=forms.HiddenInput())
    cemetery_id = forms.ChoiceField(label="Кладбище")
    quarter_id = forms.ChoiceField(label="Квартал", required=False)
    burial_place_id = forms.ChoiceField(label="Место захоронения")
    burial_number = forms.CharField(label="Номер захоронения", max_length=100)
    type = forms.ChoiceField(label="Тип захоронения", choices=BURIAL_TYPE_CHOICES)
    status = forms.ChoiceField(label="Статус", choices=BURIAL_STATUS_CHOICES, initial="occupied")
    deceased_full_name = forms.CharField(label="ФИО умершего", max_length=255)
    deceased_birth_date = forms.DateField(label="Дата рождения", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    deceased_death_date = forms.DateField(label="Дата смерти", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    burial_date = forms.DateField(label="Дата захоронения", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    responsible_person_full_name = forms.CharField(label="Ответственный", max_length=255, required=False)
    responsible_person_phone = forms.CharField(label="Телефон ответственного", max_length=50, required=False)
    funeral_company = forms.CharField(label="Ритуальная компания", max_length=255, required=False)
    notes = forms.CharField(label="Примечание", required=False, widget=forms.Textarea(attrs={"rows": 4}))

    def __init__(self, *args, cemetery_choices=None, quarter_choices=None, place_choices=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cemetery_id"].choices = cemetery_choices or []
        self.fields["quarter_id"].choices = [("", "Без квартала"), *(quarter_choices or [])]
        self.fields["burial_place_id"].choices = place_choices or []

    def to_payload(self) -> dict:
        data = self.cleaned_data.copy()
        if not data.get("expected_version"):
            data.pop("expected_version", None)
        data["cemetery_id"] = int(data["cemetery_id"])
        data["burial_place_id"] = int(data["burial_place_id"])
        data["quarter_id"] = int(data["quarter_id"]) if data.get("quarter_id") else None
        for key in ("deceased_birth_date", "deceased_death_date", "burial_date"):
            if data.get(key):
                data[key] = data[key].isoformat()
        return data
