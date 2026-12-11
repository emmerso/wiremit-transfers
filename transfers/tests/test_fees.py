from decimal import Decimal
from unittest import TestCase

from transfers.fees import calculate_fee


class CalculateFeeTests(TestCase):
    def test_cases_from_the_brief(self):
        cases = [
            ("10.00", "2.00"),
            ("50.00", "2.00"),
            ("66.67", "2.00"),
            ("100.00", "3.00"),
            ("1000.00", "30.00"),
        ]
        for amount, expected in cases:
            with self.subTest(amount=amount):
                self.assertEqual(calculate_fee(Decimal(amount)), Decimal(expected))

    def test_keeps_cents_and_rounds_half_up(self):
        # 3% of 150.50 is 4.515, which rounds up to 4.52
        self.assertEqual(calculate_fee(Decimal("150.50")), Decimal("4.52"))
