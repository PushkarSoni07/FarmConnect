from .client import api_get, api_post, api_put, api_delete


def get_products(category=None, state=None, search=None, farmer_id=None):
    params = {}
    if category:
        params["category"] = category
    if state:
        params["state"] = state
    if search:
        params["search"] = search
    if farmer_id:
        params["farmer_id"] = farmer_id
    return api_get("/api/products", params=params)


def get_product(product_id):
    return api_get(f"/api/products/{product_id}")


def create_product(data):
    return api_post("/api/products", data=data)


def update_product(product_id, data):
    return api_put(f"/api/products/{product_id}", data=data)


def delete_product(product_id):
    return api_delete(f"/api/products/{product_id}")


def upload_image(file_path):
    with open(file_path, "rb") as image_file:
        files = {"file": (file_path.split("\\")[-1], image_file, "image/jpeg")}
        result = api_post("/api/products/upload-image", files=files)
    if isinstance(result, dict):
        return result.get("image_url") or result.get("url")
    return None
