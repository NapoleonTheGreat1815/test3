from pydantic import BaseModel
from typing import Literal

class Order(BaseModel):
    address: str
    status: Literal["new", "accepted"] = "new"
    driver_id: str | None = None

class AcceptRequest(BaseModel):
    driver_id: str