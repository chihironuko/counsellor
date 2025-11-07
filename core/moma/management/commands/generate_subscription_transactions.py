from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction as db_transaction
from django.utils import timezone

from moma.models import Subscription, Transaction


SUBSCRIPTION_TAG_TEMPLATE = "[subscription:{id}]"


class Command(BaseCommand):
    help = "Generate Transaction records for due subscriptions"

    def handle(self, *args, **options):
        today = timezone.localdate()
        created_total = 0

        subscriptions = Subscription.objects.filter(deleted_at__isnull=True)
        if not subscriptions.exists():
            self.stdout.write("No active subscriptions found.")
            return

        for sub in subscriptions:
            with db_transaction.atomic():
                created = self._process_subscription(sub, today)
                created_total += created
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Subscription {sub.id}: created {created} transaction(s)."
                        )
                    )

        self.stdout.write(self.style.SUCCESS(f"Total transactions created: {created_total}"))

    # ----------------------------- helpers -----------------------------
    def _process_subscription(self, sub: Subscription, today: date) -> int:
        if not sub.initial_billing_date:
            return 0

        start_date = sub.initial_billing_date.date()
        if start_date > today:
            return 0

        tag = SUBSCRIPTION_TAG_TEMPLATE.format(id=sub.id)
        last_tx = (
            Transaction.objects
            .filter(user_id=sub.user_id, remarks__contains=tag)
            .order_by("-transaction_date")
            .first()
        )

        if last_tx:
            last_date = last_tx.transaction_date.date()
            next_due = self._next_due_date(sub, last_date)
        else:
            next_due = start_date

        created = 0
        guard = 0
        while next_due and next_due <= today:
            tx_datetime = self._combine_with_initial_time(sub, next_due)
            self._create_transaction(sub, tx_datetime, tag)
            created += 1
            guard += 1
            if guard > 366:  # Safety to avoid infinite loops
                break
            next_due = self._next_due_date(sub, next_due)

        return created

    def _combine_with_initial_time(self, sub: Subscription, due_date: date) -> datetime:
        initial_dt = sub.initial_billing_date
        time_part = initial_dt.timetz()
        combined = datetime.combine(due_date, time_part)
        if timezone.is_naive(combined):
            return timezone.make_aware(combined, timezone.get_current_timezone())
        return combined

    def _next_due_date(self, sub: Subscription, from_date: date) -> date | None:
        cycle = sub.billing_cycle_type

        if cycle == 0:
            interval = sub.billing_daily_cycle or 0
            if interval <= 0:
                return None
            return from_date + timedelta(days=interval)

        if cycle in (1, 2):
            interval = sub.billing_monthly_cycle or 0
            if interval <= 0:
                interval = 1
            target_year, target_month = self._add_months(from_date.year, from_date.month, interval)
            if cycle == 1:
                last_day = calendar.monthrange(target_year, target_month)[1]
                return date(target_year, target_month, last_day)
            return date(target_year, target_month, 1)

        if cycle == 3:
            day = sub.billing_date or from_date.day
            target_year, target_month = self._add_months(from_date.year, from_date.month, 1)
            return date(target_year, target_month, day)

        return None

    def _add_months(self, year: int, month: int, delta: int) -> tuple[int, int]:
        total = (year * 12 + (month - 1)) + delta
        new_year = total // 12
        new_month = total % 12 + 1
        return new_year, new_month

    def _create_transaction(self, sub: Subscription, tx_datetime: datetime, tag: str) -> None:
        amount = int(sub.subscription_amount)
        category = sub.category_id
        wallet = sub.wallet_id
        user = sub.user_id

        deposit_amount = None
        withdrawal_amount = amount

        category_types = tuple((category.category_type or [])) if category else ()
        if 0 in category_types and 1 not in category_types:
            deposit_amount = amount
            withdrawal_amount = None
        elif 0 in category_types and 1 in category_types:
            # Fall back to expense
            withdrawal_amount = amount

        base_balance = getattr(wallet, "wallet_balance", 0) or 0
        new_balance = int(base_balance)
        if deposit_amount:
            new_balance += deposit_amount
        if withdrawal_amount:
            new_balance -= withdrawal_amount

        Transaction.objects.create(
            user_id=user,
            wallet_id=wallet,
            transaction_date=tx_datetime,
            transaction_name=sub.subscription_name,
            category_id=category,
            deposit_amount=deposit_amount,
            withdrawal_amount=withdrawal_amount,
            account_balance=new_balance,
            remarks=f"{tag} 定期収支自動登録",
        )
