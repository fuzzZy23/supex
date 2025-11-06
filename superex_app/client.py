"""Minimal SuperEx REST API client for placing limit orders."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
import urllib.parse
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional

import requests


class SuperExAPIError(RuntimeError):
    """Raised when the SuperEx API returns an error response."""

    def __init__(self, status_code: int, message: str, payload: Optional[Any] = None) -> None:
        super().__init__(f"SuperEx API returned {status_code}: {message}")
        self.status_code = status_code
        self.payload = payload


@dataclass
class SuperExClient:
    """Tiny helper for signing and sending requests to SuperEx REST endpoints."""

    api_key: str
    api_secret: str
    passphrase: Optional[str] = None
    base_url: str = "https://api.superex.com"
    timeout: float = 10.0

    def __post_init__(self) -> None:
        self.base_url = self.base_url.rstrip("/")

    def place_limit_order(
        self,
        symbol: str,
        price: str,
        quantity: str,
        side: str,
        *,
        client_order_id: Optional[str] = None,
        time_in_force: str = "GTC",
    ) -> Mapping[str, Any]:
        """Place a limit order on the SuperEx spot market."""

        side_normalized = side.lower()
        if side_normalized not in {"buy", "sell"}:
            raise ValueError("side must be either 'buy' or 'sell'")

        payload: Dict[str, Any] = {
            "symbol": symbol,
            "price": price,
            "vol": quantity,
            "side": side_normalized,
            "type": "limit",
            "timeInForce": time_in_force,
        }
        if client_order_id is not None:
            payload["clientOrderId"] = client_order_id

        return self._request("POST", "/api/v1/private/trade/place-order", body=payload)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        body: Optional[Mapping[str, Any]] = None,
    ) -> Mapping[str, Any]:
        timestamp, signature, query_string, body_string = self._sign(method, path, params, body)
        url = f"{self.base_url}{path}"
        if query_string:
            url = f"{url}?{query_string}"

        headers = {
            "Content-Type": "application/json",
            "X-Access-Key": self.api_key,
            "X-Access-Sign": signature,
            "X-Access-Timestamp": timestamp,
        }
        if self.passphrase:
            headers["X-Access-Passphrase"] = self.passphrase

        response = requests.request(
            method,
            url,
            headers=headers,
            data=body_string if body_string else None,
            timeout=self.timeout,
        )
        if response.status_code >= 400:
            raise SuperExAPIError(response.status_code, response.text)

        try:
            return response.json()
        except ValueError as exc:  # pragma: no cover - defensive, requests already validated
            raise SuperExAPIError(response.status_code, "Invalid JSON response", response.text) from exc

    def _sign(
        self,
        method: str,
        path: str,
        params: Optional[Mapping[str, Any]],
        body: Optional[Mapping[str, Any]],
    ) -> tuple[str, str, str, str]:
        timestamp = str(int(time.time() * 1000))
        method_upper = method.upper()

        query_string = ""
        if params:
            query_string = urllib.parse.urlencode(sorted(params.items()), doseq=True)

        body_string = ""
        if body:
            body_string = json.dumps(body, separators=(",", ":"), ensure_ascii=False, sort_keys=True)

        payload = f"{timestamp}{method_upper}{path}{query_string}{body_string}"
        signature = hmac.new(
            self.api_secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return timestamp, signature, query_string, body_string
