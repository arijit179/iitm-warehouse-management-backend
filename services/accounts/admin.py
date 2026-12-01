from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from services.accounts.models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "role", "is_active", "is_staff")
    fieldsets = DjangoUserAdmin.fieldsets + (("Warehouse", {"fields": ("role",)}),)
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (("Warehouse", {"fields": ("role",)}),)
