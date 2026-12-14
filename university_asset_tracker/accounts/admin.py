from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Department, User


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name", "code"]
    search_fields = ["name", "code"]


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ["username", "first_name", "last_name", "role", "department"]
    list_filter = ["role", "department"]
    fieldsets = UserAdmin.fieldsets + (
        ("اطلاعات دانشگاهی", {"fields": ("personnel_code", "phone", "role", "department")}),
    )