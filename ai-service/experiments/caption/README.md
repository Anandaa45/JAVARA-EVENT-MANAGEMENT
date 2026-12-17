# Eksperimen Caption Generator JAVARA

## Tujuan
Mengimplementasikan fitur Generative AI untuk
menghasilkan caption media sosial yang sesuai
dengan identitas dan karakter komunikasi JAVARA.

## Pendekatan
Caption Generator menggunakan Gemini API dengan
pendekatan:

- Brand Knowledge Injection
- Few-shot Prompting
- Structured JSON Generation
- Automatic Caption Style Selection
- Manual Caption Style Selection
- Pydantic Validation

## Caption Style
Terdapat tiga kategori caption:

1. Cultural Storytelling
2. Curated Experience
3. Informative Announcement

Pada mode auto, Gemini menentukan gaya caption
berdasarkan informasi event.

Pada mode manual, gaya caption ditentukan
oleh pengguna.

## Cara Menjalankan

### Automatic Style
```bash
python -m experiments.caption.test_caption_generator
```

### Manual Style
```bash
python -m experiments.caption.test_caption_generator --style curated_experience
```

## Output
Output caption terdiri dari:

- Caption lengkap dalam bahasa Indonesia.
- Caption style yang digunakan.
- Status keberhasilan generation.

Hasil eksperimen disimpan dalam direktori:

outputs/experiments/caption/

## Keterbatasan
- Pemilihan style otomatis masih menggunakan Gemini.
- Self-built classification model belum diintegrasikan.
- Evaluasi kualitas caption masih dilakukan manual.
- Benchmark formal belum dilakukan.
- RAG belum diimplementasikan.
- Caption perlu ditinjau admin sebelum dipublikasikan.

## Keamanan
API key disimpan melalui environment variable
dan tidak dimasukkan ke dalam repository Git.
