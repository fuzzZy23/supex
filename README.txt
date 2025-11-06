SuperEx Limit Order Helper
==========================

This repository contains a tiny Python utility that demonstrates how to submit limit
orders to the SuperEx exchange using their REST API.

Quick start
-----------

1. Install the dependencies (preferably inside a virtual environment)::

       python -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt

2. Export your API credentials (you can also pass them via command line flags)::

       export SUPEREX_API_KEY="your_api_key"
       export SUPEREX_API_SECRET="your_api_secret"
       export SUPEREX_API_PASSPHRASE="optional_passphrase"

3. Run the helper in dry-run mode to inspect the payload::

       python place_limit_order.py BTCUSDT buy 35000 0.01 --dry-run

4. Submit the actual order once you are ready::

       python place_limit_order.py BTCUSDT buy 35000 0.01

Command line reference
----------------------

```
usage: place_limit_order.py [-h] [--api-key API_KEY] [--api-secret API_SECRET]
                            [--passphrase PASSPHRASE] [--client-order-id CLIENT_ORDER_ID]
                            [--time-in-force TIME_IN_FORCE] [--base-url BASE_URL]
                            [--timeout TIMEOUT] [--dry-run]
                            symbol {buy,sell} price quantity
```

The script sends a signed POST request to the SuperEx REST endpoint
``/api/v1/private/trade/place-order`` using HMAC SHA-256 signatures built from
SuperEx timestamp, method, path, query and body according to the official
SuperEx documentation (https://docs-api.superex.com/).
