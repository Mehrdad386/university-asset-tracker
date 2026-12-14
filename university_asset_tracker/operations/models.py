from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from accounts.models import Department
from assets.models import Asset, Category
from locations.models import Location

USER = settings.AUTH_USER_MODEL

class Assignment(models.Model):
    asset = models.ForeignKey(
        Asset, verbose_name="دارایی", on_delete=models.PROTECT, related_name="assignments"
    )
    user = models.ForeignKey(
        USER, verbose_name="تحویل‌گیرنده (شخص)", on_delete=models.PROTECT,
        null=True, blank=True, related_name="assignments",
    )
    department = models.ForeignKey(
        Department, verbose_name="تحویل‌گیرنده (واحد)", on_delete=models.PROTECT,
        null=True, blank=True, related_name="assignments",
    )
    assigned_by = models.ForeignKey(
        USER, verbose_name="تحویل‌دهنده", on_delete=models.PROTECT,
        related_name="assignments_made", editable=False,
    )
    assigned_at = models.DateTimeField("زمان تحویل", default=timezone.now)
    returned_at = models.DateTimeField("زمان بازگشت", null=True, blank=True)
    note = models.TextField("یادداشت", blank=True)

    class Meta:
        verbose_name = "تحویل دارایی"
        verbose_name_plural = "تحویل‌ها"
        ordering = ["-assigned_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["asset"], condition=Q(returned_at__isnull=True),
                name="one_open_assignment_per_asset",
                violation_error_message="این دارایی الان تحویل کس دیگری است.",
            ),
            models.CheckConstraint(
                condition=Q(user__isnull=False, department__isnull=True)
                | Q(user__isnull=True, department__isnull=False),
                name="assignment_user_xor_department",
                violation_error_message="دقیقاً یکی از «شخص» یا «واحد» را انتخاب کنید.",
            ),
            models.CheckConstraint(
                condition=Q(returned_at__isnull=True) | Q(returned_at__gte=F("assigned_at")),
                name="assignment_return_after_delivery",
            ),
        ]

    def __str__(self):
        return f"{self.asset} ← {self.user or self.department}"



class Repair(models.Model):
    asset = models.ForeignKey(
        Asset, verbose_name="دارایی", on_delete=models.PROTECT, related_name="repairs"
    )
    description = models.TextField("شرح خرابی")
    repair_shop = models.CharField("تعمیرکار / تعمیرگاه", max_length=150, blank=True)
    cost = models.DecimalField("هزینه (ریال)", max_digits=14, decimal_places=0, null=True, blank=True)
    started_at = models.DateTimeField("شروع تعمیر", default=timezone.now)
    finished_at = models.DateTimeField("پایان تعمیر", null=True, blank=True)

    class Meta:
        verbose_name = "تعمیر"
        verbose_name_plural = "تعمیرات"
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["asset"], condition=Q(finished_at__isnull=True),
                name="one_open_repair_per_asset",
                violation_error_message="برای این دارایی یک تعمیر باز وجود دارد.",
            ),
            models.CheckConstraint(
                condition=Q(cost__isnull=True) | Q(cost__gte=0), name="repair_cost_not_negative"
            ),
        ]

    def __str__(self):
        return f"تعمیر {self.asset}"
    
    
class AssetRequest(models.Model):
    class Kind(models.TextChoices):
        BORROW = "borrow", "درخواست تحویل"
        RETURN = "return", "درخواست بازگرداندن"
        DAMAGE = "damage", "اعلام خرابی"

    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار بررسی"
        APPROVED = "approved", "تأیید شده"
        REJECTED = "rejected", "رد شده"

    requester = models.ForeignKey(
        USER, verbose_name="درخواست‌دهنده", on_delete=models.PROTECT, related_name="requests"
    )
    kind = models.CharField("نوع درخواست", max_length=10, choices=Kind.choices)
    asset = models.ForeignKey(
        Asset, verbose_name="دارایی", on_delete=models.PROTECT,
        null=True, blank=True, related_name="requests",
    )
    category = models.ForeignKey(
        Category, verbose_name="دسته مورد نیاز", on_delete=models.PROTECT,
        null=True, blank=True, related_name="requests",
    )
    description = models.TextField("توضیحات", blank=True)
    status = models.CharField(
        "وضعیت", max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    response = models.TextField("پاسخ مسئول", blank=True)
    reviewed_by = models.ForeignKey(
        USER, verbose_name="بررسی‌کننده", on_delete=models.PROTECT,
        null=True, blank=True, related_name="reviewed_requests",
    )
    reviewed_at = models.DateTimeField("زمان بررسی", null=True, blank=True)
    created_at = models.DateTimeField("زمان ثبت", auto_now_add=True)

    class Meta:
        verbose_name = "درخواست"
        verbose_name_plural = "درخواست‌ها"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(asset__isnull=False) | Q(kind="borrow", category__isnull=False),
                name="request_has_a_target",
                violation_error_message="دارایی (یا برای درخواست تحویل، دسته) را مشخص کنید.",
            ),
        ]

    def clean(self):
        if self.kind in (self.Kind.RETURN, self.Kind.DAMAGE) and self.asset_id and self.requester_id:
            holds_it = Assignment.objects.filter(
                asset_id=self.asset_id, user_id=self.requester_id, returned_at__isnull=True
            ).exists()
            if not holds_it:
                raise ValidationError("این دارایی در حال حاضر تحویل این کاربر نیست.")

    def __str__(self):
        return f"{self.get_kind_display()} - {self.requester}"



class AssetHistory(models.Model):
    class Action(models.TextChoices):
        CREATED = "created", "ثبت دارایی"
        ASSIGNED = "assigned", "تحویل"
        RETURNED = "returned", "بازگشت"
        MOVED = "moved", "جابه‌جایی"
        REPAIR_STARTED = "repair_started", "ارسال به تعمیر"
        REPAIR_FINISHED = "repair_finished", "پایان تعمیر"
        RETIRED = "retired", "از رده خارج"

    asset = models.ForeignKey(
        Asset, verbose_name="دارایی", on_delete=models.CASCADE, related_name="history"
    )
    action = models.CharField("رویداد", max_length=20, choices=Action.choices)
    from_status = models.CharField("وضعیت قبل", max_length=10, choices=Asset.Status.choices, blank=True)
    to_status = models.CharField("وضعیت بعد", max_length=10, choices=Asset.Status.choices)
    from_location = models.ForeignKey(
        Location, verbose_name="از مکان", on_delete=models.PROTECT,
        null=True, blank=True, related_name="+",
    )
    to_location = models.ForeignKey(
        Location, verbose_name="به مکان", on_delete=models.PROTECT, related_name="+"
    )
    performed_by = models.ForeignKey(
        USER, verbose_name="انجام‌دهنده", on_delete=models.PROTECT, related_name="+"
    )
    note = models.CharField("توضیح", max_length=255, blank=True)
    created_at = models.DateTimeField("زمان", auto_now_add=True)

    class Meta:
        verbose_name = "سابقه"
        verbose_name_plural = "تاریخچه دارایی‌ها"
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.asset} - {self.get_action_display()}"