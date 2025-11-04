from django.db import models
from moma.models import user, wallet, transaction_category
from django.core.exceptions import ValidationError

class Transaction(models.Model):
    user_id = models.ForeignKey(
        'User',
        verbose_name='ユーザーID',
        related_name='transaction',
        on_delete=models.CASCADE
    )

    # ウォレットが消えた時、再設定できるようにSET_NULLにしたいが、そうなったときに再設定する方法を思いつかなかったので一旦CASCADE
    wallet_id = models.ForeignKey(
        'wallet',
        verbose_name='取引対象',
        related_name='transaction',
        on_delete=models.CASCADE
    )

    transaction_date = models.DateTimeField(
        verbose_name='取引日',
        max_length=50
    )

    transaction_name = models.CharField(
        verbose_name='取引名称',
        max_length=100
    )

    category_id = models.ForeignKey(
        'transactioncategory',
        verbose_name='収支カテゴリ',
        related_name='transaction',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    deposit_amount = models.IntegerField(
        verbose_name='入金額',
        blank=True,
        null=True
    )

    withdrawal_amount = models.IntegerField(
        verbose_name='出金額',
        blank=True,
        null=True
    )

    account_balance = models.IntegerField(
        verbose_name='取引後残高'
    )

    remarks = models.TextField(
        verbose_name='備考',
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
        return self.transaction_name

    class Meta:
        db_table = 'transaction'
        verbose_name = verbose_name_plural = '収支履歴'