import os, requests, hmac, hashlib, time, json

BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")
SECRET = os.getenv("WEBHOOK_SECRET", "replace-me")

def sign(body: bytes) -> str:
    return hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()

def test_payment_webhook():
    # create product and order
    p = {"sku":"SKU-WH-1","name":"Sock","price":10.0,"stock":5}
    r = requests.post(f"{BASE}/products/", json=p); assert r.status_code==201
    pid = r.json()["id"]
    r = requests.post(f"{BASE}/orders/", json={"product_id": pid, "quantity": 1}); assert r.status_code==201
    oid = r.json()["id"]

    payload = {"event":"payment.succeeded","order_id": oid}
    body = json.dumps(payload).encode()
    headers = {"X-Signature": sign(body), "X-Timestamp": str(int(time.time()))}
    r = requests.post(f"{BASE}/webhooks/payment", data=body, headers=headers)
    assert r.status_code == 200, r.text

    # invalid sig
    headers_bad = {"X-Signature": "bad", "X-Timestamp": str(int(time.time()))}
    r = requests.post(f"{BASE}/webhooks/payment", data=body, headers=headers_bad)
    assert r.status_code in (401,403)
