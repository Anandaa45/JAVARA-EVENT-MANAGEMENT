
import base64
import logging
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from PIL import Image
from app.clients.image_client import ImageGenerationClient
from app.schemas.poster import (
    PosterGenerationResult,
    PosterGenerationTimings,
    PosterOutput,
    PosterRequest,
    PosterResponse,
)
from app.services.background_remover import BackgroundRemover
from app.services.poster_composer import PosterComposer
from app.services.visual_prompt_generator import (
    VisualPromptGenerator,
)


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_OUTPUT_DIR = (
    PROJECT_ROOT / "outputs" / "posters"
)


class PosterGenerator:

    def __init__(
        self,
        visual_prompt_generator: VisualPromptGenerator | None = None,
        background_remover: BackgroundRemover | None = None,
        poster_composer: PosterComposer | None = None,
        output_dir: str | Path | None = None,
    ):
        self.visual_prompt_generator = (
            visual_prompt_generator
            if visual_prompt_generator is not None
            else VisualPromptGenerator()
        )

        self.background_remover = (
            background_remover
            if background_remover is not None
            else BackgroundRemover(
                threshold=140,
                feather_radius=0.5,
            )
        )

        self.poster_composer = (
            poster_composer
            if poster_composer is not None
            else PosterComposer()
        )

        self.output_dir = (
            Path(output_dir)
            if output_dir is not None
            else DEFAULT_OUTPUT_DIR
        )

    @staticmethod
    def _elapsed_ms(start_time: float) -> float:

        return round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

    def generate(
        self,
        request: PosterRequest,
        keep_intermediate: bool = False,
    ) -> PosterGenerationResult:

        generation_id = uuid4().hex

        total_start = time.perf_counter()

        generation_dir = (
            self.output_dir / generation_id
        )

        generation_dir.mkdir(
            parents=True,
            exist_ok=False,
        )

        poster_path = generation_dir / "poster.png"

        try:
            # Validate local assets before consuming API quota.
            self.poster_composer.template_manager.validate_assets()

            with TemporaryDirectory(
                prefix=f"javara_{generation_id}_"
            ) as temporary_dir:

                working_dir = (
                    generation_dir
                    if keep_intermediate
                    else Path(temporary_dir)
                )

                illustration_path = (
                    working_dir / "illustration.png"
                )

                transparent_path = (
                    working_dir / "illustration_transparent.png"
                )

                # Stage 1: Generate visual concept and prompt.
                logger.info(
                    "[%s] Generating visual prompt",
                    generation_id,
                )

                stage_start = time.perf_counter()

                visual_prompt = (
                    self.visual_prompt_generator.generate(
                        request
                    )
                )

                visual_prompt_ms = self._elapsed_ms(
                    stage_start
                )

                # Stage 2: Generate the illustration.
                logger.info(
                    "[%s] Generating illustration",
                    generation_id,
                )

                stage_start = time.perf_counter()

                with ImageGenerationClient() as client:
                    client.generate(
                        prompt=(
                            visual_prompt.illustration_prompt
                        ),
                        negative_prompt=(
                            visual_prompt.negative_prompt
                        ),
                        output_path=illustration_path,
                    )

                image_generation_ms = self._elapsed_ms(
                    stage_start
                )

                # Stage 3: Remove illustration background.
                logger.info(
                    "[%s] Removing illustration background",
                    generation_id,
                )

                stage_start = time.perf_counter()

                self.background_remover.remove_file(
                    input_path=illustration_path,
                    output_path=transparent_path,
                    crop=True,
                )

                background_removal_ms = self._elapsed_ms(
                    stage_start
                )

                # Stage 4: Compose the final poster.
                logger.info(
                    "[%s] Composing final poster",
                    generation_id,
                )

                stage_start = time.perf_counter()

                self.poster_composer.compose_file(
                    request=request,
                    illustration_path=transparent_path,
                    theme=visual_prompt.theme,
                    output_path=poster_path,
                )

                composition_ms = self._elapsed_ms(
                    stage_start
                )

            # Validate the final output.
            with Image.open(poster_path) as poster:
                poster.load()

                width, height = poster.size

                expected_size = (
                    self.poster_composer.layout.width,
                    self.poster_composer.layout.height,
                )

                if poster.size != expected_size:
                    raise ValueError(
                        "Unexpected poster dimensions."
                    )

                if poster.format != "PNG":
                    raise ValueError(
                        "Unexpected poster image format."
                    )

            timings = PosterGenerationTimings(
                visual_prompt_ms=visual_prompt_ms,
                image_generation_ms=image_generation_ms,
                background_removal_ms=background_removal_ms,
                composition_ms=composition_ms,
                total_ms=self._elapsed_ms(total_start),
            )

            result = PosterGenerationResult(
                generation_id=generation_id,
                theme=visual_prompt.theme,
                poster_path=poster_path,
                width=width,
                height=height,
                file_size_bytes=poster_path.stat().st_size,
                visual_prompt=visual_prompt,
                timings=timings,
            )

            logger.info(
                "[%s] Poster generation completed in %.2f ms",
                generation_id,
                timings.total_ms,
            )

            return result

        except Exception:
            logger.error(
                "[%s] Poster generation failed",
                generation_id,
            )

            # Remove incomplete output files.
            poster_path.unlink(missing_ok=True)

            # Preserve intermediate assets only when requested.
            if not keep_intermediate:
                generation_dir.rmdir()

            raise

    @staticmethod
    def build_response(
        result: PosterGenerationResult,
    ) -> PosterResponse:

        image_bytes = result.poster_path.read_bytes()

        encoded_image = base64.b64encode(
            image_bytes
        ).decode("ascii")

        return PosterResponse(
            data=PosterOutput(
                generation_id=result.generation_id,
                theme=result.theme,
                image_base64=encoded_image,
                width=result.width,
                height=result.height,
            )
        )
