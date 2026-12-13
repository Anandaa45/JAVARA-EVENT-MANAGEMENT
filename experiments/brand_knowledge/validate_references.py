
import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = ROOT_DIR / "knowledge_base"
REFERENCE_DIR = KNOWLEDGE_DIR / "references"
BRAND_DIR = KNOWLEDGE_DIR / "brand"

errors = []


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def check(condition: bool, message: str) -> None:
    if condition:
        print(f"[OK] {message}")
    else:
        print(f"[FAILED] {message}")
        errors.append(message)


def check_unique_ids(records: list, name: str) -> set:
    ids = [record["id"] for record in records]

    check(
        len(ids) == len(set(ids)),
        f"{name}: unique IDs"
    )

    return set(ids)


def main():
    print("=" * 60)
    print("JAVARA - REFERENCE KNOWLEDGE VALIDATION")
    print("=" * 60)

    captions = load_json(
        REFERENCE_DIR / "captions.json"
    )["references"]

    events = load_json(
        REFERENCE_DIR / "events.json"
    )["events"]

    visuals = load_json(
        REFERENCE_DIR / "visual_references.json"
    )["references"]

    sources = load_json(
        KNOWLEDGE_DIR / "sources.json"
    )["sources"]

    tone = load_json(
        BRAND_DIR / "tone_of_voice.json"
    )

    visual_identity = load_json(
        BRAND_DIR / "visual_identity.json"
    )

    print("\n1. RECORD COUNTS")
    print(f"Captions : {len(captions)}")
    print(f"Events   : {len(events)}")
    print(f"Visuals  : {len(visuals)}")
    print(f"Sources  : {len(sources)}")

    check(len(captions) >= 4, "Caption references")
    check(len(events) >= 4, "Event references")
    check(len(visuals) >= 4, "Visual references")

    print("\n2. UNIQUE ID VALIDATION")

    caption_ids = check_unique_ids(captions, "Captions")
    event_ids = check_unique_ids(events, "Events")
    visual_ids = check_unique_ids(visuals, "Visuals")
    source_ids = check_unique_ids(sources, "Sources")

    caption_map = {
        item["id"]: item for item in captions
    }

    visual_map = {
        item["id"]: item for item in visuals
    }

    allowed_styles = {
        item["id"] for item in tone["caption_styles"]
    }

    allowed_themes = {
        item["id"] for item in visual_identity["color_themes"]
    }

    print("\n3. CAPTION VALIDATION")

    for caption in captions:
        cid = caption["id"]

        check(
            caption["event_id"] in event_ids,
            f"{cid}: event relationship"
        )

        check(
            caption["source_id"] in source_ids,
            f"{cid}: source relationship"
        )

        check(
            caption["style"] in allowed_styles,
            f"{cid}: caption style"
        )

        check(
            bool(caption["original_caption"].strip()),
            f"{cid}: caption content"
        )

    print("\n4. EVENT VALIDATION")

    for event in events:
        eid = event["id"]

        caption_id = event["caption_reference_id"]
        visual_id = event["visual_reference_id"]

        check(
            caption_id in caption_ids
            and caption_map[caption_id]["event_id"] == eid,
            f"{eid}: caption relationship"
        )

        check(
            visual_id in visual_ids
            and visual_map[visual_id]["event_id"] == eid,
            f"{eid}: visual relationship"
        )

        check(
            event["source_id"] in source_ids,
            f"{eid}: source relationship"
        )

    print("\n5. VISUAL VALIDATION")

    for visual in visuals:
        vid = visual["id"]

        check(
            visual["event_id"] in event_ids,
            f"{vid}: event relationship"
        )

        check(
            visual["source_id"] in source_ids,
            f"{vid}: source relationship"
        )

        check(
            visual["theme"] in allowed_themes,
            f"{vid}: visual theme"
        )

        poster_path = ROOT_DIR / visual["file_path"]

        check(
            poster_path.is_file(),
            f"{vid}: poster file exists"
        )

    print("\n6. BRAND ASSET VALIDATION")

    for source in sources:
        if source.get("file_path"):
            asset_path = ROOT_DIR / source["file_path"]

            check(
                asset_path.is_file(),
                f"{source['id']}: asset file exists"
            )

    print("\n" + "=" * 60)

    if errors:
        print(f"VALIDATION FAILED: {len(errors)} error(s)")

        for error in errors:
            print(f"- {error}")

        raise SystemExit(1)

    print("ALL REFERENCE VALIDATIONS PASSED.")
    print("=" * 60)


if __name__ == "__main__":
    main()
