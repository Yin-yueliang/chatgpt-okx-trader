import unittest
from decimal import Decimal
from okx_trader.risk import position_size_from_stop


class PositionSizeTests(unittest.TestCase):
    def test_sizes_position_from_stop_distance(self):
        qty = position_size_from_stop(
            Decimal("0.20"), Decimal("100"), Decimal("98"), Decimal("1")
        )
        self.assertEqual(qty, Decimal("0.1"))

    def test_rejects_equal_entry_and_stop(self):
        with self.assertRaises(ValueError):
            position_size_from_stop(
                Decimal("0.20"), Decimal("100"), Decimal("100")
            )


if __name__ == "__main__":
    unittest.main()
