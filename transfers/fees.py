from decimal import ROUND_HALF_UP, Decimal

FEE_RATE = Decimal("0.03")      # 3%
MINIMUM_FEE = Decimal("2.00")   # USD
CENT = Decimal("0.01")


def calculate_fee(amount: Decimal) -> Decimal:
    """Return 3% of the amount, rounded to cents, and never less than USD 2.00."""
    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MINIMUM_FEE)
