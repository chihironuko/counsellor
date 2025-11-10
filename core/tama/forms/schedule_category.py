from __future__ import annotations

from django import forms

from tama.constants.choices import WORKING_FLAG
from tama.models.schedule_category import ScheduleCategory


class ScheduleCategoryForm(forms.ModelForm):
    class Meta:
        model = ScheduleCategory
        fields = ["schedule_category_name", "working_flag", "wage"]
        labels = {
            "schedule_category_name": "カテゴリ名",
            "working_flag": "分類",
            "wage": "時給",
        }
        widgets = {
            "schedule_category_name": forms.TextInput(
                attrs={"class": "form-input", "maxlength": 50, "placeholder": "例：デザイン作業"}
            ),
            "working_flag": forms.Select(
                choices=WORKING_FLAG,
                attrs={"class": "form-select"},
            ),
            "wage": forms.NumberInput(
                attrs={"class": "form-input", "min": 0, "step": 100, "placeholder": "業務の場合は必須"},
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        working_flag = cleaned.get("working_flag")
        wage = cleaned.get("wage")
        if working_flag == 1 and (wage is None or wage <= 0):
            self.add_error("wage", "業務カテゴリの場合は時給を設定してください。")
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.user_id = self.user
        if commit:
            instance.save()
        return instance
