import pytest
from app.services.template_manager import (
    THEME_CONFIGS,
    TemplateManager,
)


@pytest.fixture
def manager():
    return TemplateManager()


def test_validate_assets(manager):
    manager.validate_assets()


@pytest.mark.parametrize(
    "theme",
    list(THEME_CONFIGS),
)
def test_load_background(manager, theme):
    image = manager.load_background(theme)

    assert image.size == (1080, 1440)
    assert image.mode == "RGBA"


def test_load_logo(manager):
    logo = manager.load_logo()

    assert logo.mode == "RGBA"
    assert logo.getchannel("A").getbbox() is not None


def test_load_fonts(manager):
    assert manager.get_heading_font(72).size == 72
    assert manager.get_body_font(32).size == 32


def test_reject_invalid_theme(manager):
    with pytest.raises(
        ValueError,
        match="Unsupported poster theme",
    ):
        manager.get_theme_config("invalid")


def test_missing_assets(tmp_path):
    manager = TemplateManager(
        assets_dir=tmp_path,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing poster assets",
    ):
        manager.validate_assets()
