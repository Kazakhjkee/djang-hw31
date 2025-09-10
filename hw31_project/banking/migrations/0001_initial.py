
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Account',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('owner', models.CharField(max_length=120, verbose_name='Владелец')),
                ('balance', models.IntegerField(default=0, verbose_name='Баланс (тенге)')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активен')),
            ],
            options={'verbose_name': 'Счёт', 'verbose_name_plural': 'Счета'},
        ),
        migrations.CreateModel(
            name='Transaction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.IntegerField(verbose_name='Сумма (+/-)')),
                ('kind', models.CharField(choices=[('DEPOSIT', 'Пополнение'), ('WITHDRAW', 'Списание')], max_length=8, verbose_name='Тип')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Когда')),
                ('comment', models.CharField(blank=True, default='', max_length=255, verbose_name='Комментарий')),
                ('account', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='transactions', to='banking.account')),
            ],
            options={'verbose_name': 'Транзакция', 'verbose_name_plural': 'Транзакции', 'ordering': ['-created_at']},
        ),
    ]
