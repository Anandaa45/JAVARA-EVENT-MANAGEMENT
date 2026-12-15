
import json

from app.services.context_builder import (
    ContextBuilder,
    ContextBuildError,
)

from app.services.knowledge_loader import (
    KnowledgeLoadError,
)


def show_context(builder, context):
    print(f"Task: {context.task}")
    print(f"Mode: {context.selection_mode}")

    print("References:")

    for example in context.examples:
        print(f"  - {example.id}")

    metrics = builder.measure(context)

    print("\nMetrics:")

    print(
        metrics.model_dump_json(indent=4)
    )


def main():
    print("=" * 60)
    print("JAVARA - CONTEXT BUILDER TEST")
    print("=" * 60)

    builder = ContextBuilder()

    try:

        print("\n1. AUTO CAPTION CONTEXT")

        caption_auto = builder.build_caption_context()

        show_context(
            builder,
            caption_auto
        )

        print("\n2. MANUAL CAPTION CONTEXT")

        caption_manual = builder.build_caption_context(
            style="curated_experience"
        )

        show_context(
            builder,
            caption_manual
        )

        print("\n3. AUTO VISUAL CONTEXT")

        visual_auto = builder.build_visual_context()

        show_context(
            builder,
            visual_auto
        )

        print("\n4. MANUAL VISUAL CONTEXT")

        visual_manual = builder.build_visual_context(
            theme="forest_harvest"
        )

        show_context(
            builder,
            visual_manual
        )

        print("\n5. REFERENCE LIMIT TEST")

        limited = builder.build_caption_context(
            max_references=2
        )

        assert len(limited.examples) == 2

        print("[OK] Reference limit works.")

        print("\n6. BALANCED SELECTION TEST")

        balanced = builder.build_caption_context(
            max_references=3
        )

        selected_styles = {
            example.style
            for example in balanced.examples
        }

        assert len(selected_styles) == 3

        print("[OK] All caption styles represented.")

        print("\n7. SERIALIZATION TEST")

        serialized = builder.serialize(
            caption_auto,
            pretty=True
        )

        parsed = json.loads(serialized)

        assert parsed["task"] == "caption"

        print("[OK] Context serialization works.")

        print("\n8. INVALID STYLE TEST")

        try:
            builder.build_caption_context(
                style="unknown_style"
            )

        except ContextBuildError:
            print("[OK] Invalid style rejected.")

        else:
            raise AssertionError(
                "Invalid style was accepted."
            )

        print("\n" + "=" * 60)
        print("ALL CONTEXT BUILDER TESTS PASSED.")
        print("=" * 60)

    except (
        ContextBuildError,
        KnowledgeLoadError
    ) as error:

        print(f"\n[FAILED] {error}")

        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
