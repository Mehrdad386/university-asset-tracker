from .models import Building, Location


def get_all_buildings():
    return Building.objects.all()


def get_building_locations(building_id):
    return Location.objects.select_related("building").filter(building_id=building_id)


def get_warehouses():
    return Location.objects.select_related("building").filter(kind=Location.Kind.WAREHOUSE)


def get_location_by_id(location_id):
    return Location.objects.select_related("building").filter(pk=location_id).first()