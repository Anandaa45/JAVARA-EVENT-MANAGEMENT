
import json
import shutil

import pytest

from app.services.knowledge_loader import (
    DEFAULT_KNOWLEDGE_DIR,
    KnowledgeLoader,
    KnowledgeLoadError,
    get_knowledge_loader,
)


@pytest.fixture
def loader():
    return KnowledgeLoader()


@pytest.fixture
def temporary_knowledge(tmp_path):
    destination = tmp_path / "knowledge_base"

    shutil.copytree(
        DEFAULT_KNOWLEDGE_DIR,
        destination,
        ignore=shutil.ignore_patterns("posters")
    )

    return destination


def test_load_knowledge(loader):
    knowledge = loader.load()

    assert knowledge.brand.profile["brand_name"] == "JAVARA"


def test_reference_counts(loader):
    knowledge = loader.load()

    assert len(knowledge.captions.references) >= 4
    assert len(knowledge.events.events) >= 4
    assert len(knowledge.visuals.references) >= 4
    assert len(knowledge.sources.sources) >= 7


@pytest.mark.parametrize(
    "style",
    [
        "cultural_storytelling",
        "curated_experience",
        "informative_announcement",
    ]
)
def test_caption_filtering(loader, style):
    references = loader.get_caption_references(
        style=style
    )

    assert len(references) > 0

    assert all(
        reference.style == style
        for reference in references
    )


def test_unknown_caption_style(loader):
    references = loader.get_caption_references(
        style="unknown_style"
    )

    assert references == []


def test_visual_filtering(loader):
    references = loader.get_visual_references(
        theme="heritage_beige"
    )

    assert len(references) > 0

    assert all(
        reference.theme == "heritage_beige"
        for reference in references
    )


def test_source_lookup(loader):
    source = loader.get_source("SRC001")

    assert source is not None
    assert source.id == "SRC001"


def test_unknown_source(loader):
    assert loader.get_source("UNKNOWN") is None


def test_knowledge_cache(loader):
    first = loader.load()
    second = loader.load()

    assert first is second


def test_reload(loader):
    first = loader.load()
    second = loader.reload()

    assert first is not second


def test_shared_loader():
    assert (
        get_knowledge_loader()
        is get_knowledge_loader()
    )


def test_missing_knowledge_file(tmp_path):
    loader = KnowledgeLoader(
        knowledge_dir=tmp_path
    )

    with pytest.raises(KnowledgeLoadError):
        loader.load()


def test_invalid_json(temporary_knowledge):
    path = (
        temporary_knowledge
        / "brand"
        / "brand_profile.json"
    )

    path.write_text(
        "{invalid json}",
        encoding="utf-8"
    )

    loader = KnowledgeLoader(
        knowledge_dir=temporary_knowledge
    )

    with pytest.raises(
        KnowledgeLoadError,
        match="Invalid JSON"
    ):
        loader.load()


def test_invalid_schema(temporary_knowledge):
    path = (
        temporary_knowledge
        / "references"
        / "captions.json"
    )

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    data["references"][0]["original_caption"] = None

    path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    loader = KnowledgeLoader(
        knowledge_dir=temporary_knowledge
    )

    with pytest.raises(
        KnowledgeLoadError,
        match="schema validation failed"
    ):
        loader.load()


def test_invalid_relationship(temporary_knowledge):
    path = (
        temporary_knowledge
        / "references"
        / "captions.json"
    )

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    data["references"][0]["event_id"] = "UNKNOWN"

    path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    loader = KnowledgeLoader(
        knowledge_dir=temporary_knowledge
    )

    with pytest.raises(
        KnowledgeLoadError,
        match="invalid event ID"
    ):
        loader.load()
