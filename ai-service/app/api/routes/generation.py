import logging
from fastapi import APIRouter, Depends
from app.api.dependencies import (
    acquire_generation_slot,
    get_caption_generator,
    get_poster_generator,
    verify_api_key,
)
from app.schemas.api import ErrorResponse
from app.schemas.caption import (
    CaptionRequest,
    CaptionResponse,
)
from app.schemas.poster import (
    PosterRequest,
    PosterResponse,
)
from app.services.caption_generator import CaptionGenerator
from app.services.poster_generator import PosterGenerator

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/generate",
    tags=["Generation"],
    dependencies=[
        Depends(verify_api_key),
        Depends(acquire_generation_slot),
    ],
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
)


@router.post(
    "/caption",
    response_model=CaptionResponse,
)
def generate_caption(
    request: CaptionRequest,
    generator: CaptionGenerator = Depends(
        get_caption_generator
    ),
) -> CaptionResponse:

    return generator.generate(request)


@router.post(
    "/poster",
    response_model=PosterResponse,
)
def generate_poster(
    request: PosterRequest,
    generator: PosterGenerator = Depends(
        get_poster_generator
    ),
) -> PosterResponse:

    result = generator.generate(
        request=request,
        keep_intermediate=False,
    )

    try:
        return generator.build_response(result)

    finally:
        # Remove generated files 
        try:
            result.poster_path.unlink(missing_ok=True)
            result.poster_path.parent.rmdir()

        except OSError:
            logger.warning(
                "Could not clean generation output: %s",
                result.generation_id,
            )
