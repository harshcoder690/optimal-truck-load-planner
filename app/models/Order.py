from datetime import date
from pydantic import BaseModel, Field, validator

class Order(BaseModel):
    """
    Domain model representing a shipment order.

    Monetary values (payout_cents) are stored as 64-bit integers (cents)
    to avoid floating-point precision issues.
    """

    id: str = Field(..., description="Unique order identifier")
    payout_cents: int = Field(
        ...,
        ge=0,
        description="Payout to carrier in integer cents (64-bit integer, never float)",
    )
    weight_lbs: int = Field(..., ge=0, description="Order weight in pounds")
    volume_cuft: int = Field(..., ge=0, description="Order volume in cubic feet")
    origin: str = Field(..., min_length=1, description="Origin city")
    destination: str = Field(..., min_length=1, description="Destination city")
    pickup_date: date = Field(..., description="Pickup date")
    delivery_date: date = Field(..., description="Delivery date")
    is_hazmat: bool = Field(
        default=False, description="Whether order contains hazardous materials"
    )

    @validator("delivery_date")
    def validate_dates(cls, v: date, values: dict) -> date:
        """Ensure delivery date is on or after pickup date."""
        pickup = values.get("pickup_date")
        if pickup and v < pickup:
            raise ValueError(
                f"delivery_date ({v}) must be on or after pickup_date ({pickup})"
            )
        return v

    @validator("payout_cents")
    def validate_payout_non_negative(cls, v: int) -> int:
        """Ensure payout is non-negative (64-bit integer)."""
        if v < 0:
            raise ValueError("payout_cents must be non-negative")
        return v


