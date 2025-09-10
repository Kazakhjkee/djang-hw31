
from django.contrib import admin
from django.urls import path
from banking.views import demo_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('demo/<str:branch>/', demo_view, name='demo-view'),
]
