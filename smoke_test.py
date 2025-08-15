import os, requests, json

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")

def main():
    product = {"sku":"SKU-SMOKE-1","name":"Sock","price":10,"stock":10}
    r = requests.post(f"{BASE}/products/", json=product); print("Create product:", r.status_code, r.json()); assert r.status_code==201
    pid = r.json()["id"]

    r = requests.get(f"{BASE}/products/{pid}"); print("Get product:", r.status_code, r.json()); assert r.status_code==200
    r = requests.post(f"{BASE}/orders/", json={"product_id": pid, "quantity": 3}); print("Create order:", r.status_code, r.json()); assert r.status_code==201
    print("Final order JSON:", r.json())

if __name__ == "__main__":
    main()
