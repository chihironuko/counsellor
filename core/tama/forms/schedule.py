from django import forms
from django.utils import timezone

from tama.models.schedule import Schedule


DATETIME_LOCAL_FORMAT = "%Y-%m-%dT%H:%M"


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = [
            "schedule_name",
            "schedule_category_id",
            "start_at",
            "end_at",
            "all_day",
            "schedule_detail",
        ]
        labels = {
            "schedule_name": "予定名",
            "schedule_category_id": "カテゴリ",
            "start_at": "開始日時",
            "end_at": "終了日時",
            "all_day": "終日",
            "schedule_detail": "詳細",
        }
        widgets = {
            "schedule_name": forms.TextInput(attrs={"class": "form-input"}),
            "schedule_category_id": forms.Select(attrs={"class": "form-select"}),
            "start_at": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-input"},
                format=DATETIME_LOCAL_FORMAT,
            ),
            "end_at": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-input"},
                format=DATETIME_LOCAL_FORMAT,
            ),
            "all_day": forms.DateInput(attrs={"type": "date", "class": "form-input"}),
            "schedule_detail": forms.Textarea(
                attrs={"rows": 5, "class": "form-textarea"}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        tz = timezone.get_current_timezone()
        if not self.is_bound:
            for field in ("start_at", "end_at"):
                value = getattr(self.instance, field, None)
                if value:
                    aware_value = timezone.localtime(value, tz)
                    formatted = aware_value.strftime(DATETIME_LOCAL_FORMAT)
                    self.initial[field] = formatted
                    if field in self.fields:
                        self.fields[field].initial = formatted
        if "schedule_category_id" in self.fields:
            self.fields["schedule_category_id"].required = False
            queryset = self.fields["schedule_category_id"].queryset
            if user is not None:
                self.fields["schedule_category_id"].queryset = queryset.filter(
                    user_id=user,
                    deleted_at__isnull=True,
                )

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get("start_at")
        end = cleaned_data.get("end_at")
        all_day = cleaned_data.get("all_day")

        if all_day and (start or end):
            raise forms.ValidationError(
                "終日が指定されている場合は、開始・終了日時を入力できません。"
            )
        if (start and not end) or (end and not start):
            raise forms.ValidationError("開始日時と終了日時は両方入力してください。")
        if start and end and start > end:
            raise forms.ValidationError("終了日時は開始日時より後の時間を設定してください。")
        return cleaned_data
