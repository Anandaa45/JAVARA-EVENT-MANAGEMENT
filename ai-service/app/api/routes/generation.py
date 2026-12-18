import logging
from fastapi import APIRouter, Body, Depends, HTTPException
from app.api.dependencies import (
    acquire_generation_slot,
    get_caption_generator,
    get_poster_generator,
    get_poster_generator_v2,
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
from app.schemas.poster_v2 import CarouselRequest
from app.schemas.poster_v2_response import CarouselV2Response, SinglePosterV2Response
from app.services.caption_generator import CaptionGenerator
from app.services.event_content_builder import EventContentBuildError
from app.services.poster_generator import PosterGenerator
from app.services.poster_generator_v2 import PosterGeneratorV2

logger = logging.getLogger(__name__)

POSTER_REQUEST_EXAMPLE = {
    "event_name": "Jamuan Puan Rimba",
    "description": "Jamuan pangan Nusantara.",
    "activities": ["Pop-up Market", "Exclusive Dining"],
}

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
    response_model=SinglePosterV2Response,
    summary="Generate Single Post V2",
    description=(
        "Returns one 1080 × 1350 Base64 PNG in the dark_editorial theme. "
        "The request theme field is accepted for compatibility. "
        "Use /generate/poster/v1 to select an illustration theme."
    ),
)
def generate_poster(
    request: PosterRequest = Body(
        openapi_examples={"single_post": {"summary": "Single Post V2", "value": POSTER_REQUEST_EXAMPLE}}
    ),
    generator: PosterGeneratorV2 = Depends(get_poster_generator_v2),
) -> SinglePosterV2Response:
    return generator.generate_single(request)


@router.post(
    "/carousel",
    response_model=CarouselV2Response,
    summary="Generate Carousel V2",
    description=(
        "Returns three 1080 × 1350 Base64 PNGs in the dark_editorial theme, ordered as "
        "Hero Cover, Timeline, and Featured Event. Supply at least one nonblank activity. "
        "Set activity_title to choose an activity from the list, or omit it for automatic selection. "
        "The request theme field is accepted for compatibility."
    ),
)
def generate_carousel(
    request: CarouselRequest = Body(
        openapi_examples={
            "automatic": {"summary": "Automatic Featured Event", "value": POSTER_REQUEST_EXAMPLE},
            "manual": {
                "summary": "Manual Featured Event",
                "value": {**POSTER_REQUEST_EXAMPLE, "activity_title": "Pop-up Market"},
            },
        }
    ),
    generator: PosterGeneratorV2 = Depends(get_poster_generator_v2),
) -> CarouselV2Response:
    try:
        return generator.generate_carousel(request, activity_title=request.activity_title)
    except EventContentBuildError as error:
        raise HTTPException(
            status_code=422,
            detail={"code": "VALIDATION_ERROR", "message": str(error)},
        ) from error


@router.post(
    "/poster/v1",
    response_model=PosterResponse,
    summary="Generate Poster V1",
    description="Returns one 1080 × 1440 Base64 PNG with the requested V1 illustration theme.",
)
def generate_poster_v1(
    request: PosterRequest = Body(
        openapi_examples={
            "illustration": {
                "summary": "Poster V1 with a manual theme",
                "value": {**POSTER_REQUEST_EXAMPLE, "theme": "forest_harvest"},
            }
        }
    ),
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
