
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Account

@require_GET
def demo_view(request, branch: str):
    """HTTP-демо: /demo/commit/ или /demo/rollback/
    Создаёт 2 счета и делает перевод с ветвлением.
    """
    try:
        with transaction.atomic():
            # Чистый старт для повторных прогонов
            Account.objects.all().delete()

            a = Account.objects.create_with_initial('Ибрагим (A)', initial_amount=10_000)
            b = Account.objects.create_with_initial('Ибрагим (B)', initial_amount=1_000)

        # Ветвящаяся логика перевода
        msg = Account.transfer(a, b, 5_000, branch=branch)
        data = {
            "status": "ok",
            "message": msg,
            "A_balance": a.balance,
            "B_balance": b.balance,
        }
        return JsonResponse(data, status=200)
    except ValidationError as e:
        return JsonResponse({"status": "error", "error": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"status": "error", "error": str(e)}, status=400)
