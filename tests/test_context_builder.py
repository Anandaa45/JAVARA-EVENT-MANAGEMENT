
import json

import pytest

from app.services.context_builder import (
    ContextBuilder,
    ContextBuildError,
)

from app.services.knowledge_loader import (
    KnowledgeLoader,
)


@pytest.fixture
def builder():
    return ContextBuilder(
        loader=KnowledgeLoader()
    )


def test_caption_context_auto(builder):
    context = builder.build_caption_context()

    assert context.task == "caption"
    assert context.selection_mode == "auto"
    assert context.requested_style == "auto"
    assert context.output_language == "id"
    assert len(context.available_styles) == 3
    assert len(context.examples) == 4


@pytest.mark.parametrize(
    "style, expected_count",
    [
        ("cultural_storytelling", 1),
        ("curated_experience", 2),
        ("informative_announcement", 1),
    ]
)
def test_caption_context_manual(
    builder,
    style,
    expected_count
):
    context = builder.build_caption_context(
        style=style
    )

    assert context.selection_mode == "manual"
    assert context.requested_style == style
    assert len(context.available_styles) == 1
    assert len(context.examples) == expected_count

    assert all(
        example.style == style
        for example in context.examples
    )


def test_caption_reference_limit(builder):
    context = builder.build_caption_context(
        max_references=2
    )

    assert len(context.examples) == 2


def test_caption_without_references(builder):
    context = builder.build_caption_context(
        max_references=0
    )

    assert context.examples == []
    assert len(context.factual_guardrails) > 0


def test_balanced_caption_selection(builder):
    context = builder.build_caption_context(
        max_references=3
    )

    styles = {
        example.style
        for example in context.examples
    }

    assert len(styles) == 3


def test_invalid_caption_style(builder):
    with pytest.raises(
        ContextBuildError,
        match="Unknown caption style"
    ):
        builder.build_caption_context(
            style="invalid_style"
        )


def test_visual_context_auto(builder):
    context = builder.build_visual_context()

    assert context.task == "visual"
    assert context.selection_mode == "auto"
    assert len(context.available_themes) == 4
    assert len(context.examples) == 4


@pytest.mark.parametrize(
    "theme",
    [
        "heritage_beige",
        "forest_harvest",
        "golden_heritage",
        "tropical_culture",
    ]
)
def test_visual_context_manual(builder, theme):
    context = builder.build_visual_context(
        theme=theme
    )

    assert context.selection_mode == "manual"
    assert context.requested_theme == theme
    assert len(context.available_themes) == 1
    assert len(context.examples) == 1

    assert context.examples[0].theme == theme


def test_visual_reference_limit(builder):
    context = builder.build_visual_context(
        max_references=2
    )

    assert len(context.examples) == 2


def test_invalid_visual_theme(builder):
    with pytest.raises(
        ContextBuildError,
        match="Unknown visual theme"
    ):
        builder.build_visual_context(
            theme="invalid_theme"
        )


@pytest.mark.parametrize(
    "limit",
    [-1, 1.5, "2", True]
)
def test_invalid_reference_limit(builder, limit):
    with pytest.raises(ContextBuildError):
        builder.build_caption_context(
            max_references=limit
        )


def test_context_serialization(builder):
    context = builder.build_caption_context()

    serialized = builder.serialize(context)

    parsed = json.loads(serialized)

    assert parsed["task"] == "caption"
    assert parsed["output_language"] == "id"


def test_context_metrics(builder):
    context = builder.build_caption_context()

    metrics = builder.measure(context)

    assert metrics.character_count > 0
    assert metrics.word_count > 0
    assert metrics.reference_count == 4


def test_caption_context_excludes_visual_data(builder):
    context = builder.build_caption_context()

    data = context.model_dump()

    assert "visual_identity" not in data
    assert "available_themes" not in data
    assert "events" not in data
    assert "sources" not in data


def test_visual_context_excludes_caption_data(builder):
    context = builder.build_visual_context()

    data = context.model_dump()

    assert "vocabulary" not in data
    assert "tone_of_voice" not in data
    assert "events" not in data
    assert "sources" not in data

    assert all(
        "file_path" not in example.model_dump()
        for example in context.examples
    )


def test_context_does_not_modify_cached_knowledge(builder):
    context = builder.build_caption_context()

    context.brand_profile["brand_name"] = "MODIFIED"

    original = builder.loader.get_brand()

    assert original.profile["brand_name"] == "JAVARA"
