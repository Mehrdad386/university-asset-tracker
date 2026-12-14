from django.db import models

class Building(models.Model):
    name = models.CharField("نام ساختمان", max_length=100, unique=True)
    address = models.CharField("نشانی", max_length=255, blank=True)

    class Meta:
        verbose_name = "ساختمان"
        verbose_name_plural = "ساختمان‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name