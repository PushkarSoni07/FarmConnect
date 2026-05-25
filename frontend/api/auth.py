from .client import api_post, api_get, api_put, set_token, clear_token


def register(name, phone, password, role, location, state):
    payload = {
        "name": name,
        "phone": phone,
        "password": password,
        "role": role,
        "location": location,
        "state": state,
    }
    response = api_post("/api/register", data=payload)
    token = response.get("access_token") if isinstance(response, dict) else None
    if token:
        set_token(token)
    return response


def login(phone, password):
    payload = {"phone": phone, "password": password}
    response = api_post("/api/login", data=payload)
    token = response.get("access_token") if isinstance(response, dict) else None
    if token:
        set_token(token)
    return response


def get_me():
    return api_get("/api/me")


def update_me(name=None, location=None, state=None):
    payload = {}
    if name:
        payload["name"] = name
    if location:
        payload["location"] = location
    if state:
        payload["state"] = state
    if not payload:
        raise ValueError("No fields to update")
    return api_put("/api/me", payload)


def normalize_user(user: dict, token=None) -> dict:
    if not user:
        return {}
    u = dict(user)
    if u.get("_id") and not u.get("id"):
        u["id"] = u["_id"]
    if token:
        u["token"] = token
    return u


def logout():
    clear_token()
