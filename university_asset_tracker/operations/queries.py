from .models import AssetHistory, AssetRequest, Assignment, Repair


def get_open_assignments():
    return Assignment.objects.select_related("asset", "user", "department").filter(
        returned_at__isnull=True
    )


def get_user_assets(user_id):
    """all assets which are owned by this user"""
    return get_open_assignments().filter(user_id=user_id)


def get_asset_assignments(asset_id):
    """all assignments of each asset"""
    return Assignment.objects.select_related("user", "department").filter(asset_id=asset_id)


def get_asset_repairs(asset_id):
    return Repair.objects.filter(asset_id=asset_id)


def get_open_repairs():
    return Repair.objects.select_related("asset").filter(finished_at__isnull=True)


def get_pending_requests():
    return AssetRequest.objects.select_related("requester", "asset", "category").filter(
        status=AssetRequest.Status.PENDING
    )


def get_user_requests(user_id):
    return AssetRequest.objects.select_related("asset", "category").filter(requester_id=user_id)


def get_asset_history(asset_id):
    return AssetHistory.objects.select_related(
        "performed_by", "from_location", "to_location"
    ).filter(asset_id=asset_id)