from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class KnowledgeModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

# Capt reference
class CaptionReference(KnowledgeModel):
    id: str
    event_id: str
    source_id: str
    language: Literal["id", "en"]
    style: str
    themes: list[str]
    original_caption: str = Field(min_length=1)
    writing_patterns: list[str]

class CaptionKnowledge(KnowledgeModel):
    version: str
    purpose: str
    output_language: Literal["id"]
    references: list[CaptionReference]
    usage_rules: list[str]

# Visual reference
class VisualReference(KnowledgeModel):
    id: str
    event_id: str
    source_id: str
    file_path: str | None = None
    theme: str
    art_style: str
    background: str
    subjects: list[str]
    composition: list[str]
    mood: list[str]

class VisualKnowledge(KnowledgeModel):
    version: str
    purpose: str
    references: list[VisualReference]
    generation_rules: list[str]


# Source regist
class SourceReference(KnowledgeModel):
    id: str
    title: str
    type: str
    platform: str | None = None
    provided_by: str | None = None
    url: str | None = None
    file_path: str | None = None
    verification_status: str | None = None
    materials: list[str] = Field(default_factory=list)
    usage: list[str] = Field(default_factory=list)

class SourceKnowledge(KnowledgeModel):
    version: str
    sources: list[SourceReference]

# History event reference
class EventSession(KnowledgeModel):
    name: str
    start_time: str
    end_time: str | None = None
    price: int | None = Field(default=None, ge=0)
    currency: str | None = None
    price_unit: str | None = None
    limited_seats: bool | None = None

class EventHost(KnowledgeModel):
    name: str
    role: str

class EventReference(KnowledgeModel):
    id: str
    source_id: str
    event_name: str
    event_types: list[str]
    date: str
    timezone: str
    venue: str
    address: str | None = None
    description: str
    initiative: str | None = None
    collaborators: list[str] = Field(default_factory=list)
    featured_regions: list[str] = Field(default_factory=list)
    featured_communities: list[str] = Field(default_factory=list)
    host: EventHost | None = None
    sessions: list[EventSession]
    caption_reference_id: str
    visual_reference_id: str


class EventKnowledge(KnowledgeModel):
    version: str
    purpose: str
    events: list[EventReference]
    usage_rules: list[str]

# Static brand knowledge
class BrandKnowledge(KnowledgeModel):
    profile: dict[str, Any]
    values: dict[str, Any]
    tone_of_voice: dict[str, Any]
    visual_identity: dict[str, Any]
    vocabulary: dict[str, Any]
    content_rules: dict[str, Any]


# Complete knowledge base
class KnowledgeBase(KnowledgeModel):
    brand: BrandKnowledge
    captions: CaptionKnowledge
    events: EventKnowledge
    visuals: VisualKnowledge
    sources: SourceKnowledge
