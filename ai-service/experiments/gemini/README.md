
# Eksperimen Kapabilitas Gemini API

## 1. Tujuan

Eksperimen ini bertujuan untuk memvalidasi kemampuan
Gemini API melalui reusable Gemini Client sebelum
digunakan dalam pengembangan fitur Generative AI
pada JAVARA AI Service.

## 2. Jenis Eksperimen

1. Text Generation
2. Structured JSON Generation
3. Token Counting
4. Analisis Penggunaan Token dan Latency

## 3. Konfigurasi

Model yang digunakan:

- Provider: Google Gemini
- Model: gemini-3.8-flash
- SDK: google-genai
- Response validation: Pydantic

Konfigurasi runtime melalui file `.env`:

```dotenv
GEMINI_TIMEOUT_SECONDS=120
GEMINI_MAX_RETRIES=2
GEMINI_RETRY_DELAY_SECONDS=2
```

Konfigurasi timeout dapat disesuaikan melalui
environment variable tanpa mengubah source code.

## 4. Cara Menjalankan Eksperimen

Jalankan seluruh perintah dari root project
dengan virtual environment yang sudah aktif.

### Text Generation

```bash
python -m experiments.gemini.test_text_generation
```

### Structured JSON Generation

```bash
python -m experiments.gemini.test_structured_generation
```

### Token Counting

```bash
python -m experiments.gemini.test_token_counting
```

### Analisis Penggunaan Token

```bash
python -m experiments.gemini.analyze_token_usage
```

### Regression Testing

```bash
python -m pytest tests/ -v
```

## 5. Metrik Pengujian

- Keberhasilan text generation
- Validitas structured JSON output
- Kepatuhan terhadap instruksi
- Jumlah input token
- Jumlah output token
- Jumlah thinking token
- Total penggunaan token
- Latency dalam milidetik
- Jumlah percobaan request
- Finish reason

## 6. Hasil Awal Eksperimen

### Text Generation
Input tokens   : 57 
Output tokens  : 107 
Thinking tokens: 810 
Total tokens   : 974 
Latency        : 53874.85 ms 
Attempts       : 1 
Finish reason  : STOP 
Status         : Berhasil 

### Structured JSON Generation

Structured JSON generation berhasil dijalankan
setelah penyesuaian response schema dan timeout.

Output JSON divalidasi menggunakan Pydantic
sebelum digunakan oleh aplikasi.

## 7. Kendala dan Penyelesaian

### HTTP 400 - INVALID_ARGUMENT

Penyebab:

Parameter additionalProperties yang dihasilkan
oleh Pydantic tidak diterima oleh endpoint Gemini
melalui parameter response_schema.

Penyelesaian:

Menggunakan response_json_schema dengan
model_json_schema() untuk mengirim JSON Schema.

Validasi internal tetap menggunakan
model_validate_json() dan extra="forbid".

### HTTP 504 - DEADLINE_EXCEEDED

Kendala:

Request structured generation tidak selesai
sebelum deadline pemrosesan terlampaui.

Penyelesaian:

Meningkatkan konfigurasi timeout dari 60 detik
menjadi 120 detik melalui file .env

Structured generation berhasil pada percobaan
setelah penyesuaian tersebut.

## 8. Penyimpanan Hasil Eksperimen

Seluruh hasil eksperimen disimpan dalam format JSON
pada direktori:

outputs/experiments/gemini/

Hasil eksperimen dapat digunakan sebagai referensi
untuk evaluasi dan optimasi Generative AI.

## 9. Keterbatasan

- Eksperimen berfokus pada validasi integrasi API.
- Data event yang digunakan merupakan data sintetis.
- Eksperimen belum merupakan benchmark formal model.
- Kualitas brand alignment JAVARA belum dievaluasi.
- Latency dan penggunaan token dapat berbeda
  pada setiap request.
- Optimasi thinking tokens belum dilakukan.
- Keberhasilan satu request tidak menjamin
  kendala timeout tidak akan terjadi kembali.

## 10. Keamanan

- API key disimpan melalui file .env
- File .env tidak dimasukkan ke Git.
- File .env.example tidak mengandung kredensial asli.
- Hasil eksperimen tidak boleh mengandung API key.
- Raw experiment outputs tidak dimasukkan ke Git.
