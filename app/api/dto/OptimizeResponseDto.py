from typing import List

from pydantic import BaseModel, Field

class OptimizeResponse(BaseModel):
    """
    Response model for load optimization endpoint.

    Utilization percentages are floats for display purposes, but all
    monetary and weight/volume values are integers (64-bit for money).
    """

    truck_id: str = Field(..., description="Truck identifier")
    selected_order_ids: List[str] = Field(
        ..., description="IDs of selected orders (empty if no feasible combination)"
    )
    total_payout_cents: int = Field(
        ...,
        ge=0,
        description="Total payout in integer cents",
    )
    total_weight_lbs: int = Field(..., ge=0, description="Total weight in pounds")
    total_volume_cuft: int = Field(..., description="Total volume in cubic feet")
    utilization_weight_percent: float = Field(
        ..., ge=0.0, le=100.0, description="Weight utilization percentage"
    )
    utilization_volume_percent: float = Field(
        ..., ge=0.0, le=100.0, description="Volume utilization percentage"
    )