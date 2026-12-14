from app.services.template_manager import (
    THEME_CONFIGS,
    TemplateManager,
)


def main() -> None:
    manager = TemplateManager()

    print("=" * 60)
    print("JAVARA TEMPLATE MANAGER TEST")
    print("=" * 60)

    manager.validate_assets()

    print("Asset validation: PASSED")

    for theme in THEME_CONFIGS:
        config = manager.get_theme_config(theme)
        background = manager.load_background(theme)

        print("-" * 60)
        print(f"Theme: {theme}")
        print(f"Background: {config.background_color}")
        print(f"Text color: {config.text_color}")
        print(f"Accent color: {config.accent_color}")
        print(f"Template size: {background.size}")
        print(f"Template mode: {background.mode}")

    logo = manager.load_logo()

    print("-" * 60)
    print(f"Logo size: {logo.size}")
    print(f"Logo mode: {logo.mode}")

    heading_font = manager.get_heading_font(72)
    body_font = manager.get_body_font(32)

    print(f"Heading font: {heading_font.getname()}")
    print(f"Body font: {body_font.getname()}")

    print("=" * 60)
    print("Template manager test completed.")


if __name__ == "__main__":
    main()
