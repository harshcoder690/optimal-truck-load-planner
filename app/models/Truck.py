from pydantic import BaseModel, Field, validator

class Truck(BaseModel):
    """
    Domain model for a truck with capacity constraints.

    All capacity values are integers to avoid floating-point precision issues.
    """

    id: str = Field(..., description="Unique truck identifier")
    max_weight_lbs: int = Field(
        ..., ge=1, description="Maximum weight capacity in pounds (must be positive)"
    )
    max_volume_cuft: int = Field(
        ...,
        ge=1,
        description="Maximum volume capacity in cubic feet (must be positive)",
    )

    @validator("max_weight_lbs", "max_volume_cuft")
    def validate_positive_capacity(cls, v: int) -> int:
        """Ensure capacity is positive."""
        if v <= 0:
            raise ValueError("Truck capacity must be positive")
        return v