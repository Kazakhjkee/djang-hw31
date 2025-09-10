
from django.db import models

class AccountQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def with_min_balance(self, amount):
        return self.filter(balance__gte=amount)

class AccountManager(models.Manager):
    def get_queryset(self):
        # Подмешиваем наш кастомный QuerySet
        return AccountQuerySet(self.model, using=self._db)

    # Пример менеджера: создаём счёт с начальными средствами
    def create_with_initial(self, owner, initial_amount: int = 0):
        acct = self.model(owner=owner, balance=0, is_active=True)
        acct.save()
        if initial_amount:
            from .models import Transaction
            Transaction.objects.create(
                account=acct,
                amount=initial_amount,
                kind=Transaction.Kind.DEPOSIT,
                comment="Начисление при создании счёта"
            )
            acct.balance += initial_amount
            acct.save(update_fields=["balance"])
        return acct
