from __future__ import annotations

from django import forms


class CemeteryForm(forms.Form):
    name = forms.CharField(label="Название", max_length=200)
    status = forms.ChoiceField(
        label="Статус",
        choices=[
            ("open", "Открыто"),
            ("restricted", "Ограничено"),
            ("closed", "Закрыто"),
        ],
    )
    address = forms.CharField(label="Адрес", required=False, widget=forms.Textarea(attrs={"rows": 2}))
    area = forms.DecimalField(label="Площадь", min_value=0, decimal_places=2, max_digits=10)
    has_quarters = forms.BooleanField(label="Использовать кварталы", required=False, initial=True)
    notes = forms.CharField(label="Примечание", required=False, widget=forms.Textarea(attrs={"rows": 3}))


class QuarterForm(forms.Form):
    cemetery_id = forms.IntegerField(widget=forms.HiddenInput())
    name = forms.CharField(label="Название квартала", max_length=100)
    status = forms.ChoiceField(
        label="Статус",
        choices=[
            ("active", "Активен"),
            ("restricted", "Ограничен"),
            ("archived", "Архив"),
        ],
    )
    x = forms.DecimalField(label="X", min_value=0, decimal_places=2, max_digits=12)
    y = forms.DecimalField(label="Y", min_value=0, decimal_places=2, max_digits=12)
    width = forms.DecimalField(label="Ширина зоны", min_value=0.01, decimal_places=2, max_digits=12)
    height = forms.DecimalField(label="Высота зоны", min_value=0.01, decimal_places=2, max_digits=12)
    notes = forms.CharField(label="Примечание", required=False, widget=forms.Textarea(attrs={"rows": 3}))
