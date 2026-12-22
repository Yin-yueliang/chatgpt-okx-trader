# OKX Crypto Futures Adapter

This package is the first, deliberately non-executing stage of adapting trader-skill for OKX USDT-margined perpetual swaps.

## Current scope
- Public OKX market-data access (instrument metadata, ticker, candles).
- Pure position-risk calculations.
- Demo-first configuration conventions.
- No order placement, account access, API-key handling, or live trading.

## Safety
The initial implementation does not submit orders. Do not add live execution until authentication, exchange-specific contract sizing, minimum order validation, reduce-only exits, idempotency, approval binding, and integration tests have been reviewed. Never commit API credentials.

## Public market data
The client uses OKX API v5 public endpoints and the demo/live environment is irrelevant to public endpoints. API base URL defaults to https://www.okx.com.
