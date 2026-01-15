from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.LoadOptimizer import router as load_optimizer_router
from app.api.routes.Health import router as health_router

app = FastAPI()
app.include_router(load_optimizer_router)
app.include_router(health_router)

@app.exception_handler(ValueError)
async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
    """
    Handle ValueError exceptions 
    """
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc), "error_type": "validation_error"},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Handle Pydantic validation errors with detailed error messages.
    """
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append(f"{field}: {error['msg']}")
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Request validation failed",
            "errors": errors,
            "error_type": "request_validation_error",
        },
    )
