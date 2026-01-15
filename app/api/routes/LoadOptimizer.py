from fastapi import APIRouter, HTTPException

from app.api.dto.OptimizeRequestDto import OptimizeRequest 
from app.api.dto.OptimizeResponseDto import OptimizeResponse
from app.services.OptimizationService import OptimizationService

router = APIRouter(prefix="/api/v1/load-optimizer")

@router.post(
    "/optimize",
    response_model=OptimizeResponse
)
def optimize_endpoint(request: OptimizeRequest) -> OptimizeResponse:
    """
    Optimize truck load endpoint.
    """
    try:
        service = OptimizationService(request.truck)
        result = service.optimize(request.orders)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    total_weight = result.total_weight_lbs
    total_volume = result.total_volume_cuft

    utilization_weight = (
        (total_weight / request.truck.max_weight_lbs) * 100.0
        if request.truck.max_weight_lbs > 0
        else 0.0
    )
    utilization_volume = (
        (total_volume / request.truck.max_volume_cuft) * 100.0
        if request.truck.max_volume_cuft > 0
        else 0.0
    )

    return OptimizeResponse(
        truck_id=request.truck.id,
        selected_order_ids=result.order_ids,
        total_payout_cents=result.total_payout_cents, 
        total_weight_lbs=total_weight,
        total_volume_cuft=total_volume,
        utilization_weight_percent=round(utilization_weight, 2),
        utilization_volume_percent=round(utilization_volume, 2),
    )