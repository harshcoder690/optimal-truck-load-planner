from typing import Dict, List, Sequence, Tuple

from app.models.Truck import Truck
from app.models.Order import Order
from app.models.OptimizationResult import OptimizationResult
from app.services.LaneOptimizerService import LaneOptimizer


class OptimizationService:
    def __init__(self, truck: Truck):
        """
        Initialize optimization service with a truck.
        Args:
            truck: Truck with capacity constraints
        Raises:
            ValueError: If truck capacity is invalid (≤ 0)
        """
        self._validate_truck(truck)
        self.truck = truck

    @staticmethod
    def _validate_truck(truck: Truck) -> None:
        """
        Validate truck has positive capacity.
        Args:
            truck: Truck to validate
        Raises:
            ValueError: If truck capacity is invalid
        """
        if truck.max_weight_lbs <= 0 or truck.max_volume_cuft <= 0:
            raise ValueError(
                "Truck must have positive weight and volume capacity. "
                f"Got: max_weight_lbs={truck.max_weight_lbs}, "
                f"max_volume_cuft={truck.max_volume_cuft}"
            )

    @staticmethod
    def _group_orders_by_lane(
        orders: Sequence[Order]
    ) -> Dict[Tuple[str, str], List[Order]]:
        """
        Group orders by lane (origin, destination pair).
        Args:
            orders: Sequence of orders to group
        Returns:
            Dictionary mapping (origin, destination) -> list of orders
        """
        lanes: Dict[Tuple[str, str], List[Order]] = {}
        for order in orders:
            key = (order.origin, order.destination)
            lanes.setdefault(key, []).append(order)
        return lanes

    def _optimize_single_lane(
        self, lane_orders: List[Order]
    ) -> OptimizationResult:
        """
        Optimize orders for a single lane.
        Args:
            lane_orders: Orders for one lane (same origin-destination)
        Returns:
            OptimizationResult for this lane
        """
        optimizer = LaneOptimizer(self.truck, lane_orders)
        return optimizer.optimize()

    def optimize(self, orders: Sequence[Order]) -> OptimizationResult:
        """
        Optimize truck load across all compatible lanes.
        Args:
            orders: Available orders to optimize over
        Returns:
            OptimizationResult with optimal order combination, or empty result
            if no feasible combination exists
        """
        if not orders:
            return OptimizationResult([], 0, 0, 0)

        lanes = self._group_orders_by_lane(orders)

        return self._find_global_best(lanes)

    def _find_global_best(
        self, lanes: Dict[Tuple[str, str], List[Order]]
    ) -> OptimizationResult:
        """
        Find globally best result across all lanes.

        Args:
            lanes: Dictionary of lanes with their orders

        Returns:
            Best OptimizationResult across all lanes
        """
        global_best = OptimizationResult([], 0, 0, 0)

        for lane_orders in lanes.values():
            lane_result = self._optimize_single_lane(lane_orders)

            if lane_result.total_payout_cents > global_best.total_payout_cents:
                global_best = lane_result

        return global_best