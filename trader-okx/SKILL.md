---
name: trader-okx
description: Scan OKX USDT perpetual swaps, analyze momentum, and prepare isolated margin demo trade proposals with explicit human approval.
---

# OKX demo futures

Use the public scan command for market observations. Explain that momentum is
descriptive and leveraged futures can lose the entire margin. This is not
financial advice. Ask for account equity, available margin, risk limits, side,
entry and stop before preparing a proposal. Never invent account balances.

Run `python3 trader-okx/cli.py scan` for public data. Run
`python3 trader-okx/cli.py plan --help` for sizing. Review the full proposal,
including contracts, margin, estimated stop loss and limitations. A proposal
does not place an order. The human must run the interactive demo submission
command and type the displayed confirmation for that exact proposal.

Never request credentials in chat. Never claim a stop is installed: the
proposal estimates loss at the stop but does not submit a protective order.
Do not submit an order if the user has not arranged protection and reviewed
current account exposure. See README.md for setup and limitations.
