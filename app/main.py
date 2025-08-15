from fastapi import FastAPI
from app.database import init_db
from app.routes import products, orders, webhook

app = FastAPI(
    title="Orders & Inventory API",
    version="1.0.0",
    description="""A tiny Orders & Inventory microservice for products and orders.

# 
- CRUD for products and orders

- HMAC-verified payment webhook

- Proper status codes & error shapes

""",
    contact={"name":"Your Name","url":"https://example.com"},
)

app.include_router(products.router)
app.include_router(orders.router)
app.include_router(webhook.router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/", tags=["Health"])
def health():
    return {"status":"ok"}
