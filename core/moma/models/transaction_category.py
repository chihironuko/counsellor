from django.db import models
from moma.constants.choices import TRANSACTION_TYPE
from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError

class TransactionCategory(models.Model):
    category_name = models.CharField(
        verbose_name='収支カテゴリ名',
        max_length=50,
        unique=True
    )

    category_type = ArrayField(
        models.IntegerField(choices=TRANSACTION_TYPE),
        max_length=2,
        default=list,
        verbose_name='収支分類'
    )

    parent_category = models.ForeignKey(
        'self',
        verbose_name='親分類',
        related_name='child_category',
        on_delete=models.CASCADE,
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
        return self.category_name

    class Meta:
        db_table = 'transaction_category'
        verbose_name = verbose_name_plural = '収支分類'

    def clean(self):
        if '2' in self.category_type and len(self.category_type) > 1:
            raise ValidationError("収支分類で振替を選択する場合は、他の選択肢を選ぶことができません")