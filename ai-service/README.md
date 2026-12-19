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
serta karakter komunikasi JAVARA. Layanan ini juga menyediakan
rekomendasi produk berdasarkan informasi event.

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

Untuk rekomendasi produk, administrator perlu memilih produk yang sesuai
dengan kebutuhan event tanpa menelusuri seluruh katalog. Model memakai
nama event dan deskripsi jika tersedia untuk mengurutkan kandidat dan
mengembalikan maksimal tiga produk.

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
menggunakan TF-IDF dan cosine similarity. Konfigurasi B memakai nama event
dan deskripsi jika tersedia, lalu menerapkan filter dan pemeringkatan ulang
untuk tema bingkisan, peran bahan, dan kecocokan produk.

### 5.4. REST API
Layanan REST API dirancang untuk menghubungkan AI Service
dengan backend utama sistem Event Management JAVARA.

Endpoint yang tersedia

- `GET /health` untuk memeriksa status layanan.
- `POST /generate/caption` untuk menghasilkan caption.
- `POST /generate/poster` untuk menghasilkan poster.
- `POST /recommend/products` untuk menghasilkan rekomendasi produk.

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
|-- data/
|   `-- recommendations/
|
|-- artifacts/
|   `-- recommendations/
|
|-- experiments/
|   |-- brand_knowledge/
|   |-- gemini/
|   |-- recommendations/
|   `-- check_enviorment.py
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
- data/recommendations : Katalog produk, event sintetis, dan label relevansi
- artifacts/recommendations : Artefak model dari benchmark terdahulu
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
- Google Gemini API Key untuk pengujian caption dan poster dengan provider asli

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
GEMINI_MODEL=gemini-3.8-flash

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

### 10.8. Integrasi Rekomendasi Produk

Backend utama memanggil `POST /recommend/products` di AI Service.
Kirim `Content-Type: application/json` dan `X-API-Key` berisi nilai
`AI_SERVICE_API_KEY` dari konfigurasi server. Simpan API key di backend.

`name` wajib dan harus berisi teks. `description` bisa berupa string, `null`,
atau dihilangkan. Deskripsi kosong memakai nama saja. `event_id` opsional,
menerima string atau integer, dan tidak dipakai untuk mencari detail event.

Contoh request dengan deskripsi

```json
{
  "event_id": "AR-005",
  "name": "Tumis Beras Cokelat untuk Dapur Komunitas",
  "description": "Gunakan beras cokelat satu varietas. Beras campur dikecualikan. Tambahkan minyak kelapa netral dan kecap asin kedelai untuk bumbu."
}
```

Contoh respons dari request di atas

```json
{
  "source": "model",
  "items": [
    {"product_id": "JV-menthik-susu-brown-rice", "name": "Menthik Susu Brown Rice", "category": "Rice, Grains & Beans"},
    {"product_id": "JV-kecap-asin-kedelai", "name": "Kecap Asin Kedelai", "category": "Sauce & Condiments"},
    {"product_id": "JV-organic-coconut-cooking-oil", "name": "Organic Coconut Cooking Oil", "category": "Coconut Oil"}
  ]
}
```

Respons `200` memuat 0–3 item dalam urutan rekomendasi. `product_id` memakai
ID katalog JAVARA. Status `401` berarti key hilang atau salah, `422` berarti
payload tidak valid, dan `503` berarti konfigurasi atau model tidak tersedia.

### 10.9. Uji Rekomendasi Produk melalui Swagger

Untuk uji lokal, isi `AI_SERVICE_API_KEY` dan setel `API_DOCS_ENABLED=true`
di `.env`. Konfigurasi aplikasi memerlukan `GEMINI_API_KEY` yang tidak
kosong. Untuk uji endpoint rekomendasi saja, nilai contoh dapat dipakai
karena inferensi rekomendasi berjalan lokal.

1. Jalankan service dari folder `ai-service` sesuai bagian 10.7.
2. Buka [Swagger UI](http://127.0.0.1:8000/docs). Klik **Authorize** dan masukkan nilai `AI_SERVICE_API_KEY`. Skema tersedia di [`/openapi.json`](http://127.0.0.1:8000/openapi.json).
3. Buka **Recommendations**, pilih **POST /recommend/products**, lalu klik **Try it out**.
4. Tempel contoh JSON di bawah, klik **Execute**, dan periksa hasilnya di **Server response**.

Contoh request tanpa deskripsi

```json
{
  "event_id": "uji-001",
  "name": "Es Bunga dan Serai",
  "description": null
}
```

Pada uji lokal, respons `200` mengembalikan Tropical Blue, Lemongrass, dan
Dried Blue Pea Flower sesuai urutan. Menghilangkan field `description`
menghasilkan respons yang sama.

Ulangi langkah 4 dengan contoh request berdeskripsi dari bagian 10.8.
Respons `200` mengembalikan Menthik Susu Brown Rice, Kecap Asin Kedelai,
dan Organic Coconut Cooking Oil sesuai urutan. Pada kedua request,
`source` bernilai `"model"` dan jumlah `items` maksimal tiga.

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

### 11.9. Pengujian Endpoint Rekomendasi Produk

```bash
python -m pytest tests/test_api.py -q
```

Pengujian rekomendasi mencakup deskripsi `null`, deskripsi yang dihilangkan,
dan deskripsi yang melarang beras campur. Smoke test melalui HTTP lokal
juga memeriksa jumlah respons kosong atau kurang dari tiga, autentikasi,
dan validasi payload. Tes rekomendasi menggunakan endpoint
`POST /recommend/products`. Seluruh **213 tes** pada suite `tests` lulus.
Swagger dan OpenAPI juga berhasil diverifikasi. Uji endpoint pada
20 event verifikasi akhir menghasilkan Precision@3 **85,00% (51/60)**.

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

### 13.1. Evaluasi Rekomendasi Produk

[`products.csv`](data/recommendations/products.csv) berisi 99 produk dan
varian dari 14 kategori JAVARA. Kolom `source_url` memuat halaman sumber
setiap produk. ID berawalan `JV-` menghubungkan produk dengan label evaluasi.
Lima tambahan mencakup mocaf, pati sagu, serai, tepung beras, dan kacang hijau.
Tepung beras dan kacang hijau tercantum sebagai item berkemasan dalam promo
2021. [Katalog JAVARA](https://javara.co.id/products/) ·
[Catatan promo](https://javara.co.id/special-offer/hampers-keranjang-pangan-sehat-alami/)

Benchmark awal memakai [30 event sintetis](data/recommendations/events.csv)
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

- Nama memperoleh 36,67% (11/30) pada 0,5× dan 30,00% (9/30) pada 2×.
- Kategori memperoleh 36,67% (11/30) pada 0,5× dan 33,33% (10/30) pada 2×.
- Tag memperoleh 30,00% (9/30) pada 0,5× dan 36,67% (11/30) pada 2×.
- Deskripsi memperoleh 36,67% (11/30) pada 0,5× dan 33,33% (10/30) pada 2×.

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

- Baseline memperoleh 36,67% (11/30), dengan lima event mendapat 0/3.
- Tag kegunaan menaikkan skor menjadi 70,00% (21/30), dengan semua event mendapat minimal satu rekomendasi relevan.

Semua tambahan poin berasal dari lima event yang sebelumnya mendapat 0/3.
Lima event lain mempertahankan jumlah produk relevan di top 3. Tag dipilih
setelah audit dev, sehingga angka ini merupakan hasil pengembangan pada
split tersebut. Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_usage_tags_dev`.

**Eksperimen dorongan kategori dan peran bahan.** Baseline tahap ini adalah
B dengan tag kegunaan. Di antara kandidat dengan skor cosine positif,
kecocokan kategori mengalikan skor dengan 1,25 dan kecocokan peran bahan
mengalikan skor dengan 1,50. Semua varian memakai 99 produk dan 10 event
dev yang sama. Skor dihitung sebelum review tiga pasangan dev. Semua
varian memberi minimal satu rekomendasi relevan per event.

- Tag kegunaan memperoleh 70,00% (21/30).
- Tag kegunaan dan kategori memperoleh 70,00% (21/30).
- Tag kegunaan dan peran bahan memperoleh 76,67% (23/30).
- Tag kegunaan, kategori, dan peran bahan memperoleh 73,33% (22/30).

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

**Eksperimen jenis produk dan cakupan peran.** Di atas filter batasan
eksplisit, permintaan bingkisan memakai kandidat berbentuk paket. Jika
temanya beras, kandidat harus bertag beras. Untuk query dengan beberapa
peran minuman, pilih kandidat berbeda untuk kopi, cokelat minum, dan
sirup sesuai peran yang disebut.

Pada 10 event dev dan katalog 99 produk, baseline dan varian ini sama-sama
mendapat **93,33% (28/30)**. Kedua aturan baru tidak terpicu pada event
dev. Dalam contoh query terpisah, permintaan bingkisan beras menghasilkan
dua gift set, sedangkan permintaan kopi, cokelat panas, dan sirup menghasilkan
satu produk per peran. Contoh tersebut tidak ikut dihitung pada Precision@3.
Ulangi eksperimen dari folder `ai-service` dengan
`python -m experiments.recommendations.evaluate_product_intent_dev`.

**Pembandingan TF-IDF B dan BM25.** Kedua model memakai 99 produk dengan
tag kegunaan yang sama, tokenizer yang sama, query nama dan deskripsi
event, serta fungsi filter dan pemeringkatan ulang yang sama. BM25 memakai
`k1=1,2` dan `b=0,75`, dengan setiap istilah query dihitung sekali.

- TF-IDF B memperoleh 93,33% (28/30).
- BM25 memperoleh 80,00% (24/30).

Kedua model memberi minimal satu rekomendasi relevan per event.

TF-IDF B unggul pada *Tumpeng Rumahan* (3/3 vs 2/3), *Semangkuk Bubur
Nusantara* (3/3 vs 2/3), dan *Pengenalan Bumbu Dapur* (3/3 vs 1/3).
Tujuh event lain mendapat jumlah hasil relevan yang sama. Ulangi dari
folder `ai-service` dengan `python -m experiments.recommendations.evaluate_bm25_dev`.

Benchmark dengan 94 produk dan 110 pasangan label draf mencatat skor berikut.

- Dev pada 10 event menghasilkan 20,00% (6/30) untuk A dan 30,00% (9/30) untuk B.
- Test pada 20 event menghasilkan 28,33% (17/60) untuk A dan 43,33% (26/60) untuk B.
- Pada 14 event test dengan deskripsi, A memperoleh 21,43% (9/42) dan B memperoleh 42,86% (18/42).
- Pada 6 event test tanpa deskripsi, kedua konfigurasi memperoleh 44,44% (8/18).

Evaluasi ulang split test yang sama memakai katalog aktif 99 produk
dan label saat ini. Pada 20 event test, konfigurasi dasar A memperoleh
**40,00% (24/60)** dan konfigurasi dasar B memperoleh **56,67% (34/60)**.
Eksperimen ini memakai TF-IDF dasar. Jalankan ulang dengan
`python -m experiments.recommendations.evaluate test`.

B tetap menjadi konfigurasi model berdasarkan skor dev. Pada benchmark
sebelumnya, dengan 30 produk dan label sintetis, skor test A adalah 58,33%
dan skor test B adalah 78,33%. Katalog dan label yang berbeda membatasi
perbandingan langsung antara kedua benchmark.
[Dataset sintetis awal](https://chatgpt.com/space/page_16924b4964348191b5b66897a4234802)

### 13.2. Verifikasi Model dan Integrasi API

Cakupan peran bahan melengkapi top 3 dengan bahan yang disebut dalam
deskripsi event. Perbaikan ini meningkatkan Precision@3 TF-IDF B di dev
dari **93,33% (28/30)** menjadi **96,67% (29/30)**.

Verifikasi menggunakan kelompok event fiktif terpisah dari split dev dan test.

- Pada [set FV](data/recommendations/review/final-verification-v1/events.csv),
  TF-IDF B memperoleh **68,33% (41/60)** dari 20 event.
- Pada [set FC](data/recommendations/review/final-comparison-v2/events.csv),
  TF-IDF B dengan cakupan peran bahan memperoleh **80,00% (48/60)** dan BM25
  memperoleh **78,33% (47/60)**. Kedua model memakai katalog, label, dan aturan yang sama.
- Audit FC diikuti tiga koreksi. Tema beras hanya membatasi bingkisan saat
  diwajibkan. Minyak cabai yang diminta dipertahankan ketika slot bahan lain
  diisi. Beras campur disaring ketika skenario meminta satu varietas atau
  mengecualikan campuran. Skor regresi pada 10 event dev tetap **96,67% (29/30)**.

Verifikasi akhir menggunakan 20 event fiktif baru pada
[`api-readiness-v3`](data/recommendations/review/api-readiness-v3/config_lock.json).
Katalog berisi 99 produk dan label ditetapkan sebelum ranking.

| Model | Rekomendasi relevan | Precision@3 |
|---|---:|---:|
| TF-IDF B | 51 dari 60 | **85,00%** |
| BM25 | 47 dari 60 | 78,33% |

Kedua model memakai event, katalog, label, dan aturan pemeringkatan
ulang yang sama. TF-IDF B dipilih karena menghasilkan empat
rekomendasi relevan lebih banyak dan mencapai target 85% pada set ini.
Tiga koreksi menaikkan skor TF-IDF B dari **80,00% (48/60)** menjadi
**85,00% (51/60)**. Pengujian ulang melalui REST API lokal menghasilkan
skor **85,00% (51/60)**.

REST API menggunakan konfigurasi TF-IDF B tersebut. Indeks dibangun dari
katalog dan pengayaan tag yang sama, lalu disimpan di memori per proses.
Muat ulang proses layanan setelah katalog berubah. Artefak
[`tfidf_b.json`](artifacts/recommendations/tfidf_b.json) adalah ekspor
benchmark lama.

Jalankan ulang eksperimen regresi dari folder `ai-service`.

```bash
python -m experiments.recommendations.evaluate_recommendation_fixes_dev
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
- Evaluasi rekomendasi memakai event sintetis dan label relevansi berstatus draf.
- Deployment produksi masih dalam pengembangan.

## 16. Referensi

### 16.1. Sumber Data dan Model

- Produk dan varian berasal dari katalog publik JAVARA. Sumber setiap produk tersimpan di kolom `source_url`. [Katalog resmi](https://javara.co.id/products/) · [Data produk](data/recommendations/products.csv)
- Event dibuat secara sintetis untuk proyek ini. Label disusun dari skenario dan informasi katalog. [Event](data/recommendations/events.csv) · [Pembagian dev dan test](data/recommendations/event_splits.csv) · [Label relevansi](data/recommendations/relevance.csv)
- Set akhir memakai event baru dan label yang disusun sebelum ranking. Label tersebut belum ditinjau oleh penilai independen. [Event verifikasi akhir](data/recommendations/review/api-readiness-v3/events.csv) · [Label verifikasi akhir](data/recommendations/review/api-readiness-v3/relevance.csv)
- Rujukan untuk pengayaan tag dicatat per produk di kode. [Tag kegunaan dan sumber](experiments/recommendations/evaluate_usage_tags_dev.py)
- TF-IDF B dan BM25 diimplementasikan di dalam proyek menggunakan pustaka standar Python. [TF-IDF B](experiments/recommendations/rank_products.py) · [BM25](experiments/recommendations/evaluate_bm25_dev.py)
- Sumber referensi Brand Knowledge tercatat di [daftar sumber](knowledge_base/sources.json).

### 16.2. Layanan dan Dependensi Python

Daftar dependensi yang dipasang tersedia di [`requirements.txt`](requirements.txt).

- Layanan gambar untuk background poster. [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/)
- Paket Python untuk konfigurasi dan schema. [python-dotenv](https://pypi.org/project/python-dotenv/) · [Pydantic](https://pypi.org/project/pydantic/) · [Pydantic Settings](https://pypi.org/project/pydantic-settings/)
- Paket Python untuk server dan HTTP. [FastAPI](https://pypi.org/project/fastapi/) · [Uvicorn](https://pypi.org/project/uvicorn/) · [HTTPX](https://pypi.org/project/httpx/)
- Paket Python untuk generasi dan pengolahan konten. [Google GenAI](https://pypi.org/project/google-genai/) · [Pillow](https://pypi.org/project/Pillow/)
- Paket Python untuk pengujian dan eksperimen. [Pytest](https://pypi.org/project/pytest/) · [IPykernel](https://pypi.org/project/ipykernel/)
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
