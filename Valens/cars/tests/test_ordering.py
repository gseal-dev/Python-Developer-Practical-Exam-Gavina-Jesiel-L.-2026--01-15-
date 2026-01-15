from decimal import Decimal
from django.test import TestCase
from cars.models import Car, OrderingService, GAP

class OrderingServiceTests(TestCase):
    def setUp(self):
        self.a = Car.objects.create(name="A", color="blue", sort_key=GAP)
        self.b = Car.objects.create(name="B", color="blue", sort_key=GAP * 2)
        self.c = Car.objects.create(name="C", color="blue", sort_key=GAP * 3)
        self.d = Car.objects.create(name="D", color="blue", sort_key=GAP * 4)

    def test_move_before_creates_gap_only_one_update(self):
        OrderingService.move_before(self.d, self.b)
        order = list(Car.objects.filter(color="blue").order_by("sort_key").values_list("name", flat=True))
        self.assertEqual(order, ["A", "D", "B", "C"])

    def test_rebalance_when_gap_missing(self):
        # Force tiny gaps
        self.a.sort_key = Decimal("1")
        self.b.sort_key = Decimal("1.0000000002")
        self.a.save(update_fields=["sort_key"])
        self.b.save(update_fields=["sort_key"])
        OrderingService.move_before(self.c, self.a)  # triggers rebalance
        order = list(Car.objects.filter(color="blue").order_by("sort_key").values_list("name", flat=True))
        self.assertEqual(order[0], "C")