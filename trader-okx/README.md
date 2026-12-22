# OKX demo futures

Install Python 3.9+ and `pip install -r trader-okx/requirements.txt`.
Run `python3 trader-okx/cli.py scan` for public linear USDT swap data.
The ranking uses 24 hour price change; volume is an estimate.

Prepare a proposal:

    python3 trader-okx/cli.py plan --instrument BTC-USDT-SWAP --side buy --entry 60000 --stop 59000 --equity 1000 --available 500 --risk-pct 1 --leverage 2 > proposal.json

Use actual account values. Contracts are rounded down to the exchange lot
size. Risk is capped at 2% of supplied equity and leverage at 3x.
Fees, slippage, liquidation, funding and existing exposure are excluded.

Create a demo API key in OKX Demo Trading. Set OKX_API_KEY,
OKX_API_SECRET and OKX_API_PASSPHRASE in your local environment. Configure
net position mode and isolated leverage in the demo account first.
Never paste credentials into chat or commit them.

Review the proposal and run `python3 trader-okx/cli.py submit proposal.json`
in your own terminal. Type the requested approval for each order.
Submission uses a market order. Entry and stop are estimates only: no
protective stop is installed. Market execution can exceed the estimate.
Check exchange positions and arrange protection separately. Inspect the
exchange response before retrying any uncertain submission.

For ChatGPT, provide the skill instructions and run commands in a local
workspace with Python access. Public scans need no credentials. The interactive
submission must be run by the human. This is not financial advice.

Offline tests: `python3 -m unittest discover -s tests -p 'test_okx.py'`.
