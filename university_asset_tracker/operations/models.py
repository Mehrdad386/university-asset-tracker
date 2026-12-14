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

