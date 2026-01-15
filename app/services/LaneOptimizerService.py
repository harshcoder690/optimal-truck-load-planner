from typing import List, Sequence

from app.models.Truck import Truck
from app.models.Order import Order
from app.models.OptimizationResult import OptimizationResult
from app.services.SubsetAggregatorService import SubsetAggregator, EMPTY_MASK
from app.Enums.HazmatState import HazmatState

class LaneOptimizer:
    def __init__(self, truck: Truck, orders: Sequence[Order]) -> None:
        """
        Initialize optimizer for a lane.

        Args:
            truck: Truck with capacity constraints
            orders: Orders of one lane
        """
        self.truck = truck
        self.orders = orders

    def optimize(self) -> OptimizationResult:
        """
        Find optimal order combination for this lane.

        Returns:
            OptimizationResult with best combination, or empty result if
            no feasible combination exists.
        """
        if not self.orders:
            return OptimizationResult([], 0, 0, 0)

        aggregator = SubsetAggregator(self.orders)
        weights, volumes, payouts, hazmat_states = aggregator.compute_all_subsets()

        best_mask = self._find_best_feasible_subset(
            weights, volumes, payouts, hazmat_states, aggregator.total_states
        )

        if best_mask == EMPTY_MASK:
            return OptimizationResult([], 0, 0, 0)

        return self._extract_result(best_mask, payouts[best_mask], aggregator.n)

    def _find_best_feasible_subset(
        self,
        weights: List[int],
        volumes: List[int],
        payouts: List[int],
        hazmat_states: List[int],
        total_states: int,
    ) -> int:
        """
        Find the best feasible subset mask.

        Args:
            weights: Weight for each subset
            volumes: Volume for each subset
            payouts: Payout for each subset
            hazmat_states: Hazmat state for each subset
            total_states: Total number of states to check

        Returns:
            Bitmask of best subset, or EMPTY_MASK if none found
        """
        best_mask = EMPTY_MASK
        best_payout = 0

        for mask in range(1, total_states):
            if hazmat_states[mask] == HazmatState.MIXED:
                continue

            if not self._is_within_capacity(weights[mask], volumes[mask]):
                continue

            if payouts[mask] > best_payout:
                best_payout = payouts[mask]
                best_mask = mask

        return best_mask

    def _is_within_capacity(self, weight: int, volume: int) -> bool:
        """
        Check if weight and volume are within truck capacity.

        Args:
            weight: Total weight to check
            volume: Total volume to check

        Returns:
            True if within capacity, False otherwise
        """
        return (
            weight <= self.truck.max_weight_lbs
            and volume <= self.truck.max_volume_cuft
        )

    def _extract_result(
        self, best_mask: int, best_payout: int, num_orders: int
    ) -> OptimizationResult:
        """
        Extract optimization result from best mask.

        Args:
            best_mask: Bitmask of selected orders
            best_payout: Total payout of selected orders
            num_orders: Total number of orders

        Returns:
            OptimizationResult with selected orders and totals
        """
        selected_ids: List[str] = []
        total_weight = 0
        total_volume = 0

        for i in range(num_orders):
            if best_mask & (1 << i):
                order = self.orders[i]
                selected_ids.append(order.id)
                total_weight += order.weight_lbs
                total_volume += order.volume_cuft

        return OptimizationResult(
            order_ids=selected_ids,
            total_payout_cents=best_payout,
            total_weight_lbs=total_weight,
            total_volume_cuft=total_volume,
        )