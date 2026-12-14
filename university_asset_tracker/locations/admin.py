from django.contrib import admin

from .models import Building, Location


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ["name", "address"]
    search_fields = ["name"]


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ["__str__", "kind", "building", "floor", "room_number"]
    list_filter = ["kind", "building"]