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

Poster V1 tetap tersedia melalui `/generate/poster/v1` dengan ilustrasi botani, pilihan tema lama, dan output 1080 × 1440

### 5.3. Self-built AI Model
Model rekomendasi produk merangking hingga tiga produk untuk setiap event
menggunakan TF-IDF dan cosine similarity. Konfigurasi final B menggunakan
nama event dan deskripsi jika tersedia pada data yang dikirim oleh website.

### 5.4. REST API
Layanan REST API dirancang untuk menghubungkan AI Service
dengan backend utama sistem Event Management JAVARA.

Endpoint yang direncanakan:
- GET : /health (Memeriksa status layanan ai)
- POST: /generate/caption (Menghasilkan caption untuk konten instagram)
- POST: /generate/poster (Menghasilkan poster untuk konten instagram)
- POST: /recommend/products (Menghasilkan rekomendasi produk pada suatu event)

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

### 14.1. Evaluasi rekomendasi produk

[`products.csv`](data/recommendations/products.csv) berisi 99 produk dan
varian dari 14 kategori JAVARA. Kolom `source_url` memuat halaman sumber
setiap produk. ID berawalan `JV-` menghubungkan produk dengan label evaluasi.
Lima tambahan mencakup mocaf, pati sagu, serai, tepung beras, dan kacang hijau.
Tepung beras dan kacang hijau tercantum sebagai item berkemasan dalam promo
2021. [Katalog JAVARA](https://javara.co.id/products/) ·
[Catatan promo](https://javara.co.id/special-offer/hampers-keranjang-pangan-sehat-alami/)

Evaluasi tetap memakai [30 event sintetis](data/recommendations/events.csv)
dengan [10 event dev dan 20 event test](data/recommendations/event_splits.csv).
[`relevance.csv`](data/recommendations/relevance.csv) berisi 141 pasangan
positif. Delapan keputusan review ditandai `reviewed`. Sebanyak 133 pasangan
berstatus `draft`, termasuk 23 usulan untuk lima produk tambahan (9 di dev,
14 di test). Kolom `coverage_note` pada usulan awal merekam cakupan katalog
saat draf dibuat. Konfigurasi A memakai nama event dan konfigurasi B
menambahkan deskripsi jika tersedia.

Precision@3 dihitung dengan membagi jumlah produk berlabel relevan dalam
top 3 dengan tiga untuk tiap event, lalu mengambil rata-ratanya. Slot kosong
dan pasangan yang belum punya label positif menyumbang nol pada perhitungan.

**Baseline dev dengan katalog 99 produk.** Pada 10 event dev, konfigurasi B
memperoleh **36,67% (11/30)** dengan bobot TF-IDF dihitung ulang dari katalog
aktif dan aturan ranking yang sama. Dari produk tambahan, kacang hijau
mendapat poin pada event bubur dan mocaf mendapat poin pada event biskuit
umbi. Ulangi baseline dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate dev`.

**Eksperimen padanan Indonesia–Inggris.** Dengan katalog, label, dan 10 event
dev yang sama, pemetaan istilah pada teks produk dan query menghasilkan
Precision@3 B **33,33% (10/30)**, dibandingkan baseline **36,67% (11/30)**.
Pada event *Biskuit Berbasis Umbi* (`900007`), gula batu kelapa masuk top 3
dan menggeser minyak kelapa yang berlabel relevan. Sembilan event lain
memiliki jumlah kecocokan yang sama. Baseline tetap menjadi acuan.
Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_bilingual_dev`.

**Eksperimen frasa tanpa bumbu.** Aturan menghapus frasa negasi bumbu atau
rempah dari query dan mengecualikan produk yang termasuk bumbu, saus, atau
garam sebelum mengambil top 3. TF-IDF tetap dihitung dari 99 produk.
Precision@3 B tetap **36,67% (11/30)** pada 10 event dev. Aturan hanya aktif
untuk event `900001`, yang tetap mendapat **0/3**. Paket garam keluar dari
top 3 dan ketan putih masuk, sementara teh oolong masih muncul.
Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_negation_dev`.

**Eksperimen bobot field produk.** Setiap field diuji pada bobot 0,5× dan
2× sementara tiga field lain tetap 1×. Satu varian tambahan memberi bobot
2× pada nama dan tag sekaligus. Katalog, IDF, label, dan query B sama
untuk seluruh varian pada 10 event dev.

| Field yang diubah | Bobot 0,5×     | Bobot 2×
| Nama              | 36,67% (11/30) | 30,00% (9/30)
| Kategori          | 36,67% (11/30) | 33,33% (10/30)
| Tag               | 30,00% (9/30)  | 36,67% (11/30)
| Deskripsi         | 36,67% (11/30) | 33,33% (10/30)

Nama dan tag 2× menghasilkan **36,67% (11/30)**. Pada varian ini,
*Minuman Biru Dingin* (`900009`) naik dari 2/3 ke 3/3 dan *Biskuit
Berbasis Umbi* (`900007`) turun dari 2/3 ke 1/3. Bobot seragam 1×
tetap menjadi baseline karena skor terbaik di dev masih **36,67%**.
Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_product_weights_dev`.

**Eksperimen tag kegunaan terverifikasi.** Tag untuk 11 produk ditambahkan
hanya pada salinan katalog di memori, dengan rujukan ke deskripsi produk
dan resep resmi. Contohnya, resep putu mayang mendukung tag kudapan kukus
untuk tepung beras dan pati sagu. Resep dimsum mendukung kegunaan itu untuk
mocaf. [Resep putu mayang JAVARA](https://javara.co.id/resep-putu-mayang-jajanan-pasar-manis-dan-lembut/) ·
[Resep dimsum JAVARA](https://javara.co.id/resep-dimsum-gluten-free-ayam-udang-jamur-cocok-untuk-menu-camilan-sore-hari/)

| B pada katalog 99 produk | Precision@3 dev | Event 0/3 |
| Baseline                 | 36,67% (11/30)  | 5 dari 10 |
| Dengan tag kegunaan      | 70,00% (21/30)  | 0 dari 10 |

Semua tambahan poin berasal dari lima event yang sebelumnya mendapat 0/3.
Lima event lain mempertahankan jumlah produk relevan di top 3. Tag dipilih
setelah audit dev, sehingga angka ini merupakan hasil pengembangan pada
split tersebut. Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_usage_tags_dev`.

**Eksperimen dorongan kategori dan peran bahan.** Baseline tahap ini adalah
B dengan tag kegunaan. Di antara kandidat dengan skor cosine positif,
kecocokan kategori mengalikan skor dengan 1,25 dan kecocokan peran bahan
mengalikan skor dengan 1,50. Semua varian memakai 99 produk dan 10 event
dev yang sama. Tabel ini memakai label sebelum review tiga pasangan dev.

| Varian B di dev                         | Precision@3    | Event 0/3 |
| Tag kegunaan                            | 70,00% (21/30) | 0 dari 10 |
| Tag kegunaan + kategori                 | 70,00% (21/30) | 0 dari 10 |
| Tag kegunaan + peran bahan              | 76,67% (23/30) | 0 dari 10 |
| Tag kegunaan + kategori dan peran bahan | 73,33% (22/30) | 0 dari 10 |

Dorongan peran mengangkat kunyit pada *Tumpeng Rumahan* dan serai pada
*Minuman Biru Dingin*. Saat bonus kategori ikut aktif, bonus kategori beras
menggeser kembali kunyit dari top 3 tumpeng. Ulangi eksperimen dari folder
`ai-service` dengan `python -m experiments.recommendations.evaluate_category_roles_dev`.
Perintah ini membaca label terbaru.

**Eksperimen bobot kata umum.** Baseline tahap ini memakai tag kegunaan
dan dorongan peran bahan. Bobot query diturunkan ke 0,25× untuk kata
fungsi seperti `dan`, `yang`, dan `untuk`, untuk kata konteks umum
seperti `tiga`, `dapur`, dan `aroma`, serta untuk gabungan kedua
kelompok. Ketiga varian tetap memperoleh **76,67% (23/30)** pada 10 event
dev, dengan **0 event mendapat 0/3**. Kunyit naik dari posisi tiga ke
posisi dua pada *Tumpeng Rumahan* saat bobot kata fungsi dikurangi.
Produk yang masuk top 3 tetap sama. Ulangi eksperimen dari folder
`ai-service` dengan `python -m experiments.recommendations.evaluate_common_words_dev`.

**Review label dev dengan ranking tetap.** Pati sagu Papua untuk *Kudapan
Kukus Pasar Pagi* serta pala dan kemukus untuk *Pengenalan Bumbu Dapur*
ditambahkan sebagai pasangan positif berstatus `reviewed`. Dengan katalog
99 produk dan ranking tag kegunaan + dorongan peran bahan yang sama,
Precision@3 B naik dari **76,67% (23/30)** ke **86,67% (26/30)** pada
10 event dev. Tambahan tiga poin berasal dari review label.

**Eksperimen kecocokan bahan dan pemanis.** Pada katalog 99 produk dengan
label dev yang sama, filter warna ketan dan jenis paket saja tetap mendapat
**86,67% (26/30)**. Mengisi peran pemanis nira pada *Semangkuk Bubur Nusantara*
mengangkat sirup aren dan menaikkan skor ke **90,00% (27/30)**. Memprioritaskan
gula kristal halus untuk adonan biskuit beraroma karamel juga mengisi slot
pemanis pada *Biskuit Berbasis Umbi*. Hasil akhirnya **93,33% (28/30)**,
dengan kedua event naik dari 2/3 ke 3/3. Ranking delapan event dev lainnya
tetap sama. Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_ingredient_fit_dev`.

**Eksperimen batasan eksplisit.** Di atas varian B terbaik, filter kandidat
mengecualikan produk bertag kedelai atau gula cetak saat larangannya
terdeteksi. Saat event meminta pemanis cair, filter mempertahankan produk
kategori pemanis yang bertag sirup. Precision@3 pada 10 event dev tetap
**93,33% (28/30)** dengan katalog 99 produk. Syarat pemanis cair aktif
pada *Minuman Biru Dingin* dan menyaring tujuh kandidat di luar top 3.
Larangan kedelai dan gula cetak diuji dengan contoh query terpisah
karena keduanya tidak muncul di dev. Ulangi eksperimen dari folder
`ai-service` dengan `python -m experiments.recommendations.evaluate_explicit_constraints_dev`.

Tabel berikut merekam benchmark ketika katalog berisi 94 produk dan label
masih memakai 110 pasangan draf.

| Kelompok             | Event | A · Nama       | B · Nama + deskripsi |
| Dev                  | 10    | 20,00% (6/30)  | 30,00% (9/30)        |
| Test                 | 20    | 28,33% (17/60) | 43,33% (26/60)       |
| Test dengan deskripsi| 14    | 21,43% (9/42)  | 42,86% (18/42)       |
| Test tanpa deskripsi | 6     | 44,44% (8/18)  | 44,44% (8/18)        |

B tetap menjadi konfigurasi model berdasarkan skor dev. Pada benchmark
sebelumnya, dengan 30 produk dan label sintetis, skor test A adalah 58,33%
dan skor test B adalah 78,33%. Katalog dan label yang berbeda membatasi
perbandingan langsung.

Pada benchmark historis katalog 94 produk, ranking dari artefak
[`tfidf_b.json`](artifacts/recommendations/tfidf_b.json) memperoleh
Precision@3 test 51,67% (31/60) setelah review terhadap lima label relevansi.
Perubahan skor pada benchmark tersebut berasal dari review label.

#### Evaluasi konfigurasi API

Evaluasi menggunakan katalog 99 produk dan [20 event uji sintetis](data/recommendations/review/api-readiness-v3/events.csv)
dengan [label relevansi yang sama](data/recommendations/review/api-readiness-v3/relevance.csv).
Precision@3 dihitung dari 60 slot rekomendasi. Slot kosong dan produk tanpa
label relevan bernilai nol.

Perbandingan model memakai **TF-IDF B** dan **BM25** (`k1=1.2`, `b=0.75`).
TF-IDF B memakai cosine similarity untuk menghitung skor kecocokan. Kedua
model menerima input dan katalog dengan tag kegunaan yang sama. Aturan
reranking pada kolom yang sama juga identik.

| Model    | Precision@3 dengan aturan baseline | Precision@3 dengan aturan final |
| TF-IDF B | 80,00% (48/60)                     | 85,00% (51/60)                  |
| BM25     | 76,67% (46/60)                     | 78,33% (47/60)                  |

[API rekomendasi](app/services/product_recommender.py) memakai TF-IDF B
dengan aturan reranking final. Dibandingkan aturan baseline pada TF-IDF B,
aturan tambahan untuk kebutuhan event dan batasan bahan menghasilkan tiga
rekomendasi relevan tambahan pada set uji yang sama.

Label set uji belum ditinjau oleh penilai independen. Hasil ini mengukur
relevansi tiga produk teratas pada skenario sintetis. Performa pada event
nyata belum dapat disimpulkan.

Jalankan perintah berikut dari folder `ai-service` pada tahap pelatihan ulang.

```powershell
python -m experiments.recommendations.evaluate test --export-model
```

Gunakan artefak langsung untuk inferensi lokal.

```python
from experiments.recommendations.rank_products import ProductRanker

ranker = ProductRanker.load_model_b()
recommendations = ranker.rank("Mencicipi Nasi dari Tiga Biji", description=None)
```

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
- Evaluasi rekomendasi menggunakan event sintetis dan label relevansi berstatus draf.
- REST API dan deployment belum diselesaikan.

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
