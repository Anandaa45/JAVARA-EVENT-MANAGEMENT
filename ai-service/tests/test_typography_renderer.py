import pytest
from PIL import Image
from app.services.template_manager import (
    TemplateManager,
)
from app.services.typography_renderer import (
    TypographyRenderer,
)


@pytest.fixture
def renderer():
    return TypographyRenderer()


@pytest.fixture
def font_path():
    return TemplateManager().heading_font_path


def test_fit_short_title(renderer, font_path):
    result = renderer.fit_text(
        text="Future Table",
        font_path=font_path,
        box=(0, 0, 936, 250),
        max_font_size=100,
        min_font_size=28,
    )

    assert result.width <= 936
    assert result.height <= 250
    assert result.font_size == 100


def test_fit_long_title(renderer, font_path):
    result = renderer.fit_text(
        text=(
            "Merayakan Keanekaragaman Hayati "
            "dan Warisan Pangan Indonesia"
        ),
        font_path=font_path,
        box=(0, 0, 936, 250),
        max_font_size=100,
        min_font_size=28,
    )

    assert result.width <= 936
    assert result.height <= 250


def test_wrap_long_word(renderer, font_path):
    result = renderer.fit_text(
        text="ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 2,
        font_path=font_path,
        box=(0, 0, 200, 600),
        max_font_size=40,
        min_font_size=18,
    )

    assert result.width <= 200
    assert "\n" in result.text


def test_preserve_line_breaks(renderer, font_path):
    result = renderer.fit_text(
        text="28 Desember 2026\nJakarta",
        font_path=font_path,
        box=(0, 0, 900, 250),
        max_font_size=40,
        min_font_size=18,
    )

    assert "\n" in result.text


def test_render_text(renderer, font_path):
    image = Image.new(
        "RGBA",
        (1080, 1440),
        "white",
    )

    original = image.tobytes()

    result = renderer.render(
        image=image,
        text="Future Table",
        font_path=font_path,
        box=(72, 190, 1008, 440),
        color="#35482D",
        max_font_size=100,
        min_font_size=28,
    )

    assert image.tobytes() != original
    assert result.font_size >= 28


def test_reject_empty_text(renderer, font_path):
    with pytest.raises(
        ValueError,
        match="Text cannot be empty",
    ):
        renderer.fit_text(
            text=" ",
            font_path=font_path,
            box=(0, 0, 500, 200),
            max_font_size=72,
            min_font_size=28,
        )


def test_reject_invalid_box(renderer, font_path):
    with pytest.raises(
        ValueError,
        match="Invalid text bounding box",
    ):
        renderer.fit_text(
            text="Future Table",
            font_path=font_path,
            box=(100, 100, 50, 50),
            max_font_size=72,
            min_font_size=28,
        )


def test_reject_text_overflow(renderer, font_path):
    with pytest.raises(
        ValueError,
        match="Text does not fit",
    ):
        renderer.fit_text(
            text="Future Table",
            font_path=font_path,
            box=(0, 0, 1, 1),
            max_font_size=72,
            min_font_size=28,
        )
