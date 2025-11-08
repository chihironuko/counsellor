from django.db import models
from moma.constants.choices import WALLET_TYPE
from toma.models.user import User
from django.core.exceptions import ValidationError

class Wallet(models.Model):
    user_id = models.ForeignKey(
        User,
        verbose_name='ユーザーID',
        related_name='wallet',
        on_delete=models.CASCADE
    )

    wallet_name = models.CharField(
        verbose_name= 'ウォレット名',
        max_length=50
    )

    wallet_type = models.IntegerField(
        verbose_name= 'ウォレット種別',
        choices=WALLET_TYPE
    )

    wallet_balance = models.IntegerField(
        verbose_name= '残高',
        default=0
    )

    billing_date = models.IntegerField(
        verbose_name='締め日',
        blank=True,
        null=True
    )

    payment_due_date = models.IntegerField(
        verbose_name='引き落とし日',
        blank=True,
        null=True
    )

    credit_limit = models.IntegerField(
        verbose_name= '限度額',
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
        return self.wallet_name

    class Meta:
        db_table = 'wallet'
        verbose_name = verbose_name_plural = 'ウォレット'

    def clean(self):
        if self.wallet_type == 2 and self.billing_date is None:
            raise ValidationError({'後払い決済は締め日を記載してください'})
        if self.wallet_type == 2 and self.payment_due_date is None:
            raise ValidationError({'後払い決済は引き落とし日を記載してください'})
        if self.wallet_type == 2 and self.credit_limit is None:
            raise ValidationError({'後払い決済は限度額を記載してください'})
        # 99は末日指定
        if self.wallet_type == 2 and not (1 <= self.billing_date <= 28 or self.billing_date == 99):
            raise ValidationError({'締め日は末日(99指定)か、1-28の値を指定してください'})
        if self.wallet_type == 2 and not (1 <= self.payment_due_date <= 28 or self.payment_due_date == 99):
            raise ValidationError({'引き落とし日は末日(99指定)か、1-28の値を指定してください'})