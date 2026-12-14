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
    
    
class Location(models.Model):
    class Kind(models.TextChoices):
        WAREHOUSE = "warehouse", "انبار"
        OFFICE = "office", "اتاق اداری"
        CLASSROOM = "classroom", "کلاس"
        LAB = "lab", "آزمایشگاه"
        OTHER = "other", "سایر"

    building = models.ForeignKey(
        Building, verbose_name="ساختمان", on_delete=models.PROTECT, related_name="locations"
    )
    floor = models.SmallIntegerField("طبقه", default=0)
    room_number = models.CharField("شماره اتاق", max_length=20)
    title = models.CharField("عنوان", max_length=100, blank=True)
    kind = models.CharField("نوع", max_length=10, choices=Kind.choices, default=Kind.OFFICE)

    class Meta:
        verbose_name = "مکان"
        verbose_name_plural = "مکان‌ها"
        ordering = ["building__name", "floor", "room_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["building", "floor", "room_number"], name="unique_room_in_building"
            ),
        ]

    def __str__(self):
        name = self.title or self.get_kind_display()
        return f"{name} ({self.building}، طبقه {self.floor}، اتاق {self.room_number})"