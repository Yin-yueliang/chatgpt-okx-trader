"""Pure risk calculations; does not submit or manage orders."""
from decimal import Decimal, ROUND_DOWN


def position_size_from_stop(
    risk_usdt: Decimal,
    entry_price: Decimal,
    stop_price: Decimal,
    contract_value: Decimal = Decimal("1"),
) -> Decimal:
    """Return base-asset quantity rounded down to contract-value units.

    Caller must separately validate OKX lotSz, minSz, ctVal, ctMult and
    instrument-specific contract semantics before constructing an order.
    """
    values = (risk_usdt, entry_price, stop_price, contract_value)
    if any(v <= 0 for v in values):
        raise ValueError("All inputs must be positive")
    distance = abs(entry_price - stop_price)
    if distance == 0:
        raise ValueError("Entry and stop prices must differ")
    raw_qty = risk_usdt / distance
    return (raw_qty / contract_value).to_integral_value(rounding=ROUND_DOWN) * contract_value
