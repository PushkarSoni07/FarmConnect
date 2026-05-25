import json
import requests

BASE_URL = "http://localhost:8000"
_token = None


def set_token(token: str):
    global _token
    _token = token


def get_token() -> str:
    return _token


def clear_token():
    global _token
    _token = None


def ensure_token(user=None):
    """Apply Bearer token from logged-in user dict for API calls."""
    if user and user.get("token"):
        set_token(user["token"])


def _build_headers(content_type="application/json"):
    headers = {}
    if _token:
        headers["Authorization"] = f"Bearer {_token}"
    if content_type and content_type != "multipart/form-data":
        headers["Content-Type"] = content_type
    return headers


def _safe_json(response):
    try:
        return response.json()
    except ValueError:
        return None


def _handle_response(response):
    if response.ok:
        return _safe_json(response)
    payload = _safe_json(response)
    if payload and isinstance(payload, dict) and payload.get("detail"):
        raise Exception(str(payload.get("detail")))
    if payload and isinstance(payload, dict) and payload.get("message"):
        raise Exception(str(payload.get("message")))
    response.raise_for_status()


def api_get(endpoint, params=None):
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url, headers=_build_headers(), params=params, timeout=10)
    return _handle_response(response)


def api_post(endpoint, data=None, files=None):
    url = f"{BASE_URL}{endpoint}"
    headers = _build_headers(None if files else "application/json")
    if files:
        response = requests.post(url, headers=headers, data=data or {}, files=files, timeout=20)
    else:
        response = requests.post(url, headers=headers, json=data or {}, timeout=20)
    return _handle_response(response)


def api_put(endpoint, data):
    url = f"{BASE_URL}{endpoint}"
    response = requests.put(url, headers=_build_headers(), json=data or {}, timeout=15)
    return _handle_response(response)


def api_delete(endpoint):
    url = f"{BASE_URL}{endpoint}"
    response = requests.delete(url, headers=_build_headers(), timeout=15)
    return _handle_response(response)
