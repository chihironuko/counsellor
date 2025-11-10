from django.db import models
from toma.models.user import User
from moma.models import wallet, transaction_category
from moma.constants.choices import INCOME_CATEGORY
from django.core.exceptions import ValidationError


class Transaction(models.Model):
    user_id = models.ForeignKey(
        User,
        verbose_name='ユーザーID',
        related_name='transaction',
        on_delete=models.CASCADE,
    )

    # 振替元ウォレット（通常のウォレット）
    wallet_id = models.ForeignKey(
        'wallet',
        verbose_name='ウォレット',
        related_name='transaction',
        on_delete=models.CASCADE,
    )

    # 振替先ウォレット（振替時のみ指定）
    to_wallet = models.ForeignKey(
        'wallet',
        verbose_name='振替先ウォレット',
        related_name='incoming_transfers',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        help_text='振替時のみ指定します。',
    )

    transaction_date = models.DateTimeField(
        verbose_name='取引日',
        max_length=50,
    )

    transaction_name = models.CharField(
        verbose_name='取引名称',
        max_length=100,
    )

    category_id = models.ForeignKey(
        'transactioncategory',
        verbose_name='収支カテゴリ',
        related_name='transaction',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )

    income_category = models.IntegerField(
        verbose_name='所得分類',
        choices=INCOME_CATEGORY,
        blank=True,
        null=True,
    )

    deposit_amount = models.IntegerField(
        verbose_name='入金額',
        blank=True,
        null=True,
    )

    withdrawal_amount = models.IntegerField(
        verbose_name='出金額',
        blank=True,
        null=True,
    )

    account_balance = models.IntegerField(
        verbose_name='取引後残高',
    )

    remarks = models.TextField(
        verbose_name='備考',
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(
        verbose_name='登録日時',
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        verbose_name='更新日時',
        auto_now=True,
        blank=True,
        null=True,
    )

    deleted_at = models.DateTimeField(
        verbose_name='削除日時',
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.transaction_name

    class Meta:
        db_table = 'transaction'
        verbose_name = verbose_name_plural = '収支履歴'

    def clean(self):
        # 収支カテゴリの収支分類に応じて所得分類の必須/禁止を制御
        cat = getattr(self, 'category_id', None)
        types = getattr(cat, 'category_type', None)
        has_income = False
        if types is not None:
            try:
                has_income = 0 in types
            except Exception:
                has_income = False
        if has_income and self.income_category is None:
            raise ValidationError({'income_category': '所得分類は必須です。'})
        if not has_income:
            # 収入ではないカテゴリでは所得分類は保持しない
            self.income_category = None

        # 入金と出金いずれかは必ず必須
        if not (self.deposit_amount is not None) and not (self.withdrawal_amount is not None):
            raise ValidationError('入金/出金のいずれかは必須です。')