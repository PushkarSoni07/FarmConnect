from .client import api_get, api_post, api_put


def place_order(product_id, quantity):
    payload = {"product_id": product_id, "quantity": quantity}
    return api_post("/api/orders", data=payload)


def get_my_orders():
    return api_get("/api/orders/my")


def update_order_status(order_id, status):
    payload = {"status": status}
    return api_put(f"/api/orders/{order_id}/status", data=payload)


def negotiate_price(product_id, offered_price, message=""):
    payload = {
        "product_id": product_id,
        "offered_price": offered_price,
        "message": message,
    }
    return api_post("/api/negotiate", data=payload)


def get_negotiations(product_id):
    return api_get(f"/api/negotiate/product/{product_id}")


def respond_negotiation(offer_id, status):
    payload = {"status": status}
    return api_put(f"/api/negotiate/{offer_id}", data=payload)
