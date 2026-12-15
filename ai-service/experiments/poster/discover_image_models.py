from google import genai
from app.core.config import get_settings


def main():

    settings = get_settings()

    client = genai.Client(
        api_key=(
            settings.gemini_api_key
            .get_secret_value()
        )
    )

    print("=" * 60)
    print("IMAGE GENERATION MODEL DISCOVERY")
    print("=" * 60)

    found = 0

    try:

        for model in client.models.list():

            name = model.name or ""

            actions = (
                model.supported_actions or []
            )

            is_image_model = (
                "imagen" in name.lower()
                or "image" in name.lower()
                or "generateImages" in actions
            )

            if not is_image_model:
                continue

            found += 1

            print(f"\nModel: {name}")

            print(
                f"Display name: {model.display_name}"
            )

            print(
                f"Supported actions: {actions}"
            )

        print(f"\nModels found: {found}")

    finally:

        client.close()


if __name__ == "__main__":
    main()
