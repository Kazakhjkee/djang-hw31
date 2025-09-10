
from django.contrib import admin
from .models import Account, Transaction

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('id', 'owner', 'balance', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('owner',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'account', 'amount', 'kind', 'created_at', 'comment')
    list_filter = ('kind', 'created_at')
    search_fields = ('comment',)
