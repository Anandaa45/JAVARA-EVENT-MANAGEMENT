
import json
from functools import lru_cache
from pathlib import Path
from pydantic import ValidationError
from app.schemas.knowledge import (
    BrandKnowledge,
    CaptionKnowledge,
    CaptionReference,
    EventKnowledge,
    KnowledgeBase,
    SourceKnowledge,
    SourceReference,
    VisualKnowledge,
    VisualReference,
)


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_KNOWLEDGE_DIR = ROOT_DIR / "knowledge_base"


class KnowledgeLoadError(Exception):
    """Raised when the knowledge base cannot be loaded."""


class KnowledgeLoader:

    def __init__(
        self,
        knowledge_dir: Path | None = None
    ):
        self.knowledge_dir = (
            Path(knowledge_dir)
            if knowledge_dir is not None
            else DEFAULT_KNOWLEDGE_DIR
        )

        self.brand_dir = self.knowledge_dir / "brand"
        self.reference_dir = self.knowledge_dir / "references"

        self._knowledge: KnowledgeBase | None = None

    @staticmethod
    def _load_json(path: Path) -> dict:
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except FileNotFoundError as error:
            raise KnowledgeLoadError(
                f"Knowledge file not found: {path}"
            ) from error

        except (json.JSONDecodeError, UnicodeError) as error:
            raise KnowledgeLoadError(
                f"Invalid JSON content: {path}"
            ) from error

        except OSError as error:
            raise KnowledgeLoadError(
                f"Cannot read knowledge file: {path}"
            ) from error

        if not isinstance(data, dict):
            raise KnowledgeLoadError(
                f"Expected JSON object: {path}"
            )

        return data

    def _load_brand(self) -> BrandKnowledge:
        return BrandKnowledge(
            profile=self._load_json(
                self.brand_dir / "brand_profile.json"
            ),
            values=self._load_json(
                self.brand_dir / "brand_values.json"
            ),
            tone_of_voice=self._load_json(
                self.brand_dir / "tone_of_voice.json"
            ),
            visual_identity=self._load_json(
                self.brand_dir / "visual_identity.json"
            ),
            vocabulary=self._load_json(
                self.brand_dir / "vocabulary.json"
            ),
            content_rules=self._load_json(
                self.brand_dir / "content_rules.json"
            ),
        )

    def _validate_relationships(
        self,
        knowledge: KnowledgeBase
    ) -> None:

        captions = knowledge.captions.references
        events = knowledge.events.events
        visuals = knowledge.visuals.references
        sources = knowledge.sources.sources

        for name, records in [
            ("caption", captions),
            ("event", events),
            ("visual", visuals),
            ("source", sources),
        ]:
            ids = [record.id for record in records]

            if len(ids) != len(set(ids)):
                raise KnowledgeLoadError(
                    f"Duplicate {name} IDs detected."
                )

        event_map = {
            event.id: event for event in events
        }

        caption_map = {
            caption.id: caption for caption in captions
        }

        visual_map = {
            visual.id: visual for visual in visuals
        }

        source_ids = {
            source.id for source in sources
        }

        allowed_styles = {
            item["id"]
            for item in knowledge.brand.tone_of_voice[
                "caption_styles"
            ]
        }

        allowed_themes = {
            item["id"]
            for item in knowledge.brand.visual_identity[
                "color_themes"
            ]
        }

        for caption in captions:
            if caption.event_id not in event_map:
                raise KnowledgeLoadError(
                    f"{caption.id}: invalid event ID."
                )

            if caption.source_id not in source_ids:
                raise KnowledgeLoadError(
                    f"{caption.id}: invalid source ID."
                )

            if caption.style not in allowed_styles:
                raise KnowledgeLoadError(
                    f"{caption.id}: invalid caption style."
                )

        for visual in visuals:
            if visual.event_id not in event_map:
                raise KnowledgeLoadError(
                    f"{visual.id}: invalid event ID."
                )

            if visual.source_id not in source_ids:
                raise KnowledgeLoadError(
                    f"{visual.id}: invalid source ID."
                )

            if visual.theme not in allowed_themes:
                raise KnowledgeLoadError(
                    f"{visual.id}: invalid visual theme."
                )

        for event in events:
            if event.source_id not in source_ids:
                raise KnowledgeLoadError(
                    f"{event.id}: invalid source ID."
                )

            caption = caption_map.get(
                event.caption_reference_id
            )

            visual = visual_map.get(
                event.visual_reference_id
            )

            if (
                caption is None
                or caption.event_id != event.id
            ):
                raise KnowledgeLoadError(
                    f"{event.id}: invalid caption relationship."
                )

            if (
                visual is None
                or visual.event_id != event.id
            ):
                raise KnowledgeLoadError(
                    f"{event.id}: invalid visual relationship."
                )

    def load(
        self,
        force_reload: bool = False
    ) -> KnowledgeBase:

        if self._knowledge is not None and not force_reload:
            return self._knowledge

        try:
            knowledge = KnowledgeBase(
                brand=self._load_brand(),

                captions=CaptionKnowledge.model_validate(
                    self._load_json(
                        self.reference_dir / "captions.json"
                    )
                ),

                events=EventKnowledge.model_validate(
                    self._load_json(
                        self.reference_dir / "events.json"
                    )
                ),

                visuals=VisualKnowledge.model_validate(
                    self._load_json(
                        self.reference_dir / "visual_references.json"
                    )
                ),

                sources=SourceKnowledge.model_validate(
                    self._load_json(
                        self.knowledge_dir / "sources.json"
                    )
                ),
            )

            self._validate_relationships(knowledge)

        except ValidationError as error:
            raise KnowledgeLoadError(
                f"Knowledge schema validation failed:\n{error}"
            ) from error

        except (KeyError, TypeError) as error:
            raise KnowledgeLoadError(
                f"Invalid brand knowledge structure: {error}"
            ) from error

        self._knowledge = knowledge

        return knowledge

    def reload(self) -> KnowledgeBase:
        return self.load(force_reload=True)

    def get_brand(self) -> BrandKnowledge:
        return self.load().brand

    def get_caption_references(
        self,
        style: str | None = None
    ) -> list[CaptionReference]:

        references = self.load().captions.references

        if style is None:
            return list(references)

        return [
            reference
            for reference in references
            if reference.style == style
        ]

    def get_visual_references(
        self,
        theme: str | None = None
    ) -> list[VisualReference]:

        references = self.load().visuals.references

        if theme is None:
            return list(references)

        return [
            reference
            for reference in references
            if reference.theme == theme
        ]

    def get_source(
        self,
        source_id: str
    ) -> SourceReference | None:

        return next(
            (
                source
                for source in self.load().sources.sources
                if source.id == source_id
            ),
            None
        )

    def get_summary(self) -> dict:
        knowledge = self.load()

        return {
            "brand_name": knowledge.brand.profile[
                "brand_name"
            ],
            "knowledge_version": knowledge.brand.profile[
                "knowledge_version"
            ],
            "caption_count": len(
                knowledge.captions.references
            ),
            "event_count": len(
                knowledge.events.events
            ),
            "visual_count": len(
                knowledge.visuals.references
            ),
            "source_count": len(
                knowledge.sources.sources
            ),
            "caption_styles": [
                item["id"]
                for item in knowledge.brand.tone_of_voice[
                    "caption_styles"
                ]
            ],
            "visual_themes": [
                item["id"]
                for item in knowledge.brand.visual_identity[
                    "color_themes"
                ]
            ],
        }

@lru_cache(maxsize=1)
def get_knowledge_loader() -> KnowledgeLoader:
    return KnowledgeLoader()
