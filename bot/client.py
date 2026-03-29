from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logging

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logging()


class BinanceClientError(Exception):
    pass


class NetworkError(Exception):
    pass


class BinanceFuturesClient:
    # basic wrapper for Binance Futures Testnet API

    def __init__(self, api_key: str, api_secret: str) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/json",
            }
        )
        logger.debug("Client started with base URL: %s", BASE_URL)

    # helper function to sign requests
    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)

        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        params["signature"] = signature
        return params

    def _get(self, path: str, params: dict | None = None, signed: bool = False) -> Any:
        params = params or {}

        if signed:
            params = self._sign(params)

        url = BASE_URL + path
        logger.debug("GET %s | params=%s", url, params)

        try:
            resp = self.session.get(url, params=params, timeout=15)
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection error: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            raise NetworkError(f"Timeout: {exc}") from exc

        return self._handle_response(resp)

    def _post(self, path: str, params: dict | None = None) -> Any:
        params = params or {}
        params = self._sign(params)

        url = BASE_URL + path
        logger.debug("POST %s | params=%s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            resp = self.session.post(url, params=params, timeout=15)
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection error: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            raise NetworkError(f"Timeout: {exc}") from exc

        return self._handle_response(resp)

    @staticmethod
    def _handle_response(resp: requests.Response) -> Any:
        logger.debug("Response %s: %s", resp.status_code, resp.text[:300])

        try:
            data = resp.json()
        except ValueError:
            raise BinanceClientError(f"Invalid response: {resp.text[:200]}")

        if resp.status_code != 200:
            code = data.get("code", resp.status_code)
            msg = data.get("msg", resp.text[:200])
            raise BinanceClientError(f"{code}: {msg}")

        return data

    # public methods
    def get_server_time(self) -> dict:
        return self._get("/fapi/v1/time")

    def get_account_info(self) -> dict:
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> dict:
        return self._post("/fapi/v1/order", params=kwargs)