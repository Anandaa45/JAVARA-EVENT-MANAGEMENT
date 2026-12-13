
from app.clients.gemini_client import GeminiClient
from app.core.exceptions import JavaraAIError

from experiments.gemini.experiment_utils import (
    print_section,
    print_json,
    save_experiment,
)


SYSTEM_INSTRUCTION = (
    "Anda adalah asisten edukasi pangan. "
    "Gunakan bahasa Indonesia yang jelas, "
    "hangat, dan informatif. "
    "Jangan membuat klaim yang tidak didukung."
)


PROMPT = (
    "Jelaskan pentingnya menjaga biodiversitas "
    "pangan lokal Indonesia dalam satu paragraf "
    "yang terdiri dari 3 sampai 4 kalimat."
)


def main():

    print_section(
        "JAVARA - LIVE TEXT GENERATION"
    )

    try:

        with GeminiClient() as client:

            print(f"Model: {client.model}")

            print("\nSending request...")

            result = client.generate_text(
                prompt=PROMPT,
                system_instruction=SYSTEM_INSTRUCTION,
            )

        print_section("GENERATED TEXT")

        print(result.text)

        print_section("GENERATION METADATA")

        metadata = result.model_dump(
            mode="json",
            exclude={"text"},
        )

        print_json(metadata)

        output_path = save_experiment(
            experiment_name="text_generation",
            payload={
                "prompt": PROMPT,
                "system_instruction": SYSTEM_INSTRUCTION,
                "result": result.model_dump(
                    mode="json"
                ),
            },
        )

        print(f"\n[OK] Saved: {output_path}")

        print("\n[OK] Text generation completed.")

    except JavaraAIError as error:

        print(
            f"\n[FAILED] "
            f"{type(error).__name__}: {error}"
        )

        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
