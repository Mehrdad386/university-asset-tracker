from django.contrib import admin

from .models import AssetHistory, AssetRequest, Assignment, Repair


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ["asset", "user", "department", "assigned_at", "returned_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.assigned_by = request.user  # کاربری که الان وارد شده
        super().save_model(request, obj, form, change)


@admin.register(Repair)
class RepairAdmin(admin.ModelAdmin):
    list_display = ["asset", "repair_shop", "started_at", "finished_at", "cost"]


@admin.register(AssetRequest)
class AssetRequestAdmin(admin.ModelAdmin):
    list_display = ["requester", "kind", "asset", "status", "created_at"]
    list_filter = ["status", "kind"]


@admin.register(AssetHistory)
class AssetHistoryAdmin(admin.ModelAdmin):
    list_display = ["created_at", "asset", "action", "performed_by"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False