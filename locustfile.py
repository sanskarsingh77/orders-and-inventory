from locust import HttpUser, task, between
import random, string, json

def rand_sku():
    return "SKU-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))

class Shopper(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(5)  # reads
    def list_products(self):
        self.client.get("/products/")

    @task(1)  # writes
    def create_order_flow(self):
        sku = rand_sku()
        p = {"sku": sku, "name": "Sock", "price": 10.0, "stock": 5}
        r = self.client.post("/products/", data=json.dumps(p), headers={"Content-Type":"application/json"})
        if r.status_code != 201:
            return
        pid = r.json()["id"]
        self.client.post("/orders/", data=json.dumps({"product_id": pid, "quantity": 1}), headers={"Content-Type":"application/json"})
