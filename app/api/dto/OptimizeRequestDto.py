from typing import List

from pydantic import BaseModel, Field, validator

from app.models.Order import Order
from app.models.Truck import Truck

class OptimizeRequest(BaseModel):
    """
    Request model for load optimization endpoint.
    """

    truck: Truck = Field(..., description="Truck with capacity constraints")
    orders: List[Order] = Field(
        default_factory=list,
        max_items=100,
        description="List of available orders (max 100 orders per request)",
    )

    @validator("orders")
    def validate_orders_limit(cls, v: List[Order]) -> List[Order]:
        """Ensure reasonable order count limit."""
        if len(v) > 100:
            raise ValueError("Maximum 100 orders per request allowed")
        return v