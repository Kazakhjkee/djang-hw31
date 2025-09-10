
from django.db import models, transaction
from django.core.exceptions import ValidationError
from .managers import AccountManager, AccountQuerySet

class Account(models.Model):
    owner = models.CharField('Владелец', max_length=120)
    balance = models.IntegerField('Баланс (тенге)', default=0)
    is_active = models.BooleanField('Активен', default=True)

    # Подключаем кастомный менеджер/QuerySet
    objects = AccountManager()
    qs = AccountQuerySet.as_manager()

    class Meta:
        verbose_name = 'Счёт'
        verbose_name_plural = 'Счета'

    def __str__(self):
        return f"#{self.id} {self.owner} — {self.balance} ₸"

    def deposit(self, amount: int, comment: str = ''):
        if amount <= 0:
            raise ValidationError('Сумма пополнения должна быть > 0')
        Transaction.objects.create(account=self, amount=amount, kind=Transaction.Kind.DEPOSIT, comment=comment)
        self.balance += amount
        self.save(update_fields=['balance'])

    def withdraw(self, amount: int, comment: str = ''):
        if amount <= 0:
            raise ValidationError('Сумма списания должна быть > 0')
        if self.balance < amount:
            raise ValidationError('Недостаточно средств')
        Transaction.objects.create(account=self, amount=-amount, kind=Transaction.Kind.WITHDRAW, comment=comment)
        self.balance -= amount
        self.save(update_fields=['balance'])

    @classmethod
    def transfer(cls, from_acct:'Account', to_acct:'Account', amount:int, branch:str):
        """
        Пример ветвления логики с транзакцией:
          - branch='commit'  — перевод успешен
          - branch='rollback' — демонстративная ошибка и ОТМЕНА транзакции
        """
        if amount <= 0:
            raise ValidationError('Сумма перевода должна быть > 0')
        with transaction.atomic():
            sid = transaction.savepoint()
            try:
                from_acct.withdraw(amount, comment=f'Перевод -> {to_acct.id}')
                to_acct.deposit(amount, comment=f'Перевод от {from_acct.id}')
                if branch == 'rollback':
                    # Индуцируем ошибку во «ветке» для демонстрации отката
                    raise ValidationError('Искусственная ошибка: откатываем перевод')
                # фиксация транзакции в ветке commit
                transaction.savepoint_commit(sid)
                return 'Перевод выполнен (commit)'
            except Exception as e:
                # Откат — ключевая часть задания
                transaction.savepoint_rollback(sid)
                raise


class Transaction(models.Model):
    class Kind(models.TextChoices):
        DEPOSIT = 'DEPOSIT', 'Пополнение'
        WITHDRAW = 'WITHDRAW', 'Списание'

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    amount = models.IntegerField('Сумма (+/-)')
    kind = models.CharField('Тип', max_length=8, choices=Kind.choices)
    created_at = models.DateTimeField('Когда', auto_now_add=True)
    comment = models.CharField('Комментарий', max_length=255, blank=True, default='')

    class Meta:
        verbose_name = 'Транзакция'
        verbose_name_plural = 'Транзакции'
        ordering = ['-created_at']

    def __str__(self):
        sign = '+' if self.amount >= 0 else ''
        return f"[{self.get_kind_display()}] {sign}{self.amount} ₸ для сч. {self.account_id}"
