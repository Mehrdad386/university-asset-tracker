from django.db.models import Count, Q, Sum

from .models import Asset, Brand, Category, Purchase, Supplier


def get_all_categories():
    return Category.objects.select_related("parent")


def get_subcategories(category_id):
    return Category.objects.filter(parent_id=category_id)


def get_all_brands():
    return Brand.objects.all()


def get_all_suppliers():
    return Supplier.objects.all()


def get_supplier_purchases(supplier_id):
    return Purchase.objects.select_related("supplier").filter(supplier_id=supplier_id)


def get_all_assets():
    return Asset.objects.select_related("category", "brand", "location__building")


def get_asset_by_code(asset_code):
    return get_all_assets().filter(asset_code=asset_code).first()


def get_assets_by_status(status):
    return get_all_assets().filter(status=status)


def get_assets_in_location(location_id):
    return get_all_assets().filter(location_id=location_id)


def search_assets(text="", category_id=None, status=None):
    """search and filter"""
    assets = get_all_assets()
    if text:
        assets = assets.filter(
            Q(name__icontains=text)
            | Q(asset_code__icontains=text)
            | Q(serial_number__icontains=text)
        )
    if category_id:
        assets = assets.filter(category_id=category_id)
    if status:
        assets = assets.filter(status=status)
    return assets


def suggest_assets(text):
    """3 suggestions while searching"""
    return search_assets(text)[:3] if text else Asset.objects.none()


def count_assets_by_status():
    """number of assets in each situation"""
    return Asset.objects.values("status").annotate(total=Count("id")).order_by("status")


def get_total_asset_value():
    """number of active assets"""
    active = Asset.objects.exclude(status=Asset.Status.RETIRED)
    return active.aggregate(total=Sum("price"))["total"] or 0