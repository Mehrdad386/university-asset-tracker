from .models import Department, User


def get_all_departments():
    return Department.objects.all()


def get_department_by_code(code):
    return Department.objects.filter(code=code).first()


def get_all_users():
    return User.objects.select_related("department").order_by("username")


def get_users_by_role(role):
    return get_all_users().filter(role=role)


def get_department_members(department_id):
    return get_all_users().filter(department_id=department_id)