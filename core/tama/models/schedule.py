from django.db import models
from moma.models.user import User
from tama.models.schedule_category import ScheduleCategory
from django.core.exceptions import ValidationError

class Schedule(models.Model):
    user_id = models.ForeignKey(
        User,
        verbose_name='ユーザーID',
        related_name='schedule',
        on_delete=models.CASCADE
    )

    schedule_category_id = models.ForeignKey(
        ScheduleCategory,
        verbose_name='予定分類ID',
        related_name='schedule',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    schedule_name = models.CharField(
        verbose_name= '予定名',
        max_length=50
    )

    # 開始/終了どちらかのみ入れることはできない
    start_at = models.DateTimeField(
        verbose_name='開始日時',
        blank=True,
        null=True
    )

    end_at = models.DateTimeField(
        verbose_name='終了日時',
        blank=True,
        null=True
    )

    # ここに日付が入っていた場合、その日1日がタスク日
    all_day = models.DateField(
        verbose_name='全日',
        blank=True,
        null=True
    )

    schedule_detail = models.TextField(
        verbose_name= '予定詳細',
        blank=True,
        null=True
    )
    
    schedule_status = models.BooleanField(
        verbose_name='予定完了フラグ',
        default=False
    )

    schedule_color = models.CharField(
        verbose_name='予定色',
        max_length=7,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        verbose_name='登録日時',
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        verbose_name='更新日時',
        auto_now=True,
        blank=True,
        null=True
    )

    deleted_at = models.DateTimeField(
        verbose_name='削除日時',
        blank=True,
        null=True
    )
    
    def __str__(self):
        return self.schedule_name

    class Meta:
        db_table = 'schedule'
        verbose_name = verbose_name_plural = '予定'

    def clean(self):
        if not (self.start_at is None) and self.end_at is None:
            raise ValidationError({'開始日時を指定した場合は終了日時も必ず入力してください'})
        if not (self.end_at is None) and self.start_at is None:
            raise ValidationError({'終了日時を指定した場合は開始日時も必ず入力してください'})
        if not (self.start_at is None) and not (self.end_at is None) and not (self.all_day is None):
            raise ValidationError({'開始/終了日時、全日すべてを入力することはできません。開始/終了日時の2つか、全日のいずれかを入力してください。'})