from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from app.clients.image_client import ImageGenerationClient
from app.schemas.visual_v2 import PhotographyPromptOutput


@dataclass(frozen=True)
class PhotographyBackgrounds:
    hero: Image.Image
    featured: Image.Image | None = None


class PhotographyBackgroundGenerator:
    def __init__(self, client: ImageGenerationClient | None = None) -> None:
        self.client = client

    def generate(self, prompts: PhotographyPromptOutput) -> PhotographyBackgrounds:
        client_context = (
            nullcontext(self.client) if self.client is not None else ImageGenerationClient()
        )
        with client_context as client, TemporaryDirectory(prefix="javara_photography_") as directory:
            working_dir = Path(directory)
            hero = self._generate_background(client, prompts.hero_prompt, working_dir / "hero.png")
            try:
                featured = None
                if prompts.featured_prompt is not None:
                    featured = self._generate_background(
                        client, prompts.featured_prompt, working_dir / "featured.png"
                    )
                return PhotographyBackgrounds(hero=hero, featured=featured)
            except Exception:
                hero.close()
                raise

    @staticmethod
    def _generate_background(
        client: ImageGenerationClient, prompt: str, output_path: Path
    ) -> Image.Image:
        path = client.generate(prompt=prompt, output_path=output_path, style="photography")
        with Image.open(path) as image:
            return image.convert("RGB")
