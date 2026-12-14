from datetime import date
import pytest
from PIL import Image, ImageDraw
from app.schemas.poster import PosterRequest
from app.services.poster_composer import PosterComposer
from app.services.template_manager import THEME_CONFIGS


@pytest.fixture
def composer():
    return PosterComposer()


@pytest.fixture
def request_data():
    return PosterRequest(
        event_name="Future Table",
        description="Indonesian food heritage event.",
        event_date=date(2026, 12, 28),
        event_time="18.00 WIB",
        location="Jakarta, Indonesia",
        price="Rp150.000",
        theme="auto",
    )


@pytest.fixture
def illustration():
    image = Image.new(
        "RGBA",
        (512, 512),
        (0, 0, 0, 0),
    )

    draw = ImageDraw.Draw(image)

    draw.ellipse(
        (80, 80, 432, 432),
        fill="#35482D",
    )

    return image


def test_format_event_date(composer):
    result = composer.format_event_date(
        date(2026, 12, 28)
    )

    assert result == "28 Desember 2026"


def test_build_event_details(
    composer,
    request_data,
):
    result = composer.build_event_details(
        request_data
    )

    assert result == (
        "28 Desember 2026\n"
        "18.00 WIB\n"
        "Jakarta, Indonesia\n"
        "Rp150.000"
    )


def test_missing_event_details(composer):
    request = PosterRequest(
        event_name="Future Table",
        description="Test event.",
    )

    assert composer.build_event_details(request) == ""


@pytest.mark.parametrize(
    "theme",
    list(THEME_CONFIGS),
)
def test_compose_all_themes(
    composer,
    request_data,
    illustration,
    theme,
):
    poster = composer.compose(
        request=request_data,
        illustration=illustration,
        theme=theme,
    )

    assert poster.size == (1080, 1440)
    assert poster.mode == "RGB"


def test_compose_minimal_request(
    composer,
    illustration,
):
    request = PosterRequest(
        event_name="Future Table",
        description="Test event.",
    )

    poster = composer.compose(
        request=request,
        illustration=illustration,
        theme="heritage_beige",
    )

    assert poster.size == (1080, 1440)


def test_compose_file(
    composer,
    request_data,
    illustration,
    tmp_path,
):
    input_path = tmp_path / "illustration.png"
    output_path = tmp_path / "poster.png"

    illustration.save(input_path)

    result = composer.compose_file(
        request=request_data,
        illustration_path=input_path,
        theme="heritage_beige",
        output_path=output_path,
    )

    assert result == output_path
    assert output_path.exists()
    assert input_path.exists()

    with Image.open(output_path) as poster:
        assert poster.format == "PNG"
        assert poster.size == (1080, 1440)
        assert poster.mode == "RGB"


def test_reject_missing_illustration(
    composer,
    request_data,
    tmp_path,
):
    with pytest.raises(
        FileNotFoundError,
        match="Illustration not found",
    ):
        composer.compose_file(
            request=request_data,
            illustration_path=tmp_path / "missing.png",
            theme="heritage_beige",
            output_path=tmp_path / "poster.png",
        )


def test_reject_empty_illustration(
    composer,
    request_data,
):
    illustration = Image.new(
        "RGBA",
        (100, 100),
        (0, 0, 0, 0),
    )

    with pytest.raises(
        ValueError,
        match="Illustration image is empty",
    ):
        composer.compose(
            request=request_data,
            illustration=illustration,
            theme="heritage_beige",
        )


def test_reject_opaque_illustration(
    composer,
    request_data,
):
    illustration = Image.new(
        "RGBA",
        (100, 100),
        (255, 255, 255, 255),
    )

    with pytest.raises(
        ValueError,
        match="transparent background",
    ):
        composer.compose(
            request=request_data,
            illustration=illustration,
            theme="heritage_beige",
        )


def test_reject_theme_mismatch(
    composer,
    request_data,
    illustration,
):
    request = request_data.model_copy(
        update={"theme": "forest_harvest"}
    )

    with pytest.raises(
        ValueError,
        match="does not match",
    ):
        composer.compose(
            request=request,
            illustration=illustration,
            theme="heritage_beige",
        )


def test_preserve_illustration(
    composer,
    request_data,
    illustration,
):
    original = illustration.tobytes()

    composer.compose(
        request=request_data,
        illustration=illustration,
        theme="heritage_beige",
    )

    assert illustration.tobytes() == original
