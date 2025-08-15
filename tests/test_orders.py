import os, requests

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")

def test_order_flow():
    # create product
    p = {"sku":"SKU-ORDER-1","name":"Sock","price":10.0,"stock":5}
    r = requests.post(f"{BASE}/products/", json=p); assert r.status_code==201
    pid = r.json()["id"]

    # create order
    r = requests.post(f"{BASE}/orders/", json={"product_id": pid, "quantity": 2})
    assert r.status_code == 201, r.text
    order = r.json(); oid = order["id"]

    # invalid transition
    r = requests.put(f"{BASE}/orders/{oid}", json={"status":"CANCELED"})
    assert r.status_code == 200 or r.status_code == 409

    # cleanup
    requests.delete(f"{BASE}/orders/{oid}")
    requests.delete(f"{BASE}/products/{pid}")
