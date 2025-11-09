from django import forms

from moma.models.wallet import Wallet


class WalletForm(forms.ModelForm):
    class Meta:
        model = Wallet
        fields = [
            "wallet_name",
            "wallet_type",
            "wallet_balance",
            "billing_date",
            "payment_due_date",
            "credit_limit",
        ]
        widgets = {
            "wallet_balance": forms.NumberInput(attrs={"min": 0, "step": 1}),
            "billing_date": forms.NumberInput(
                attrs={"min": 1, "max": 99, "step": 1, "data-allow-extended-max": 28}
            ),
            "payment_due_date": forms.NumberInput(
                attrs={"min": 1, "max": 99, "step": 1, "data-allow-extended-max": 28}
            ),
            "credit_limit": forms.NumberInput(attrs={"min": 0, "step": 1}),
        }
