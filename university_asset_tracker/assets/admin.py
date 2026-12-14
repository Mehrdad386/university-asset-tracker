from django.contrib import admin

from .models import Asset, Brand, Category, Purchase, Supplier

admin.site.register([Category, Brand, Supplier])


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ["invoice_number", "supplier", "purchase_date"]
    list_filter = ["supplier"]


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ["asset_code", "name", "category", "status", "location"]
    list_filter = ["status", "category", "warehouse"]
    search_fields = ["asset_code", "name", "serial_number"]