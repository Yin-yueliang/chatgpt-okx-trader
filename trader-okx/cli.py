#!/usr/bin/env python3
"""OKX public scanner and isolated USDT swap demo proposals."""
import argparse
import json
import os
import re
import sys
import urllib.request
from decimal import Decimal, ROUND_DOWN

BASE = "https://www.okx.com"


def public(path):
    with urllib.request.urlopen(BASE + path, timeout=15) as response:
        data = json.load(response)
    if data.get("code") != "0":
        raise ValueError("OKX public request failed")
    return data["data"]


def number(value):
    n = Decimal(str(value))
    if not n.is_finite() or n <= 0:
        raise ValueError("expected a positive finite number")
    return n


def instrument_id(value):
    if not re.fullmatch(r"[A-Z0-9]+-USDT-SWAP", value):
        raise ValueError("only USDT perpetual swaps are supported")
    return value


def instruments():
    return {x["instId"]: x for x in public("/api/v5/public/instruments?instType=SWAP")
            if x.get("state") == "live" and x.get("ctType") == "linear"
            and x.get("settleCcy") == "USDT" and x["instId"].endswith("-USDT-SWAP")}


def scan():
    allowed = instruments()
    rows = []
    for t in public("/api/v5/market/tickers?instType=SWAP"):
        if t["instId"] not in allowed:
            continue
        try:
            last, opening = number(t["last"]), number(t["open24h"])
            rows.append({"instrument": t["instId"], "last": str(last),
                         "change_24h_pct": str(((last / opening - 1) * 100).quantize(Decimal("0.01"))),
                         "volume_usdt_approx": str(number(t["volCcy24h"]) * last)})
        except (ValueError, ArithmeticError):
            continue
    return sorted(rows, key=lambda x: Decimal(x["change_24h_pct"]), reverse=True)


def size(meta, side, entry, stop, equity, available, risk_pct, leverage):
    entry, stop, equity, available, risk_pct, leverage = map(
        number, (entry, stop, equity, available, risk_pct, leverage))
    if side not in ("buy", "sell") or (side == "buy" and stop >= entry) or (side == "sell" and stop <= entry):
        raise ValueError("stop must be below entry for buy and above entry for sell")
    if risk_pct > 2 or leverage > 3:
        raise ValueError("risk must be at most 2% and leverage at most 3")
    if meta.get("ctType") != "linear" or meta.get("settleCcy") != "USDT" or meta.get("ctValCcy") != meta["instId"].split("-")[0]:
        raise ValueError("unsupported contract denomination")
    contract, step, minimum = map(number, (meta["ctVal"], meta["lotSz"], meta["minSz"]))
    budget = equity * risk_pct / 100
    raw = min(budget / (abs(entry - stop) * contract),
              available * leverage / (entry * contract))
    contracts = (raw / step).to_integral_value(rounding=ROUND_DOWN) * step
    if contracts < minimum:
        raise ValueError("size below exchange minimum")
    notional = contracts * contract * entry
    return {"instrument": meta["instId"], "side": side, "margin_mode": "isolated",
            "environment": "demo", "contracts": str(contracts), "entry": str(entry),
            "stop_reference": str(stop), "leverage": str(leverage),
            "notional_usdt": str(notional), "estimated_margin_usdt": str(notional / leverage),
            "estimated_stop_loss_usdt": str(contracts * contract * abs(entry - stop)),
            "risk_budget_usdt": str(budget), "equity": str(equity), "available": str(available),
            "risk_pct": str(risk_pct)}


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("scan")
    p = sub.add_parser("plan")
    p.add_argument("--instrument", required=True)
    p.add_argument("--side", choices=["buy", "sell"], required=True)
    for name in ("entry", "stop", "equity", "available", "risk-pct", "leverage"):
        p.add_argument("--" + name, required=True)
    p = sub.add_parser("submit")
    p.add_argument("proposal", help="JSON proposal file")
    args = parser.parse_args()
    if args.command == "scan":
        result = scan()
    elif args.command == "plan":
        meta = instruments()[instrument_id(args.instrument)]
        result = size(meta, args.side, args.entry, args.stop, args.equity,
                      args.available, args.risk_pct, args.leverage)
    else:
        result = submit(args.proposal)
    print(json.dumps(result, indent=2))


def submit(path):
    # Recompute rather than trust quantities in an edited proposal.
    with open(path, encoding="utf-8") as f:
        proposal = json.load(f)
    inst = instrument_id(proposal["instrument"])
    meta = instruments()[inst]
    expected = size(meta, proposal["side"], proposal["entry"], proposal["stop_reference"],
                    proposal["equity"], proposal["available"], proposal["risk_pct"], proposal["leverage"])
    if proposal != expected:
        raise ValueError("proposal changed; generate a new plan")
    if not sys.stdin.isatty():
        raise ValueError("submission requires an interactive human terminal")
    print(json.dumps(expected, indent=2), file=sys.stderr)
    print("Market order; entry and stop are references only. No stop will be placed.", file=sys.stderr)
    if input("Type APPROVE DEMO ORDER to submit: ") != "APPROVE DEMO ORDER":
        raise ValueError("order not approved")
    from okx.Trade import TradeAPI
    from okx.Account import AccountAPI
    key, secret, password = (os.environ[n] for n in ("OKX_API_KEY", "OKX_API_SECRET", "OKX_API_PASSPHRASE"))
    account = AccountAPI(key, secret, password, False, "1")
    config = account.get_account_config()
    if config.get("code") != "0" or config["data"][0].get("posMode") != "net_mode":
        raise ValueError("demo account must use net position mode")
    # Require the user to set isolated leverage in the demo account beforehand.
    leverage = account.get_leverage(instId=inst, mgnMode="isolated")
    if leverage.get("code") != "0" or not leverage.get("data") or any(
            number(row["lever"]) != number(expected["leverage"]) for row in leverage["data"]):
        raise ValueError("set the requested isolated leverage in OKX demo first")
    trade = TradeAPI(key, secret, password, False, "1")
    response = trade.place_order(instId=inst, tdMode="isolated", side=expected["side"],
                                 posSide="net", ordType="market", sz=expected["contracts"])
    return response


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, ArithmeticError, OSError, ImportError) as exc:
        sys.exit("Error: " + str(exc))
