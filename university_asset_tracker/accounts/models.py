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
