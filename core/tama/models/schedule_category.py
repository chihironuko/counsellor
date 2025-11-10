from django.db import models
from tama.constants.choices import WORKING_FLAG
from toma.models.user import User
from django.core.exceptions import ValidationError

class ScheduleCategory(models.Model):
    user_id = models.ForeignKey(
        User,
        verbose_name='ユーザーID',
        related_name='schedult_category',
        on_delete=models.CASCADE
    )

    schedule_category_name = models.CharField(
        verbose_name='予定分類名',
        max_length=50
    )

    # 1が業務
    working_flag = models.IntegerField(
        verbose_name= '業務分類',
        choices=WORKING_FLAG
    )

    wage = models.IntegerField(
        verbose_name= '給与',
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
        return self.schedule_category_name

    class Meta:
        db_table = 'schedule_category'
        verbose_name = verbose_name_plural = '予定分類'

    def clean(self):
        if self.working_flag == 1 and (self.wage is None or self.wage <= 0):
            raise ValidationError("業務の場合は給与を時給換算して入力してください")
