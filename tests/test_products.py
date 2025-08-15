import os, pytest, requests, time

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")

def test_product_crud_flow():
    p = {"sku":"SKU-TEST-1","name":"Sock","price":10.0,"stock":5}
    r = requests.post(f"{BASE}/products/", json=p)
    assert r.status_code == 201, r.text
    prod = r.json()
    pid = prod["id"]

    r = requests.get(f"{BASE}/products/{pid}")
    assert r.status_code == 200

    r = requests.put(f"{BASE}/products/{pid}", json={"stock": 8})
    assert r.status_code == 200
    assert r.json()["stock"] == 8

    r = requests.delete(f"{BASE}/products/{pid}")
    assert r.status_code == 204
