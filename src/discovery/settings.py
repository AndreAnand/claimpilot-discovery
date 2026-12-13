import os

import httpx

BASE_URL = os.getenv("LEGACY_BASE_URL", "http://localhost:8000")
TOKEN = os.getenv("LEGACY_API_TOKEN", "dev-legacy-token")


def client(transport: httpx.BaseTransport | None = None) -> httpx.Client:
    return httpx.Client(base_url=BASE_URL, timeout=15, transport=transport,
                        headers={"Authorization": f"Bearer {TOKEN}"})
