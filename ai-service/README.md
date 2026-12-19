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
- Caption berbahasa Indonesia
- Brand Knowledge Injection
- Few-shot Prompting
- Automatic Caption Style Selection
- Manual Caption Style Selection
- Structured JSON Output
- Regenerate Caption

Kategori caption:
- Cultural Storytelling
- Curated Experience
- Informative Announcement

### 5.2. Poster Generator
Poster V2 memakai fotografi editorial full-bleed, tipografi dan logo JAVARA, gradasi gelap, serta bingkai emas. Single Post menghasilkan satu Hero Cover. Carousel menghasilkan Hero Cover, Timeline, dan Featured Event dengan tema `dark_editorial` dan resolusi **1080 × 1350** per PNG.

Gemini menentukan subjek visual berdasarkan data event. Cloudflare FLUX membuat satu background untuk Single Post atau dua background untuk Carousel. Timeline memakai kembali foto Hero Cover Carousel. Pillow merender teks dan detail event dari payload yang divalidasi.

Poster V1 tetap tersedia melalui `/generate/poster/v1` dengan ilustrasi botani, pilihan tema lama, dan output **1080 × 1440**.

### 5.3. Self-built AI Model
Model AI yang akan dikembangkan dan dilatih menggunakan
dataset yang relevan dengan kebutuhan sistem.

Penentuan jenis model, dataset, preprocessing, metode
pelatihan, dan evaluasi akan dilakukan pada tahap modeling.

### 5.4. REST API
GET  `/health` Status service 
POST `/generate/caption` Caption dalam JSON 
POST `/generate/poster` Single Post V2, satu PNG **1080 × 1350** 
POST `/generate/carousel` Carousel V2, tiga PNG **1080 × 1350** 
POST `/generate/poster/v1` Poster V1, satu PNG **1080 × 1440** 

Backend Full-stack meneruskan JSON dari form admin ke AI Service. Untuk `POST /generate/*`, kirim `Content-Type: application/json` dan header `X-API-Key` berisi nilai `AI_SERVICE_API_KEY`. Simpan key di backend. Base URL lokalnya `http://127.0.0.1:8000` jika kedua service berjalan pada host yang sama.

#### Request Single Post V2
`event_name` dan `description` wajib diisi. `description` dipakai sebagai konteks visual. Data yang tampil di Hero Cover berasal dari judul event, tanggal, jam, lokasi, kegiatan, harga, kontak, dan tautan pendaftaran yang dikirim.

```json
{
  "event_name": "Jamuan Puan Rimba",
  "description": "Perayaan warisan pangan Nusantara melalui produk lokal dan jamuan rempah.",
  "event_date": "2026-12-20",
  "event_time": "Mulai 10.00 WIB",
  "location": "Javara Culture Jakarta",
  "activities": ["Pop-up Market", "Exclusive Dining"],
  "contact": "Tim JAVARA",
  "registration_url": "https://example.com/jamuan-puan-rimba"
}
```

Schema Single Post dan V1 memakai [PosterRequest](app/schemas/poster.py). Tema V2 selalu `dark_editorial`. Field request `theme` tetap diterima untuk kompatibilitas. Untuk pilihan `auto`, `heritage_beige`, `forest_harvest`, `golden_heritage`, atau `tropical_culture`, gunakan endpoint V1.

#### Request Carousel V2
Carousel memakai field event yang sama untuk Hero Cover. Tambahkan `timeline` untuk jadwal terstruktur dan `featured_event` untuk detail kegiatan unggulan. Contoh berikut menggunakan data uji.

```json
{
  "event_name": "Jamuan Puan Rimba",
  "description": "Perayaan warisan pangan Nusantara melalui produk lokal dan jamuan rempah.",
  "event_date": "2026-12-20",
  "event_time": "20–21 Desember 2026 • Mulai 10.00 WIB",
  "location": "Javara Culture Jakarta",
  "activities": ["Pop-up Market", "Exclusive Dining"],
  "contact": "Tim JAVARA",
  "registration_url": "https://example.com/jamuan-puan-rimba",
  "activity_title": "Exclusive Dining",
  "timeline": {
    "days": [
      {
        "date": "2026-12-20",
        "sessions": [
          {
            "title": "Pop-up Market",
            "time": "10.00–13.00 WIB",
            "description": "Pameran produk pangan dan kerajinan lokal."
          }
        ]
      },
      {
        "date": "2026-12-21",
        "sessions": [
          {
            "title": "Exclusive Dining",
            "time": "19.00–21.00 WIB",
            "description": "Jamuan malam dengan hidangan lokal dan rempah hasil hutan."
          }
        ]
      }
    ]
  },
  "featured_event": {
    "title": "Exclusive Dining",
    "event_type": "exclusive_dining",
    "subtitle": "Jamuan Warisan Pangan Nusantara",
    "description": "Jamuan yang memperkenalkan rempah hasil hutan melalui hidangan pangan lokal.",
    "speakers": ["Tim Kuliner JAVARA"],
    "event_date": "21 Desember 2026",
    "event_time": "19.00–21.00 WIB",
    "location": "Javara Culture Jakarta",
    "price": "Rp350.000/pax",
    "contact": "Tim Reservasi JAVARA",
    "additional_information": "Registrasi dibuka pukul 18.30 WIB."
  }
}
```

#### Respons, preview, dan error
Respons sukses memiliki `success: true` dan `data.generation_id`. Single Post dan V1 mengembalikan gambar di `data.image_base64`. Carousel mengembalikan `data.total_slides: 3` dan `data.slides[]`.

Setiap gambar menyertakan `width`, `height`, dan `mime_type: "image/png"`. Base64 dikirim sebagai string mentah. Untuk preview browser, tambahkan awalan `data:image/png;base64,`. Untuk unduhan PNG, decode string Base64 ke byte. Lihat [schema respons V2](app/schemas/poster_v2_response.py).

Respons gagal memiliki `success: false` dan `error.code` serta `error.message`. Tangani `401` untuk API key, `422` untuk input, `429` untuk service sibuk atau kuota provider, dan `502`–`504` untuk kegagalan provider atau konfigurasi. Selama request berlangsung, tampilkan status proses dan cegah pengiriman ganda.

Untuk verifikasi Full-stack, uji form admin sampai preview dan unduhan untuk Single Post, Carousel satu hari, dan Carousel beberapa hari. Cocokkan jam dan deskripsi tiap sesi, detail Featured Event, urutan slide, resolusi, dan bentuk error ketika pilihan Featured Event tidak ada.

## 6. Arsitektur Sistem
Arsitektur yang direncanakan menggunakan pendekatan
modular service dengan pemisahan antara backend utama
dan AI Service.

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

Cloudflare Workers AI menjalankan model FLUX untuk pembuatan gambar.

## 8. Struktur Project
Struktur direktori utama project:

```text
JAVARA-AI-SERVICE/
|
|-- app/
|   |-- api/
|   |-- clients/
|   |-- core/
|   |-- schemas/
|   |-- services/
|   |   `-- composers/
|   `-- main.py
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
- app : Source code utama aplikasi 
- app/clients : Integrasi external AI provider 
- app/core : Konfigurasi dan exception handling 
- app/schemas : Schema dan validasi data 
- app/services : Business logic AI Service 
- assets : Logo dan aset visual 
- knowledge_base : Brand Knowledge dan referensi 
- experiments : Eksperimen dan pengujian fitur 
- evaluation : Hasil evaluasi AI 
- tests : Automated unit testing 
- outputs : Hasil generation dan eksperimen 

Struktur direktori akan diperbarui mengikuti perkembangan
fitur dan kebutuhan project.

## 9. Brand Knowledge
Brand Knowledge digunakan sebagai sumber konteks untuk
membantu Generative AI memahami identitas JAVARA.

Brand Knowledge disusun dalam format JSON dan dikelola
secara terpisah dari source code aplikasi.

### 9.1. Brand Information
- brand_profile.json : Profil dan positioning brand 
- brand_values.json : Nilai utama JAVARA 
- tone_of_voice.json : Karakter komunikasi dan caption style 
- visual_identity.json : Identitas visual dan color theme 
- vocabulary.json : Kosakata dan terminologi brand 
- content_rules.json : Aturan pembuatan konten 

### 9.2. Reference Knowledge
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
cd ai-service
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

Salin [`.env.example`](.env.example) ke `.env` saat setup pertama. Gunakan `Copy-Item .env.example .env` di PowerShell atau `cp .env.example .env` di Linux/macOS. Isi konfigurasi berikut dengan nilai yang sesuai dengan akun dan service yang digunakan.

```dotenv
AI_SERVICE_API_KEY=your_internal_service_key
API_DOCS_ENABLED=true
API_MAX_CONCURRENT_GENERATIONS=1

TEXT_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite

IMAGE_PROVIDER=cloudflare
IMAGE_MODEL=@cf/black-forest-labs/flux-1-schnell
CLOUDFLARE_ACCOUNT_ID=your_cloudflare_account_id
CLOUDFLARE_API_TOKEN=your_cloudflare_api_token
```

Gunakan model yang tersedia untuk akun provider. Simpan kredensial di `.env` lokal atau environment tempat service berjalan. Ukuran Poster V2 berasal dari konfigurasi editorial. Nilai poster V1 yang tercantum di `.env.example` tetap **1080 × 1440**.

### 10.7. Menjalankan Service dan Swagger Lokal

Jalankan dari direktori `ai-service` dengan virtual environment aktif.

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Startup memvalidasi aset Poster V1, logo dan font editorial Poster V2, serta Brand Knowledge. Setelah service aktif, buka [`/health`](http://127.0.0.1:8000/health) untuk pemeriksaan status dan [Swagger UI](http://127.0.0.1:8000/docs) untuk mencoba endpoint.

1. Klik **Authorize** dan masukkan nilai mentah `AI_SERVICE_API_KEY`.
2. Buka endpoint yang ingin diuji, klik **Try it out**, lalu pilih contoh request atau tempel JSON sendiri. Untuk Carousel lengkap, pilih **Multi-day timeline and complete Featured Event**.
3. Klik **Execute**. Jika respons `200`, klik **Download** untuk menyimpan JSON respons dan decode Base64 untuk melihat PNG. Endpoint generate memakai provider asli saat dijalankan dari Swagger.

## 11. Pengujian

### 11.1. Environment Testing
```bash
python -m experiments.check_enviorment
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

### 11.8. Automated Testing dan Smoke Test Offline

```bash
python -m pytest tests -q
```

Suite ini menguji konfigurasi, startup, schema, layout, serialisasi PNG, serta endpoint dan alur V1/V2 dengan mock provider. Untuk menjalankan smoke test tambahan, gunakan script berikut jika tersedia di checkout lokal.

```bash
python -m scripts.smoke_poster_v2_content
python -m scripts.test_photography_prompt
python -m scripts.test_poster_v2_response
python -m scripts.smoke_poster_v2_hero_cover
python -m scripts.smoke_poster_v2_timeline
python -m scripts.smoke_poster_v2_featured_event
```

Smoke test visual memakai fixture lokal dan menyimpan PNG ke `outputs/poster_v2/`. Eksperimen live Gemini di bagian sebelumnya memakai kuota provider.

## 12. Dokumentasi Eksperimen
Dokumentasi eksperimen tersedia pada:

Gemini API:  [README Gemini](experiments/gemini/README.md) 

Dokumentasi eksperimen tambahan akan disertakan setelah
fitur terkait selesai diimplementasikan.

## 13. Evaluasi AI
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

Hasil evaluasi akan didokumentasikan setelah proses
eksperimen dan pengujian selesai.

## 14. Keamanan
- API key disimpan melalui environment variable.
- File .env tidak dimasukkan ke repository Git.
- File .env.example hanya berisi konfigurasi contoh.
- Kredensial tidak ditulis langsung pada source code.
- Output eksperimen tidak boleh mengandung API key.
- Data sensitif tidak digunakan untuk eksperimen API
  tanpa otorisasi dan kebijakan pengelolaan yang sesuai.
- Konten hasil Generative AI harus ditinjau oleh
  administrator sebelum dipublikasikan.

## 15. Keterbatasan
- Project masih berada dalam tahap pengembangan.
- Generative AI bergantung pada external AI provider.
- Ketersediaan layanan dipengaruhi oleh kuota dan
  kondisi API provider.
- Hasil generation dapat berbeda pada setiap request.
- Validasi struktur output tidak menjamin seluruh
  informasi yang dihasilkan benar secara faktual.
- Model AI yang dilatih sendiri belum diimplementasikan.
- Layout Carousel memiliki kapasitas tetap per slide. Tinjau teks, gambar, dan detail kegiatan sebelum publikasi.

## 16. Referensi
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

## 17. Status Project
Project ini dikembangkan sebagai bagian dari Capstone
Project dengan fokus pengembangan Artificial Intelligence
untuk mendukung sistem Event Management JAVARA.

Status: In Development.

Dokumentasi akan diperbarui secara berkala mengikuti
perkembangan implementasi, evaluasi, dan integrasi sistem.
