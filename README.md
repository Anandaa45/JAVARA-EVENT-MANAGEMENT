# JAVARA Event Management

Platform manajemen event dengan React/Vite di frontend dan Express/PostgreSQL di backend.

## Prasyarat

- Node.js 20 atau lebih baru
- Docker Desktop (cara paling praktis untuk menjalankan PostgreSQL), atau PostgreSQL 16 yang berjalan lokal

## Menjalankan dengan Docker PostgreSQL

1. Jalankan database dari root project:

   ```bash
   docker compose up -d database
   ```

2. Buat konfigurasi backend lalu siapkan data:

   ```bash
   cp backend/.env.example backend/.env
   cd backend
   npm install
   npm run db:init
   npm run db:seed
   npm run dev
   ```

3. Di terminal lain, jalankan frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

Buka `http://localhost:5173`. Backend berjalan pada `http://localhost:5001`. Setelah `npm run db:seed`, kamu dapat login dengan akun demo berikut:

```text
Email: admin@gmail.com
Password: 12345678
```

Atau buat akun sendiri dari halaman **Create Account**.

## Mengaktifkan AI Caption dan Poster

AI Service telah diuji dengan Python 3.10. Caption memerlukan API key Gemini; poster juga memerlukan Cloudflare Workers AI. Isi `GEMINI_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, dan `CLOUDFLARE_API_TOKEN` di `ai-service/.env`. `AI_SERVICE_API_KEY` harus sama pada `ai-service/.env` dan `backend/.env`; `AI_SERVICE_URL` backend adalah `http://localhost:8000`.

Jalankan AI Service dari folder `ai-service`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Setelah mengubah `backend/.env`, restart backend. Di **AI Content Studio**, caption dapat diedit/disimpan sebagai draft dan poster dapat diunduh sebagai PNG.

## Pemeriksaan

Dengan backend dan database siap, jalankan:

```bash
cd backend
npm run verify:api

cd ../frontend
npm run build
npm run lint
```

AI Service tests:

```powershell
cd ai-service
.\.venv\Scripts\python.exe -m pytest tests -q
```

## Variabel environment backend

Salin `backend/.env.example` menjadi `backend/.env`. Untuk Docker bawaan, nilai default sudah sesuai. Ganti `AUTH_SECRET` sebelum deployment. Jangan commit file `.env` atau API key.

## Struktur

```text
frontend/    React + Vite
backend/     Express API + PostgreSQL
ai-service/  FastAPI untuk generasi caption dan poster
```

<!-- Trigger fresh Vercel deployment -->
