import base64
from io import BytesIO
from uuid import uuid4

from PIL import Image

from app.schemas.poster_v2_response import (
    CAROUSEL_SLIDE_ORDER,
    CarouselSlide,
    CarouselV2Data,
    CarouselV2Response,
    SinglePosterV2Data,
    SinglePosterV2Response,
)
from app.services.composers.editorial_config import POSTER_SIZE


class PosterV2ResponseBuilder:
    @staticmethod
    def encode_image(image: Image.Image) -> str:
        if image.size != POSTER_SIZE:
            raise ValueError(
                f"Invalid poster resolution: {image.size}. Expected {POSTER_SIZE}."
            )

        with BytesIO() as buffer, image.convert("RGB") as rgb_image:
            rgb_image.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode("ascii")

    def build_single(
        self, image: Image.Image, generation_id: str | None = None
    ) -> SinglePosterV2Response:
        return SinglePosterV2Response(
            data=SinglePosterV2Data(
                generation_id=uuid4().hex if generation_id is None else generation_id,
                image_base64=self.encode_image(image),
            )
        )

    def build_carousel(
        self,
        hero_image: Image.Image,
        timeline_image: Image.Image,
        featured_image: Image.Image,
        generation_id: str | None = None,
    ) -> CarouselV2Response:
        slides = [
            CarouselSlide(
                slide_number=number,
                type=kind,
                image_base64=self.encode_image(image),
            )
            for (number, kind), image in zip(
                CAROUSEL_SLIDE_ORDER, (hero_image, timeline_image, featured_image), strict=True
            )
        ]
        return CarouselV2Response(
            data=CarouselV2Data(
                generation_id=uuid4().hex if generation_id is None else generation_id,
                slides=slides,
            )
        )
