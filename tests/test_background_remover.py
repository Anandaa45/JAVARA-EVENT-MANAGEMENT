import pytest
from PIL import Image, ImageDraw

from app.services.background_remover import (
    BackgroundRemover,
)


@pytest.fixture
def remover():
    return BackgroundRemover(
        threshold=235,
        feather_radius=0,
    )


def test_remove_white_background(remover):
    image = Image.new(
        "RGB",
        (100, 100),
        "white",
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (25, 25, 74, 74),
        fill="#35482D",
    )

    result = remover.remove(
        image,
        crop=False,
    )

    assert result.mode == "RGBA"
    assert result.getpixel((0, 0))[3] == 0
    assert result.getpixel((50, 50))[3] == 255


def test_preserve_enclosed_white_objects(remover):
    image = Image.new(
        "RGB",
        (100, 100),
        "white",
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (20, 20, 79, 79),
        fill="black",
    )

    draw.rectangle(
        (35, 35, 64, 64),
        fill="white",
    )

    result = remover.remove(
        image,
        crop=False,
    )

    assert result.getpixel((0, 0))[3] == 0
    assert result.getpixel((50, 50))[3] == 255


def test_crop_transparent_margins(remover):
    image = Image.new(
        "RGB",
        (100, 100),
        "white",
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (25, 25, 74, 74),
        fill="black",
    )

    result = remover.remove(
        image,
        crop=True,
    )

    assert result.size == (50, 50)


def test_preserve_existing_transparency(remover):
    image = Image.new(
        "RGBA",
        (100, 100),
        (0, 0, 0, 0),
    )

    image.putpixel(
        (50, 50),
        (255, 255, 255, 128),
    )

    result = remover.remove(
        image,
        crop=False,
    )

    assert result.tobytes() == image.tobytes()


def test_reject_empty_image(remover):
    image = Image.new(
        "RGB",
        (100, 100),
        "white",
    )

    with pytest.raises(
        ValueError,
        match="empty image",
    ):
        remover.remove(image)


def test_remove_file(remover, tmp_path):
    input_path = tmp_path / "input.png"
    output_path = tmp_path / "output.png"

    image = Image.new(
        "RGB",
        (100, 100),
        "white",
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (25, 25, 74, 74),
        fill="black",
    )

    image.save(input_path)

    result = remover.remove_file(
        input_path,
        output_path,
    )

    assert result == output_path
    assert output_path.exists()
    assert input_path.exists()

    with Image.open(output_path) as output:
        assert output.mode == "RGBA"
        assert output.size == (50, 50)


def test_reject_invalid_threshold():
    with pytest.raises(ValueError):
        BackgroundRemover(threshold=256)


def test_reject_invalid_feather_radius():
    with pytest.raises(ValueError):
        BackgroundRemover(feather_radius=-1)
