from django.db import models
from moma.constants.choices import BILLING_CYCLE_TYPE
from toma.models.user import User
from moma.models import wallet, transaction_category
from django.core.exceptions import ValidationError

class Subscription(models.Model):
    user_id = models.ForeignKey(
        User,
        verbose_name='ユーザーID',
        related_name='subscription',
        on_delete=models.CASCADE
    )

    # ウォレットが消えた時、再設定できるようにSET_NULLにしたいが、そうなったときに再設定する方法を思いつかなかったので一旦CASCADE
    wallet_id = models.ForeignKey(
        'wallet',
        verbose_name='支払方法',
        related_name='subscription',
        on_delete=models.CASCADE
    )

    category_id = models.ForeignKey(
        'transactioncategory',
        verbose_name='収支カテゴリ',
        related_name='subscription',
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    subscription_name = models.CharField(
        verbose_name='定期支出名',
        max_length=50
    )

    subscription_amount = models.IntegerField(
        verbose_name='定期支出金額'
    )

    # N日ごと、月末、月初、毎月同日
    billing_cycle_type = models.IntegerField(
        verbose_name='請求間隔分類',
        choices=BILLING_CYCLE_TYPE
    )

    # 支払いが月末/月初の場合に必須
    billing_monthly_cycle = models.IntegerField(
        verbose_name='月間請求間隔',
        blank=True,
        null=True
    )

    # 支払いがN日毎の場合に入力
    billing_daily_cycle = models.IntegerField(
        verbose_name='日数請求間隔',
        blank=True,
        null=True
    )

    # 毎月同日の場合に入力(1-28のみ)
    billing_date = models.IntegerField(
        verbose_name='請求日',
        blank=True,
        null=True
    )

    initial_billing_date = models.DateTimeField(
        verbose_name='初回請求日'
    )

    subscribe_status = models.BooleanField(
        verbose_name='支払い状態',
        default=True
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
        return self.subscription_name

    class Meta:
        db_table = 'subscription'
        verbose_name = verbose_name_plural = '定期支出'

    def clean(self):
        cycle = self.billing_cycle_type
        monthly_cycle = self.billing_monthly_cycle
        daily_cycle = self.billing_daily_cycle
        billing_date = self.billing_date

        if cycle == 0 and (daily_cycle is None or monthly_cycle is not None or billing_date is not None):
            raise ValidationError("請求間隔分類がN日毎の場合、日数請求間隔のみを入力してください")
        if cycle in (1, 2) and (monthly_cycle is None or daily_cycle is not None or billing_date is not None):
            raise ValidationError("請求間隔分類が月末/月初の場合、月間請求間隔のみを入力してください")
        if cycle == 3 and ((billing_date is None or not (1 <= billing_date <= 28)) or (daily_cycle is not None or monthly_cycle is not None)):
            raise ValidationError("請求間隔分類が毎月同日の場合、1-28の請求日を入力してください")
