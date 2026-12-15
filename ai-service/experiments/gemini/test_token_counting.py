
from app.clients.gemini_client import GeminiClient
from app.core.exceptions import JavaraAIError

from experiments.gemini.experiment_utils import (
    print_section,
    print_json,
    save_experiment,
)


PROMPTS = {
    "short_prompt": (
        "Buatkan caption event pangan lokal."
    ),

    "medium_prompt": (
        "Buatkan caption event pangan lokal "
        "dalam bahasa Indonesia. "
        "Gunakan gaya bahasa yang hangat, "
        "elegan, edukatif, dan informatif. "
        "Jangan mengarang informasi event."
    ),

    "long_prompt": (
        "Buatkan caption event pangan lokal "
        "dalam bahasa Indonesia. "
        "Gunakan gaya bahasa yang hangat, "
        "elegan, edukatif, dan informatif. "
        "Jangan mengarang informasi event. "
        "Fokus pada warisan budaya, biodiversitas, "
        "komunitas, dan keberlanjutan. "
        "Gunakan storytelling yang natural. "
        "Susun caption dalam beberapa paragraf "
        "yang mudah dibaca. "
        "Hindari gaya promosi yang berlebihan. "
        "Akhiri dengan ajakan yang relevan."
    ),
}


def main():

    print_section(
        "JAVARA - TOKEN COUNTING"
    )

    results = []

    try:

        with GeminiClient() as client:

            print(f"Model: {client.model}")

            for name, prompt in PROMPTS.items():

                print_section(name.upper())

                result = client.count_tokens(
                    prompt
                )

                record = {
                    "name": name,
                    "prompt": prompt,
                    "characters": len(prompt),
                    "words": len(prompt.split()),
                    "result": result.model_dump(
                        mode="json"
                    ),
                }

                results.append(record)

                print_json(record)

        output_path = save_experiment(
            experiment_name="token_counting",
            payload={
                "results": results
            },
        )

        print(f"\n[OK] Saved: {output_path}")

        print("\n[OK] Token counting completed.")

    except JavaraAIError as error:

        print(
            f"\n[FAILED] "
            f"{type(error).__name__}: {error}"
        )

        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
