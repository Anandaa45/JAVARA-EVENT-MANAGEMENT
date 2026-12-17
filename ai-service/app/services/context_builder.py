from copy import deepcopy

from app.schemas.context import (
    CaptionContext,
    CaptionExample,
    ContextMetrics,
    VisualContext,
    VisualExample,
)

from app.schemas.knowledge import CaptionReference

from app.services.knowledge_loader import (
    KnowledgeLoader,
    get_knowledge_loader,
)


class ContextBuildError(Exception):
    """Raised when an AI context cannot be built."""


class ContextBuilder:

    def __init__(
        self,
        loader: KnowledgeLoader | None = None
    ):
        self.loader = (
            loader
            if loader is not None
            else get_knowledge_loader()
        )

    @staticmethod
    def _validate_reference_limit(
        max_references: int
    ) -> None:

        if (
            type(max_references) is not int
            or max_references < 0
        ):
            raise ContextBuildError(
                "max_references must be a non-negative integer."
            )

    @staticmethod
    def _balance_caption_references(
        references: list[CaptionReference],
        style_ids: list[str]
    ) -> list[CaptionReference]:

        groups = {
            style: [
                reference
                for reference in references
                if reference.style == style
            ]
            for style in style_ids
        }

        ordered = []

        while any(groups.values()):
            for style in style_ids:
                if groups[style]:
                    ordered.append(
                        groups[style].pop(0)
                    )

        return ordered

    def build_caption_context(
        self,
        style: str = "auto",
        max_references: int = 4
    ) -> CaptionContext:

        self._validate_reference_limit(
            max_references
        )

        knowledge = self.loader.load()
        brand = knowledge.brand

        styles = brand.tone_of_voice[
            "caption_styles"
        ]

        style_ids = [
            item["id"] for item in styles
        ]

        if style != "auto" and style not in style_ids:
            raise ContextBuildError(
                f"Unknown caption style: {style}"
            )

        if style == "auto":

            references = list(
                knowledge.captions.references
            )

            references = self._balance_caption_references(
                references,
                style_ids
            )

            available_styles = styles

        else:

            references = [
                reference
                for reference in knowledge.captions.references
                if reference.style == style
            ]

            available_styles = [
                item
                for item in styles
                if item["id"] == style
            ]

        references = references[:max_references]

        examples = [
            CaptionExample(
                id=reference.id,
                language=reference.language,
                style=reference.style,
                themes=reference.themes,
                original_caption=reference.original_caption,
                writing_patterns=reference.writing_patterns,
            )
            for reference in references
        ]

        tone_of_voice = {
            key: value
            for key, value in brand.tone_of_voice.items()
            if key not in {
                "caption_styles",
                "style_selection"
            }
        }

        return CaptionContext(
            knowledge_version=brand.profile[
                "knowledge_version"
            ],

            selection_mode=(
                "auto" if style == "auto" else "manual"
            ),

            requested_style=style,

            brand_profile=deepcopy(brand.profile),
            brand_values=deepcopy(brand.values),
            tone_of_voice=deepcopy(tone_of_voice),
            vocabulary=deepcopy(brand.vocabulary),

            available_styles=deepcopy(
                available_styles
            ),

            factual_guardrails=brand.content_rules[
                "factual_guardrails"
            ],

            caption_rules=brand.content_rules[
                "caption_rules"
            ],

            reference_rules=brand.content_rules[
                "reference_rules"
            ] + knowledge.captions.usage_rules,

            missing_information=deepcopy(
                brand.content_rules[
                    "missing_information"
                ]
            ),

            examples=examples,
        )

    def build_visual_context(
        self,
        theme: str = "auto",
        max_references: int = 4
    ) -> VisualContext:

        self._validate_reference_limit(
            max_references
        )

        knowledge = self.loader.load()
        brand = knowledge.brand

        themes = brand.visual_identity[
            "color_themes"
        ]

        theme_ids = [
            item["id"] for item in themes
        ]

        if theme != "auto" and theme not in theme_ids:
            raise ContextBuildError(
                f"Unknown visual theme: {theme}"
            )

        if theme == "auto":

            references = list(
                knowledge.visuals.references
            )

            available_themes = themes

        else:

            references = [
                reference
                for reference in knowledge.visuals.references
                if reference.theme == theme
            ]

            available_themes = [
                item
                for item in themes
                if item["id"] == theme
            ]

        references = references[:max_references]

        examples = [
            VisualExample(
                id=reference.id,
                theme=reference.theme,
                art_style=reference.art_style,
                background=reference.background,
                subjects=reference.subjects,
                composition=reference.composition,
                mood=reference.mood,
            )
            for reference in references
        ]

        visual_profile = {
            "brand_name": brand.profile[
                "brand_name"
            ],
            "brand_description": brand.profile[
                "brand_description"
            ],
            "brand_positioning": brand.profile[
                "brand_positioning"
            ],
        }

        return VisualContext(
            knowledge_version=brand.profile[
                "knowledge_version"
            ],

            selection_mode=(
                "auto" if theme == "auto" else "manual"
            ),

            requested_theme=theme,

            brand_profile=deepcopy(visual_profile),

            art_direction=deepcopy(
                brand.visual_identity["art_direction"]
            ),

            artwork_rules=deepcopy(
                brand.visual_identity["artwork"]
            ),

            available_themes=deepcopy(
                available_themes
            ),

            visual_rules=brand.content_rules[
                "visual_rules"
            ],

            generation_rules=knowledge.visuals.generation_rules,

            examples=examples,
        )

    @staticmethod
    def serialize(
        context: CaptionContext | VisualContext,
        pretty: bool = False
    ) -> str:

        return context.model_dump_json(
            indent=2 if pretty else None
        )

    @staticmethod
    def measure(
        context: CaptionContext | VisualContext
    ) -> ContextMetrics:

        serialized = context.model_dump_json()

        return ContextMetrics(
            character_count=len(serialized),
            word_count=len(serialized.split()),
            reference_count=len(context.examples),
        )
