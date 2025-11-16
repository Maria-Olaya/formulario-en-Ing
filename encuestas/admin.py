# encuestas/admin.py
from django.contrib import admin
from .models import Registro

@admin.register(Registro)
class RegistroAdmin(admin.ModelAdmin):
    list_display = ("nombre", "comuna", "carrera", "fecha")
    list_filter = ("comuna", "carrera", "fecha")
    search_fields = ("nombre",)
