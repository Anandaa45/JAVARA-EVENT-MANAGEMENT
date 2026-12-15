
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors


ROOT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(ROOT_DIR / ".env")


def main():
    print("=" * 60)
    print("JAVARA - GEMINI MODEL DISCOVERY")
    print("=" * 60)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or not api_key.strip():
        print("[FAILED] GEMINI_API_KEY is missing.")
        raise SystemExit(1)

    print("[OK] Gemini API key loaded.")

    client = genai.Client(api_key=api_key)

    configured_model = os.getenv(
        "GEMINI_MODEL",
        ""
    ).removeprefix("models/")

    available_models = []

    try:
        print("\nAVAILABLE GENERATION MODELS\n")

        for model in client.models.list():

            actions = model.supported_actions or []

            if "generateContent" not in actions:
                continue

            model_id = (
                model.name or ""
            ).removeprefix("models/")

            available_models.append(model_id)

            print(f"Model : {model_id}")
            print(f"Name  : {model.display_name}")
            print(
                f"Input token limit  : "
                f"{model.input_token_limit}"
            )
            print(
                f"Output token limit : "
                f"{model.output_token_limit}"
            )

            print("-" * 60)

        print(
            f"\nTotal generation models: "
            f"{len(available_models)}"
        )

        print("\nCONFIGURED MODEL CHECK")

        if configured_model in available_models:
            print(
                f"[OK] {configured_model} is available."
            )

        else:
            print(
                f"[WARNING] {configured_model} "
                "was not found."
            )

        print("\nMODEL DISCOVERY COMPLETED.")

    except errors.APIError as error:

        print(
            f"[FAILED] Gemini API error. "
            f"Code: {error.code}"
        )

        raise SystemExit(1) from None

    finally:
        client.close()


if __name__ == "__main__":
    main()
