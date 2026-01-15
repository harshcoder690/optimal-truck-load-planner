from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class OptimizationResult:
    """
    Result of load optimization.
    """

    order_ids: List[str]
    total_payout_cents: int  
    total_weight_lbs: int
    total_volume_cuft: int

    def __post_init__(self) -> None:
        """Validate that payout is non-negative integer."""
        if self.total_payout_cents < 0:
            raise ValueError("total_payout_cents must be non-negative")