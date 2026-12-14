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



class Asset(models.Model):
    class Status(models.TextChoices):
        IN_STORE = "in_store", "موجود در انبار"
        ASSIGNED = "assigned", "تحویل‌شده"
        IN_REPAIR = "in_repair", "در حال تعمیر"
        RETIRED = "retired", "از رده خارج"

    asset_code = models.CharField("کد اموال", max_length=30, unique=True)
    name = models.CharField("نام دارایی", max_length=150, db_index=True)
    category = models.ForeignKey(
        Category, verbose_name="دسته‌بندی", on_delete=models.PROTECT, related_name="assets"
    )
    brand = models.ForeignKey(
        Brand, verbose_name="برند", on_delete=models.PROTECT,
        null=True, blank=True, related_name="assets",
    )
    model_name = models.CharField("مدل", max_length=100, blank=True)
    serial_number = models.CharField("شماره سریال", max_length=100, unique=True, null=True, blank=True)
    description = models.TextField("توضیحات", blank=True)
    purchase = models.ForeignKey(
        Purchase, verbose_name="فاکتور خرید", on_delete=models.PROTECT,
        null=True, blank=True, related_name="assets",
    )
    price = models.DecimalField(
        "قیمت (ریال)", max_digits=14, decimal_places=0,
        null=True, blank=True, validators=[MinValueValidator(0)],
    )
    status = models.CharField(
        "وضعیت", max_length=10, choices=Status.choices, default=Status.IN_STORE, db_index=True
    )
    warehouse = models.ForeignKey(
        Location, verbose_name="انبار دارایی", on_delete=models.PROTECT,
        related_name="stored_assets", limit_choices_to={"kind": Location.Kind.WAREHOUSE},
    )
    location = models.ForeignKey(
        Location, verbose_name="محل فعلی", on_delete=models.PROTECT,
        related_name="assets", blank=True,
        help_text="اگر خالی بماند، انبار دارایی ثبت می‌شود.",
    )
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین ویرایش", auto_now=True)

    class Meta:
        verbose_name = "دارایی"
        verbose_name_plural = "دارایی‌ها"
        ordering = ["asset_code"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0) | models.Q(price__isnull=True),
                name="asset_price_not_negative",
            ),
        ]

    def clean(self):
        if self.warehouse_id and self.warehouse.kind != Location.Kind.WAREHOUSE:
            raise ValidationError({"warehouse": "مکان انتخاب‌شده انبار نیست."})
        in_store = self.status == self.Status.IN_STORE
        if in_store and self.location_id and self.location.kind != Location.Kind.WAREHOUSE:
            raise ValidationError({"location": "دارایی موجود در انبار باید در یک انبار باشد."})

    def save(self, *args, **kwargs):
        if self.location_id is None:
            self.location_id = self.warehouse_id
        self.serial_number = self.serial_number or None
        super().save(*args, **kwargs)

    @property
    def current_assignment(self):
        return self.assignments.filter(returned_at__isnull=True).first()

    def __str__(self):
        return f"{self.asset_code} - {self.name}"