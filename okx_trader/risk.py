"""Pure risk calculations; does not submit or manage orders."""
from decimal import Decimal


def position_size_from_stop(
    risk_usdt: Decimal,
    entry_price: Decimal,
    stop_price: Decimal,
) -> Decimal:
    """Estimate base-asset quantity from quote-currency risk and stop distance.

    This is only a first-pass estimate. OKX swap contract sizing must separately
    convert using the instrument's ctVal/ctMult/ctValCcy and enforce lotSz/minSz.
    Fees, funding, slippage and gaps are not included.
    """
    if any(v <= 0 for v in (risk_usdt, entry_price, stop_price)):
        raise ValueError("All inputs must be positive")
    distance = abs(entry_price - stop_price)
    if distance == 0:
        raise ValueError("Entry and stop prices must differ")
    return risk_usdt / distance
