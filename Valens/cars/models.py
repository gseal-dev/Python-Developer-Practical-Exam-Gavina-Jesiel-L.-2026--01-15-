from decimal import Decimal
from django.db import models, transaction

GAP = Decimal(1024)
MIN_GAP = Decimal("0.0000000001")

class Car(models.Model):
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=32, db_index=True)
    sort_key = models.DecimalField(max_digits=30, decimal_places=10, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_key", "id"]

    def __str__(self) -> str:
        return f"{self.name} ({self.color})"

class OrderingService:
    @staticmethod
    def next_sort_key() -> Decimal:
        last = Car.objects.order_by("-sort_key").values_list("sort_key", flat=True).first()
        return (last or Decimal(0)) + GAP

    @classmethod
    def move_before(cls, car: Car, target: Car | None) -> Car:
        with transaction.atomic():
            car = Car.objects.select_for_update().get(pk=car.pk)
            if target:
                cars = list(Car.objects.order_by("sort_key", "id"))
                idx = next((i for i, c in enumerate(cars) if c.pk == target.pk), None)
                prev_key = cars[idx - 1].sort_key if idx > 0 else None
                next_key = cars[idx].sort_key
            else:
                prev_key = Car.objects.order_by("-sort_key").first().sort_key if Car.objects.exists() else None
                next_key = None
            new_key = cls._mid_key(prev_key, next_key)
            car.sort_key = new_key
            car.save()
            return car

    @classmethod
    def move_after(cls, car: Car, target: Car | None) -> Car:
        with transaction.atomic():
            car = Car.objects.select_for_update().get(pk=car.pk)
            if target:
                cars = list(Car.objects.order_by("sort_key", "id"))
                idx = next((i for i, c in enumerate(cars) if c.pk == target.pk), None)
                prev_key = cars[idx].sort_key
                next_key = cars[idx + 1].sort_key if idx + 1 < len(cars) else None
            else:
                prev_key = None
                next_key = Car.objects.order_by("sort_key").first().sort_key if Car.objects.exists() else None
            new_key = cls._mid_key(prev_key, next_key)
            car.sort_key = new_key
            car.save()
            return car

    @staticmethod
    def _mid_key(prev_key: Decimal | None, next_key: Decimal | None) -> Decimal:
        if prev_key is None and next_key is None:
            return GAP
        if prev_key is None:
            return next_key - GAP
        if next_key is None:
            return prev_key + GAP
        gap = next_key - prev_key
        if gap <= MIN_GAP:
            raise Exception("No gap left, need to rebalance")
        return prev_key + (gap / 2)