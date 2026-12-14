from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from locations.models import Location


class Category(models.Model):
    name = models.CharField("نام دسته", max_length=100, unique=True)
    parent = models.ForeignKey(
        "self", verbose_name="دسته والد", on_delete=models.PROTECT,
        null=True, blank=True, related_name="children",
    )

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
    
class Brand(models.Model):
    name = models.CharField("نام برند", max_length=100, unique=True)

    class Meta:
        verbose_name = "برند"
        verbose_name_plural = "برندها"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
