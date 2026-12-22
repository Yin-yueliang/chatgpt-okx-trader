import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path

spec = importlib.util.spec_from_file_location("okx_cli", Path(__file__).resolve().parents[1] / "trader-okx" / "cli.py")
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


class Sizing(unittest.TestCase):
    def setUp(self):
        self.meta = dict(instId="BTC-USDT-SWAP", ctType="linear", settleCcy="USDT",
                         ctValCcy="BTC", ctVal="0.01", lotSz="1", minSz="1")

    def test_risk_and_margin(self):
        p = cli.size(self.meta, "buy", 100, 90, 1000, 100, 1, 2)
        self.assertEqual(Decimal(p["contracts"]), 100)
        self.assertLessEqual(Decimal(p["estimated_stop_loss_usdt"]), 10)
        self.assertLessEqual(Decimal(p["estimated_margin_usdt"]), 100)

    def test_invalid(self):
        for side, stop, risk, lev in [("buy", 110, 1, 2), ("sell", 90, 1, 2),
                                     ("buy", 90, 3, 2), ("buy", 90, 1, 4)]:
            with self.assertRaises(ValueError):
                cli.size(self.meta, side, 100, stop, 1000, 100, risk, lev)
