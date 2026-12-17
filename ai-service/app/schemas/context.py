from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class ContextModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )


class CaptionExample(ContextModel):
    id: str
    language: str
    style: str
    themes: list[str]
    original_caption: str
    writing_patterns: list[str]


class VisualExample(ContextModel):
    id: str
    theme: str
    art_style: str
    background: str
    subjects: list[str]
    composition: list[str]
    mood: list[str]


class CaptionContext(ContextModel):
    task: Literal["caption"] = "caption"

    knowledge_version: str
    output_language: Literal["id"] = "id"

    selection_mode: Literal["auto", "manual"]
    requested_style: str

    brand_profile: dict[str, Any]
    brand_values: dict[str, Any]
    tone_of_voice: dict[str, Any]
    vocabulary: dict[str, Any]

    available_styles: list[dict[str, Any]]

    factual_guardrails: list[str]
    caption_rules: list[str]
    reference_rules: list[str]

    missing_information: dict[str, Any]

    examples: list[CaptionExample] = Field(
        default_factory=list
    )


class VisualContext(ContextModel):
    task: Literal["visual"] = "visual"

    knowledge_version: str

    selection_mode: Literal["auto", "manual"]
    requested_theme: str

    brand_profile: dict[str, Any]
    art_direction: dict[str, Any]
    artwork_rules: dict[str, Any]

    available_themes: list[dict[str, Any]]

    visual_rules: list[str]
    generation_rules: list[str]

    examples: list[VisualExample] = Field(
        default_factory=list
    )

class ContextMetrics(ContextModel):
    character_count: int = Field(ge=0)
    word_count: int = Field(ge=0)
    reference_count: int = Field(ge=0)
