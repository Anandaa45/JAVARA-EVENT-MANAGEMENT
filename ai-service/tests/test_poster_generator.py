import base64
from io import BytesIO
from unittest.mock import patch
import pytest
from PIL import Image, ImageDraw
from app.schemas.poster import (
    PosterRequest,
    VisualPromptOutput,
)
from app.services.poster_generator import PosterGenerator


@pytest.fixture
def request_data():
    return PosterRequest(
        event_name="Future Table",
        description="Indonesian food heritage event.",
        theme="auto",
    )


@pytest.fixture
def visual_prompt():
    return VisualPromptOutput(
        theme="heritage_beige",
        visual_concept="Ilustrasi rempah Nusantara.",
        main_subjects=[
            "ginger",
            "turmeric",
            "cloves",
        ],
        illustration_prompt=(
            "Vintage botanical illustration of spices."
        ),
        negative_prompt="Text, logos, people.",
    )


@pytest.fixture
def generator(tmp_path):
    return PosterGenerator(
        output_dir=tmp_path / "posters"
    )


def create_mock_illustration(
    prompt,
    output_path,
    negative_prompt=None,
):
    """synthetic illustration without API"""

    image = Image.new(
        "RGB",
        (512, 512),
        "white",
    )

    draw = ImageDraw.Draw(image)

    draw.ellipse(
        (80, 80, 432, 432),
        fill="#35482D",
    )

    image.save(
        output_path,
        format="PNG",
    )

    return output_path


@pytest.fixture
def mocked_providers(
    generator,
    visual_prompt,
):
    with patch.object(
        generator.visual_prompt_generator,
        "generate",
        return_value=visual_prompt,
    ) as prompt_mock:

        with patch(
            "app.services.poster_generator.ImageGenerationClient"
        ) as client_mock:

            image_client = (
                client_mock.return_value
                .__enter__.return_value
            )

            image_client.generate.side_effect = (
                create_mock_illustration
            )

            yield prompt_mock, image_client


def test_generate_poster(
    generator,
    request_data,
    mocked_providers,
):
    result = generator.generate(request_data)

    assert result.poster_path.exists()
    assert result.width == 1080
    assert result.height == 1440
    assert result.format == "PNG"
    assert result.theme == "heritage_beige"
    assert result.file_size_bytes > 0

    with Image.open(result.poster_path) as image:
        assert image.size == (1080, 1440)
        assert image.format == "PNG"


def test_provider_calls(
    generator,
    request_data,
    mocked_providers,
):
    prompt_mock, image_client = mocked_providers

    generator.generate(request_data)

    prompt_mock.assert_called_once_with(
        request_data
    )

    image_client.generate.assert_called_once()


def test_keep_intermediate_files(
    generator,
    request_data,
    mocked_providers,
):
    result = generator.generate(
        request_data,
        keep_intermediate=True,
    )

    directory = result.poster_path.parent

    assert (
        directory / "illustration.png"
    ).exists()

    assert (
        directory / "illustration_transparent.png"
    ).exists()

    assert result.poster_path.exists()


def test_remove_intermediate_files(
    generator,
    request_data,
    mocked_providers,
):
    result = generator.generate(
        request_data,
        keep_intermediate=False,
    )

    files = list(
        result.poster_path.parent.iterdir()
    )

    assert len(files) == 1
    assert files[0].name == "poster.png"


def test_unique_generation_ids(
    generator,
    request_data,
    mocked_providers,
):
    first = generator.generate(request_data)
    second = generator.generate(request_data)

    assert first.generation_id != second.generation_id

    assert first.poster_path != second.poster_path


def test_generation_timings(
    generator,
    request_data,
    mocked_providers,
):
    result = generator.generate(request_data)

    timings = result.timings.model_dump()

    assert all(
        value >= 0
        for value in timings.values()
    )

    assert result.timings.total_ms > 0


def test_build_response(
    generator,
    request_data,
    mocked_providers,
):
    result = generator.generate(request_data)

    response = generator.build_response(result)

    assert response.success is True

    assert (
        response.data.generation_id
        == result.generation_id
    )

    assert response.data.theme == result.theme
    assert response.data.mime_type == "image/png"

    decoded = base64.b64decode(
        response.data.image_base64,
        validate=True,
    )

    assert decoded == result.poster_path.read_bytes()

    with Image.open(BytesIO(decoded)) as image:
        assert image.size == (1080, 1440)
        assert image.format == "PNG"


def test_background_removal_configuration(generator):
    assert generator.background_remover.threshold == 140

    assert (
        generator.background_remover.feather_radius
        == 0.5
    )


def test_prompt_failure_cleanup(
    generator,
    request_data,
    mocked_providers,
):
    prompt_mock, image_client = mocked_providers

    prompt_mock.side_effect = RuntimeError(
        "Visual prompt generation failed."
    )

    with pytest.raises(
        RuntimeError,
        match="Visual prompt generation failed",
    ):
        generator.generate(request_data)

    image_client.generate.assert_not_called()

    assert not list(
        generator.output_dir.iterdir()
    )


def test_image_failure_cleanup(
    generator,
    request_data,
    mocked_providers,
):
    _, image_client = mocked_providers

    image_client.generate.side_effect = RuntimeError(
        "Image generation failed."
    )

    with pytest.raises(
        RuntimeError,
        match="Image generation failed",
    ):
        generator.generate(request_data)

    assert not list(
        generator.output_dir.iterdir()
    )


def test_manual_theme(
    generator,
    request_data,
    visual_prompt,
    mocked_providers,
):
    prompt_mock, _ = mocked_providers

    manual_request = request_data.model_copy(
        update={"theme": "forest_harvest"}
    )

    prompt_mock.return_value = visual_prompt.model_copy(
        update={"theme": "forest_harvest"}
    )

    result = generator.generate(manual_request)

    assert result.theme == "forest_harvest"
