
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.core.exceptions import ValidationError
from banking.models import Account

class Command(BaseCommand):
    help = "Демонстрация транзакций с ветвлением: --branch=commit | rollback"

    def add_arguments(self, parser):
        parser.add_argument('--branch', choices=['commit', 'rollback'], default='commit')
        parser.add_argument('--amount', type=int, default=5000)

    def handle(self, *args, **options):
        branch = options['branch']
        amount = options['amount']

        self.stdout.write(self.style.MIGRATE_HEADING(f'Sтарт demo_transactions (branch={branch}, amount={amount})'))

        try:
            with transaction.atomic():
                Account.objects.all().delete()
                a = Account.objects.create_with_initial('Ибрагим (A)', initial_amount=10_000)
                b = Account.objects.create_with_initial('Ибрагим (B)', initial_amount=1_000)

            self.stdout.write(self.style.NOTICE(f'Баланс до перевода: A={a.balance}, B={b.balance}'))

            try:
                msg = Account.transfer(a, b, amount, branch=branch)
                self.stdout.write(self.style.SUCCESS(msg))
            except ValidationError as e:
                self.stdout.write(self.style.ERROR(f'Ожидаемая ошибка/откат: {e}'))

            a.refresh_from_db()
            b.refresh_from_db()
            self.stdout.write(self.style.WARNING(f'Баланс после: A={a.balance}, B={b.balance}'))
        except Exception as e:
            raise CommandError(str(e))
