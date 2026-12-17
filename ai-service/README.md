# JAVARA AI Service
![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![Version](https://img.shields.io/badge/Version-0.1.0-orange)
![Status](https://img.shields.io/badge/Status-In_Development-yellow)

## 1. Deskripsi Project
JAVARA AI Service merupakan layanan Artificial Intelligence
yang dikembangkan untuk mendukung sistem Event Management
JAVARA sebagai bagian dari Capstone Project.

Layanan ini dirancang untuk membantu administrator dalam
menghasilkan konten promosi event berupa caption media sosial
dan poster digital yang sesuai dengan identitas, nilai,
serta karakter komunikasi JAVARA.

AI Service dikembangkan secara modular dan terpisah dari
backend utama agar dapat diintegrasikan melalui REST API.

## 2. Latar Belakang
JAVARA merupakan brand yang mengangkat kekayaan pangan lokal,
biodiversitas, warisan budaya, pengetahuan tradisional,
pemberdayaan komunitas, dan keberlanjutan Indonesia.

Pembuatan konten promosi event membutuhkan waktu, kreativitas,
serta pemahaman terhadap identitas brand agar setiap konten
memiliki karakter komunikasi yang konsisten.

Pemanfaatan Artificial Intelligence diharapkan dapat membantu
mempercepat proses pembuatan konten tanpa menghilangkan
karakter dan identitas JAVARA.

## 3. Problem Statement
Bagaimana mengembangkan layanan Artificial Intelligence
yang mampu membantu administrator dalam menghasilkan
konten promosi event secara efisien, relevan, dan konsisten
dengan identitas brand JAVARA?

## 4. Tujuan Project
- Membantu mempercepat pembuatan konten promosi event.
- Menghasilkan caption sesuai karakter komunikasi JAVARA.
- Menghasilkan poster sesuai identitas visual JAVARA.
- Memanfaatkan Brand Knowledge sebagai konteks Generative AI.
- Mengembangkan model AI yang memiliki fungsi dalam sistem.
- Menyediakan layanan AI melalui REST API.
- Mendukung integrasi dengan sistem Event Management JAVARA.

## 5. Fitur Project

### 5.1. Caption Generator
Fitur untuk menghasilkan caption media sosial berdasarkan
informasi event dan Brand Knowledge JAVARA.

Fitur yang direncanakan:

- Caption berbahasa Indonesia.
- Brand Knowledge Injection.
- Few-shot Prompting.
- Automatic Caption Style Selection.
- Manual Caption Style Selection.
- Structured JSON Output.
- Regenerate Caption.

Kategori caption:

1. Cultural Storytelling
2. Curated Experience
3. Informative Announcement

### 5.2. Poster Generator
Fitur untuk menghasilkan poster promosi event berdasarkan
informasi event dan identitas visual JAVARA.

Fitur yang direncanakan:

- Visual Prompt Generation.
- AI Image Generation.
- Brand-aware Visual Generation.
- Automatic dan Manual Color Theme Selection.
- Poster Composition.
- Penggunaan logo asli JAVARA.
- Output PNG berukuran 1080 x 1440 piksel.

### 5.3. Self-built AI Model
Model rekomendasi produk merangking hingga tiga produk untuk setiap event
menggunakan TF-IDF dan cosine similarity. Konfigurasi final B menggunakan
nama event dan deskripsi jika tersedia. Hasil evaluasi dan cara memuat
model ada di [Evaluasi rekomendasi produk](#141-evaluasi-rekomendasi-produk).

### 5.4. REST API
Layanan REST API dirancang untuk menghubungkan AI Service
dengan backend utama sistem Event Management JAVARA.

Endpoint yang direncanakan:

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | /health | Memeriksa status layanan |
| POST | /generate/caption | Menghasilkan caption |
| POST | /generate/poster | Menghasilkan poster |
| POST | /api/v1/recommendations/products | Merekomendasikan hingga tiga produk |

Untuk menguji rekomendasi secara lokal, jalankan perintah berikut dari
folder `ai-service`.

```powershell
python -m uvicorn app.main:app
```

Kirim `POST` ke `http://127.0.0.1:8000/api/v1/recommendations/products`
dengan header `X-API-Key` yang sesuai dengan `AI_SERVICE_API_KEY` dan
`Content-Type: application/json`.

```json
{
  "event_id": "900013",
  "name": "Es Bunga dan Serai",
  "description": null
}
```

`event_id` opsional. Jika deskripsi kosong, model B memakai nama event.
Respons HTTP 200 berisi `source: "model"` dan `items` yang diurutkan
menurut relevansi. Setiap item memuat `product_id`, `name`, dan
`category`. Jika tidak ada skor positif, `items` berupa daftar kosong.

## 6. Arsitektur Sistem
Arsitektur yang direncanakan menggunakan pendekatan
modular service dengan pemisahan antara backend utama
dan AI Service.

```mermaid
flowchart TD
    A[JAVARA Admin Dashboard]
    B[Express.js Backend]
    C[FastAPI AI Service]
    D[Caption Generator]
    E[Poster Generator]
    F[Brand Knowledge]
    G[Gemini API]
    H[Image Generation Provider]
    I[Pillow Poster Composer]

    A <--> B
    B <--> C

    C --> D
    C --> E

    F --> D
    F --> E

    D --> G
    E --> G
    E --> H
    H --> I
```

AI Service bertanggung jawab terhadap proses inferensi,
pengolahan konteks brand, pembuatan konten, dan validasi
output yang dihasilkan.

Backend utama bertanggung jawab terhadap pengelolaan data
event, autentikasi pengguna, dan komunikasi dengan frontend.

## 7. Teknologi yang Digunakan
Python 3.11 
Google Gemini API 
Google GenAI SDK 
Pydantic 
Pydantic Settings 
Python Dotenv 
Pytest 
JSON 
FastAPI 
Uvicorn 
HTTPX 
Pillow 
Git 

Image Generation Provider dan library modeling akan
ditambahkan setelah proses pemilihan teknologi selesai.

## 8. Struktur Project

Struktur direktori utama project:

```text
JAVARA-AI-SERVICE/
|
|-- app/
|   |-- clients/
|   |-- core/
|   |-- schemas/
|   |-- services/
|   `-- __init__.py
|
|-- assets/
|   `-- logos/
|
|-- knowledge_base/
|   |-- brand/
|   |-- references/
|   `-- sources.json
|
|-- experiments/
|   |-- brand_knowledge/
|   |-- gemini/
|   `-- check_environment.py
|
|-- evaluation/
|-- tests/
|-- outputs/
|
|-- .env
|-- .env.example
|-- .gitignore
|-- requirements.txt
`-- README.md
```

Keterangan:

| Direktori | Fungsi |
|-----------|--------|
| app | Source code utama aplikasi |
| app/clients | Integrasi external AI provider |
| app/core | Konfigurasi dan exception handling |
| app/schemas | Schema dan validasi data |
| app/services | Business logic AI Service |
| assets | Logo dan aset visual |
| knowledge_base | Brand Knowledge dan referensi |
| experiments | Eksperimen dan pengujian fitur |
| evaluation | Hasil evaluasi AI |
| tests | Automated unit testing |
| outputs | Hasil generation dan eksperimen |

Struktur direktori akan diperbarui mengikuti perkembangan
fitur dan kebutuhan project.

## 9. Brand Knowledge

Brand Knowledge digunakan sebagai sumber konteks untuk
membantu Generative AI memahami identitas JAVARA.

Brand Knowledge disusun dalam format JSON dan dikelola
secara terpisah dari source code aplikasi.

### 9.1. Brand Information

```text
knowledge_base/brand/
|-- brand_profile.json
|-- brand_values.json
|-- tone_of_voice.json
|-- visual_identity.json
|-- vocabulary.json
`-- content_rules.json
```

| File | Deskripsi |
|------|-----------|
| brand_profile.json | Profil dan positioning brand |
| brand_values.json | Nilai utama JAVARA |
| tone_of_voice.json | Karakter komunikasi dan caption style |
| visual_identity.json | Identitas visual dan color theme |
| vocabulary.json | Kosakata dan terminologi brand |
| content_rules.json | Aturan pembuatan konten |

### 9.2. Reference Knowledge
```text
knowledge_base/references/
|-- captions.json
|-- events.json
|-- visual_references.json
`-- posters/
```

Reference Knowledge berisi contoh caption, informasi event,
dan referensi visual yang digunakan untuk memahami
karakter konten JAVARA.

Informasi event historis hanya digunakan sebagai referensi,
bukan sebagai sumber fakta untuk event baru.

### 9.3. Knowledge Management
Komponen yang digunakan:

- Knowledge Loader
- Context Builder
- Pydantic Knowledge Schema
- Reference Validation
- Context Serialization

Versi Brand Knowledge saat ini: 1.1.

## 10. Instalasi dan Konfigurasi

### 10.1. Prasyarat
Pastikan perangkat telah memiliki:

- Python 3.11
- Git
- Visual Studio Code atau code editor lainnya
- Google Gemini API Key

### 10.2. Masuk ke Direktori Project
```bash
cd JAVARA-AI-SERVICE
```

### 10.3. Membuat Virtual Environment
```bash
python -m venv .venv
```

### 10.4. Mengaktifkan Virtual Environment
Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux atau macOS:

```bash
source .venv/bin/activate
```

### 10.5. Menginstal Dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 10.6. Konfigurasi Environment Variable
Salin file .env.example menjadi .env.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux atau macOS:

```bash
cp .env.example .env
```

Isi konfigurasi Gemini API pada file .env:

```dotenv
TEXT_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.8-flash

GEMINI_TIMEOUT_SECONDS=120
GEMINI_MAX_RETRIES=2
GEMINI_RETRY_DELAY_SECONDS=2

BRAND_KNOWLEDGE_VERSION=1.1
OUTPUT_LANGUAGE=id

POSTER_WIDTH=1080
POSTER_HEIGHT=1440
POSTER_FORMAT=PNG
```

Gunakan .env.example sebagai referensi konfigurasi lengkap.

API key dapat diperoleh melalui Google AI Studio:

https://aistudio.google.com/api-keys

Ketersediaan model Gemini dapat berbeda berdasarkan
project, akun, dan akses API yang digunakan.

## 11. Pengujian

### 11.1. Environment Testing
```bash
python -m experiments.check_environment
```

### 11.2. Brand Knowledge Validation
```bash
python -m experiments.brand_knowledge.validate_references
```

### 11.3. Knowledge Loader Testing
```bash
python -m experiments.brand_knowledge.test_knowledge_loader
```

### 11.4. Context Builder Testing
```bash
python -m experiments.brand_knowledge.test_context_builder
```

### 11.5. Gemini API Testing
```bash
python -m experiments.gemini.test_text_generation
```

```bash
python -m experiments.gemini.test_structured_generation
```

### 11.6. Token Counting
```bash
python -m experiments.gemini.test_token_counting
```

### 11.7. Token Usage Analysis
```bash
python -m experiments.gemini.analyze_token_usage
```

### 11.8. Automated Unit Testing
```bash
python -m pytest tests/ -v
```

Pengujian dilakukan untuk memastikan konfigurasi,
validasi data, pengelolaan Brand Knowledge, dan
integrasi Gemini Client berfungsi dengan baik.

Pengujian yang mengakses Gemini API secara langsung
dapat menggunakan kuota API.

## 12. Dokumentasi Eksperimen
Dokumentasi eksperimen tersedia pada:

Gemini API:  [README Gemini](experiments/gemini/README.md) 

Dokumentasi eksperimen tambahan akan disertakan setelah
fitur terkait selesai diimplementasikan.

## 13. Progress Pengembangan

### Development Environment
- [x] Inisialisasi project
- [x] Virtual environment
- [x] Dependency management
- [x] Environment configuration
- [x] Git configuration

### Brand Knowledge
- [x] Brand profile
- [x] Brand values
- [x] Tone of voice
- [x] Visual identity
- [x] Vocabulary
- [x] Content rules
- [x] Caption references
- [x] Visual references
- [x] Knowledge Loader
- [x] Context Builder

### Gemini API Integration
- [x] Google Gemini API setup
- [x] Model discovery
- [x] Application settings
- [x] Gemini Client
- [x] Text generation
- [x] Structured JSON generation
- [x] Token counting
- [x] Token usage analysis
- [x] Error handling
- [x] Retry mechanism
- [x] Automated testing

### Caption Generator
- [ ] Caption request schema
- [ ] Caption prompt builder
- [ ] Caption generation service
- [ ] Automatic style selection
- [ ] Manual style selection
- [ ] Live generation testing

### Poster Generator
- [ ] Visual prompt generator
- [ ] Image provider integration
- [ ] Image processing
- [ ] Poster composition
- [ ] Live poster generation testing

### AI Modeling
- [ ] Problem definition
- [ ] Dataset preparation
- [ ] Data preprocessing
- [ ] Model training
- [ ] Model comparison
- [ ] Model evaluation
- [ ] Model integration

### REST API dan Deployment

- [ ] FastAPI implementation
- [ ] API endpoints
- [ ] API documentation
- [ ] API security
- [ ] Online deployment
- [ ] Full-stack integration
- [ ] End-to-end testing

## 14. Evaluasi AI
Evaluasi akan dilakukan terhadap model AI yang
dikembangkan dan fitur Generative AI.

Evaluasi model AI mencakup:

- Dokumentasi dataset.
- Data preprocessing.
- Perbandingan model atau konfigurasi.
- Pengukuran performa menggunakan metrik yang relevan.

Evaluasi Generative AI mencakup:

- Brand alignment.
- Factual accuracy.
- Instruction adherence.
- Output validity.
- Generation latency.
- Token usage.
- Kualitas visual poster.

### 14.1. Evaluasi rekomendasi produk

TF-IDF di-fit pada katalog 30 produk sintetis. Konfigurasi A memakai nama
event. Konfigurasi B menambahkan deskripsi jika tersedia. B dipilih pada
10 event `dev` dengan Precision@3 sebesar 70,00%, dibandingkan 53,33% untuk A.
Kedua konfigurasi kemudian diuji pada 20 event `test` yang sama.
[Dataset JAVARA](https://chatgpt.com/space/page_16924b4964348191b5b66897a4234802)

Precision@3 dihitung dengan membagi jumlah produk berlabel relevan dalam
top 3 dengan tiga untuk setiap event, lalu mengambil rata-ratanya. Slot tanpa
rekomendasi bernilai nol.

| Kelompok test | Event | A · Nama | B · Nama + deskripsi |
|---|---:|---:|---:|
| Semua event | 20 | 58,33% (35/60) | 78,33% (47/60) |
| Deskripsi terisi | 14 | 59,52% (25/42) | 88,10% (37/42) |
| Deskripsi kosong | 6 | 55,56% (10/18) | 55,56% (10/18) |

Artefak final [`tfidf_b.json`](artifacts/recommendations/tfidf_b.json) menyimpan
bobot IDF, vektor produk yang dinormalisasi, dan nama produk. Dari folder
`ai-service`, ulangi evaluasi test dan ekspor artefak dengan perintah berikut.

```powershell
python -m experiments.recommendations.evaluate test --export-model
```

Gunakan artefak langsung untuk inferensi lokal.

```python
from experiments.recommendations.rank_products import ProductRanker

ranker = ProductRanker.load_model_b()
recommendations = ranker.rank("Mencicipi Nasi dari Tiga Biji", description=None)
```

## 15. Keamanan
- API key disimpan melalui environment variable.
- File .env tidak dimasukkan ke repository Git.
- File .env.example hanya berisi konfigurasi contoh.
- Kredensial tidak ditulis langsung pada source code.
- Output eksperimen tidak boleh mengandung API key.
- Data sensitif tidak digunakan untuk eksperimen API
  tanpa otorisasi dan kebijakan pengelolaan yang sesuai.
- Konten hasil Generative AI harus ditinjau oleh
  administrator sebelum dipublikasikan.

## 16. Keterbatasan
- Project masih berada dalam tahap pengembangan.
- Generative AI bergantung pada external AI provider.
- Ketersediaan layanan dipengaruhi oleh kuota dan
  kondisi API provider.
- Hasil generation dapat berbeda pada setiap request.
- Validasi struktur output tidak menjamin seluruh
  informasi yang dihasilkan benar secara faktual.
- Evaluasi model rekomendasi menggunakan event, produk, dan label sintetis.
- REST API dan deployment belum diselesaikan.

## 17. Referensi
- JAVARA Official Website
  https://javara.co.id/

- Google Gemini API Documentation
  https://ai.google.dev/gemini-api/docs

- Google GenAI Python SDK
  https://github.com/googleapis/python-genai

- FastAPI Documentation
  https://fastapi.tiangolo.com/

- Pydantic Documentation
  https://docs.pydantic.dev/

- Pillow Documentation
  https://pillow.readthedocs.io/

- Pytest Documentation
  https://docs.pytest.org/

## 18. Status Project
Project ini dikembangkan sebagai bagian dari Capstone
Project dengan fokus pengembangan Artificial Intelligence
untuk mendukung sistem Event Management JAVARA.

Status: In Development.

Dokumentasi akan diperbarui secara berkala mengikuti
perkembangan implementasi, evaluasi, dan integrasi sistem.
