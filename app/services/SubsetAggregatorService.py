from typing import List, Sequence, Tuple
from app.Enums.HazmatState import HazmatState
from app.models.Order import Order

EMPTY_MASK = 0

class SubsetAggregator:
    def __init__(self, orders: Sequence[Order]) -> None:
        """
        Initialize aggregator for given orders.

        Args:
            orders: Sequence of orders to optimize over
        """
        self.orders = orders
        self.n = len(orders)
        self.total_states = 1 << self.n if self.n > 0 else 0

    def compute_all_subsets(self) -> Tuple[List[int], List[int], List[int], List[int]]:
        """
        Compute weight, volume, payout, and hazmat state for all subsets.

        Returns:
            Tuple of (weights, volumes, payouts, hazmat_states) arrays
        """
        if self.n == 0:
            return [], [], [], []

        weights = [0] * self.total_states
        volumes = [0] * self.total_states
        payouts = [0] * self.total_states
        hazmat_states = [HazmatState.EMPTY] * self.total_states

        hazmat_states[EMPTY_MASK] = HazmatState.EMPTY

        for mask in range(1, self.total_states):
            lsb = mask & -mask 
            order_idx = lsb.bit_length() - 1
            prev_mask = mask ^ lsb

            order = self.orders[order_idx]
            weights[mask] = weights[prev_mask] + order.weight_lbs
            volumes[mask] = volumes[prev_mask] + order.volume_cuft
            payouts[mask] = payouts[prev_mask] + order.payout_cents

            hazmat_states[mask] = self._compute_hazmat_state(
                hazmat_states[prev_mask], order.is_hazmat
            )

        return weights, volumes, payouts, hazmat_states

    @staticmethod
    def _compute_hazmat_state(
        prev_state: HazmatState, current_is_hazmat: bool
    ) -> HazmatState:
        """
        Compute hazmat state when adding an order to a subset.

        Args:
            prev_state: Hazmat state of previous subset
            current_is_hazmat: Whether current order is hazmat

        Returns:
            New hazmat state after adding current order
        """
        if prev_state == HazmatState.EMPTY:
            return (
                HazmatState.HAZMAT if current_is_hazmat else HazmatState.NON_HAZMAT
            )
        if prev_state == HazmatState.MIXED:
            return HazmatState.MIXED
        
        current_state = (
            HazmatState.HAZMAT if current_is_hazmat else HazmatState.NON_HAZMAT
        )
        return prev_state if prev_state == current_state else HazmatState.MIXED