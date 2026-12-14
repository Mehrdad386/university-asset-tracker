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
    

class Supplier(models.Model):
    name = models.CharField("نام تأمین‌کننده", max_length=150, unique=True)
    phone = models.CharField("تلفن", max_length=15, blank=True)
    address = models.CharField("نشانی", max_length=255, blank=True)
    economic_code = models.CharField("کد اقتصادی", max_length=20, blank=True)

    class Meta:
        verbose_name = "تأمین‌کننده"
        verbose_name_plural = "تأمین‌کنندگان"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Purchase(models.Model):
    supplier = models.ForeignKey(
        Supplier, verbose_name="تأمین‌کننده", on_delete=models.PROTECT, related_name="purchases"
    )
    invoice_number = models.CharField("شماره فاکتور", max_length=50)
    purchase_date = models.DateField("تاریخ خرید")
    seller_name = models.CharField("نام فروشنده", max_length=100, blank=True)
    invoice_file = models.FileField("تصویر فاکتور", upload_to="invoices/", blank=True)

    class Meta:
        verbose_name = "خرید"
        verbose_name_plural = "خریدها"
        ordering = ["-purchase_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["supplier", "invoice_number"], name="unique_invoice_per_supplier"
            ),
        ]

    def __str__(self):
        return f"فاکتور {self.invoice_number} - {self.supplier}"

