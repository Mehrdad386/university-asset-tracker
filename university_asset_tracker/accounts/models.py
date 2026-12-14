from django.db import models
from django.contrib.auth.models import AbstractUser


class Department(models.Model):
    name = models.CharField("نام واحد", max_length=150, unique=True)
    code = models.CharField("کد واحد", max_length=20, unique=True)
    
    class Meta:
        verbose_name = "واحد سازمانی"
        verbose_name_plural = "واحدهای سازمانی"
        ordering = ["name"]
    
    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "مدیرسامانه"
        MANAGER = "manager", "مسئول بخش"
        STAFF = "staff", "کاربر عادی"
    
    personnel_code = models.CharField("کد پرسنلی", max_length=20, unique=True, null=True, blank=True)
    phone = models.CharField("تلفن", max_length=15, blank=True)
    role = models.CharField("نقش", max_length=10, choices=Role.choices, default=Role.STAFF)
    department = models.ForeignKey(
        Department, verbose_name="واحد سازمانی", on_delete=models.PROTECT,
        null=True, blank=True, related_name="members",
    )

    class Meta(AbstractUser.Meta):
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def save(self, *args, **kwargs):
        self.personnel_code = self.personnel_code or None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_full_name() or self.username