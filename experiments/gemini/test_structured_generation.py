
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from app.clients.gemini_client import GeminiClient
from app.core.exceptions import JavaraAIError

from experiments.gemini.experiment_utils import (
    print_section,
    print_json,
    save_experiment,
)


class CaptionOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    caption: str = Field(
        min_length=1,
        description=(
            "Caption event dalam bahasa Indonesia."
        ),
    )


SYSTEM_INSTRUCTION = (
    "Anda adalah penulis caption untuk "
    "kegiatan edukasi pangan. "
    "Gunakan bahasa Indonesia yang hangat "
    "dan informatif. "
    "Jangan menambahkan informasi event "
    "yang tidak diberikan."
)


PROMPT = """
Buatkan caption media sosial berdasarkan
informasi event simulasi berikut:

Nama event: Mengenal Pangan Lokal Nusantara
Jenis event: Workshop edukasi pangan
Tanggal: 20 Maret 2027
Lokasi: Jakarta
Aktivitas: Mengenal keberagaman bahan pangan lokal

Buat caption dalam 2 sampai 3 paragraf.
Gunakan hanya informasi yang tersedia.
Jangan mengarang harga, jam, narasumber,
tautan pendaftaran, atau kontak.
""".strip()


def main():

    print_section(
        "JAVARA - STRUCTURED GENERATION"
    )

    try:

        with GeminiClient() as client:

            print(f"Model: {client.model}")
            print("\nSending request...")
            print_section("RESPONSE SCHEMA")
            print_json(
                CaptionOutput.model_json_schema()
            )

            result = client.generate_structured(
                prompt=PROMPT,
                response_schema=CaptionOutput,
                system_instruction=SYSTEM_INSTRUCTION,
            )

        print_section("RAW JSON RESPONSE")

        print(result.text)

        print_section("VALIDATED DATA")

        print_json(
            result.data.model_dump()
        )

        print_section("EXTRACTED CAPTION")

        print(result.data.caption)

        print_section("GENERATION METADATA")

        print_json(
            result.model_dump(
                mode="json",
                exclude={"text", "data"},
            )
        )

        output_path = save_experiment(
            experiment_name="structured_generation",
            payload={
                "prompt": PROMPT,
                "system_instruction": SYSTEM_INSTRUCTION,
                "response_schema": (
                    CaptionOutput.model_json_schema()
                ),
                "result": result.model_dump(
                    mode="json"
                ),
            },
        )

        print(f"\n[OK] Saved: {output_path}")

        print(
            "\n[OK] Structured generation completed."
        )

    except JavaraAIError as error:

        print(
            f"\n[FAILED] "
            f"{type(error).__name__}: {error}"
        )

        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
