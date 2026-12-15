from fastapi import APIRouter, Request
from app.schemas.api import HealthResponse

router = APIRouter(
    tags=["Health"],
)


@router.get(
    "/health",
    response_model=HealthResponse,
)
def health_check(
    request: Request,
) -> HealthResponse:

    return HealthResponse(
        service=request.app.title,
        version=request.app.version,
    )
