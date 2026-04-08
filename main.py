from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from bson import ObjectId
from models import Order, AcceptRequest
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://artemfedorov1970_db_user:j9uPcOo98CGXx9UF@cluster0.eo1wei6.mongodb.net/?appName=Cluster0")
client = MongoClient(MONGO_URI)
orders_col = client["ordersdb"]["orders"]

if orders_col.count_documents({}) == 0:
    orders_col.insert_many([
        Order(address="ul. Lenina 1").model_dump(),
        Order(address="pr. Mira 42").model_dump(),
        Order(address="ul. Sadovaya 7").model_dump(),
    ])

def serialize(order: dict) -> dict:
    return {
        "id":        str(order["_id"]),
        "address":   order["address"],
        "status":    order["status"],
        "driver_id": order["driver_id"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/orders")
def list_orders():
    return [serialize(o) for o in orders_col.find()]


@app.post("/orders/{order_id}/accept")
def accept_order(order_id: str, body: AcceptRequest):
    try:
        oid = ObjectId(order_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid order id")

    order = orders_col.find_one({"_id": oid})

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order["status"] == "accepted":
        raise HTTPException(status_code=409, detail="Order already accepted")

    orders_col.update_one(
        {"_id": oid},
        {"$set": {"status": "accepted", "driver_id": body.driver_id}}
    )

    return {"id": order_id, "status": "accepted", "driver_id": body.driver_id}

@app.post("/orders")
def create_order(body: Order):
    result = orders_col.insert_one(body.model_dump())
    return {"id": str(result.inserted_id), **body.model_dump()}