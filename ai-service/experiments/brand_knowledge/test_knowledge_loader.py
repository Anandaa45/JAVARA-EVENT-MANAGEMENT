
import json

from app.services.knowledge_loader import (
    KnowledgeLoadError,
    get_knowledge_loader,
)


def main():
    print("=" * 60)
    print("JAVARA - KNOWLEDGE LOADER TEST")
    print("=" * 60)

    loader = get_knowledge_loader()

    try:
        knowledge = loader.load()

        print("\n[OK] Knowledge base loaded successfully.")

        print("\n1. KNOWLEDGE SUMMARY")

        summary = loader.get_summary()

        print(
            json.dumps(
                summary,
                indent=4,
                ensure_ascii=False
            )
        )

        print("\n2. BRAND PROFILE")

        print(
            knowledge.brand.profile["brand_description"]
        )

        print("\n3. CAPTION FILTERING")

        for style in summary["caption_styles"]:

            references = loader.get_caption_references(
                style=style
            )

            print(f"\nStyle: {style}")

            for reference in references:
                print(f"  - {reference.id}")

        print("\n4. VISUAL FILTERING")

        for theme in summary["visual_themes"]:

            references = loader.get_visual_references(
                theme=theme
            )

            print(f"\nTheme: {theme}")

            for reference in references:
                print(f"  - {reference.id}")

        print("\n5. SOURCE LOOKUP")

        source = loader.get_source("SRC001")

        if source is not None:
            print(
                source.model_dump_json(indent=4)
            )

        print("\n6. CACHE TEST")

        first_load = loader.load()
        second_load = loader.load()

        assert first_load is second_load

        print("[OK] Cached knowledge is reused.")

        print("\n7. RELOAD TEST")

        reloaded = loader.reload()

        assert reloaded is not first_load

        print("[OK] Knowledge base reloaded.")

        print("\n" + "=" * 60)
        print("ALL KNOWLEDGE LOADER TESTS PASSED.")
        print("=" * 60)

    except KnowledgeLoadError as error:
        print(f"\n[FAILED] {error}")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
