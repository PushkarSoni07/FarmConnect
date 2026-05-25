import requests


def respond_negotiation(offer_id, status, token):
    response = requests.put(
        f"http://localhost:8000/api/negotiate/{offer_id}",
        json={"status": status},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response.json()


def get_my_negotiations(product_id, token):
    response = requests.get(
        f"http://localhost:8000/api/negotiate/product/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return response.json()


def get_farmer_negotiations(token):
    import requests
    try:
        response = requests.get(
            "http://localhost:8000/api/negotiate/my",
            headers={"Authorization": f"Bearer {token}"}
        )
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []
