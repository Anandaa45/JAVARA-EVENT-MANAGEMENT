
import json

from app.core.config import get_settings
from app.core.exceptions import ConfigurationError


def main():

    print("=" * 60)
    print("JAVARA - APPLICATION SETTINGS TEST")
    print("=" * 60)

    try:

        settings = get_settings()

        print("\n[OK] Application settings loaded.")

        print("\n1. CONFIGURATION SUMMARY")

        print(
            json.dumps(
                settings.get_summary(),
                indent=4,
                ensure_ascii=False,
            )
        )

        print("\n2. SECRET PROTECTION TEST")

        masked_key = str(
            settings.gemini_api_key
        )

        assert masked_key == "**********"

        print(
            f"[OK] API key masked: {masked_key}"
        )

        print("\n3. CONFIGURATION TYPE TEST")

        assert isinstance(settings.app_port, int)

        assert isinstance(
            settings.gemini_temperature,
            float
        )

        assert isinstance(
            settings.poster_width,
            int
        )

        print("[OK] Configuration types are valid.")

        print("\n4. SETTINGS CACHE TEST")

        first = get_settings()
        second = get_settings()

        assert first is second

        print("[OK] Cached settings are reused.")

        print("\n" + "=" * 60)
        print("ALL APPLICATION SETTINGS TESTS PASSED.")
        print("=" * 60)

    except ConfigurationError as error:

        print(f"\n[FAILED] {error}")

        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
