from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlmodel import Session, select
from app.database import get_session
from app.models import Order
from app.schemas import OrderRead
from app.utils import verify_hmac, prevent_replay

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

@router.post("/payment", responses={401: {"content":{"application/json":{"example":{"detail":"Replay detected"}}}},
                                    403: {"content":{"application/json":{"example":{"detail":"Invalid signature"}}}}})
async def payment_webhook(request: Request, session: Session = Depends(get_session)):
    raw = await request.body()
    sig = request.headers.get("X-Signature")
    ts = request.headers.get("X-Timestamp")
    if not prevent_replay(ts or ""):
        raise HTTPException(status_code=401, detail="Replay detected")
    if not verify_hmac(raw, sig):
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()
    event = payload.get("event")
    order_id = payload.get("order_id")
    if event != "payment.succeeded":
        return {"detail": "ignored"}
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    # Idempotency: only update if not already PAID
    if order.status == "PENDING":
        order.status = "PAID"
        session.add(order)
        session.commit()
    return {"detail": "ok"}
