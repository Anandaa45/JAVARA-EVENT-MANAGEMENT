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

Buka `http://localhost:5173`. Backend berjalan pada `http://localhost:5001` agar tidak berbenturan dengan layanan macOS yang sering memakai port 5000. Setelah `npm run db:seed`, kamu dapat login dengan akun demo berikut:

```text
Email: admin@gmail.com
Password: 12345678
```

Atau buat akun sendiri dari halaman **Create Account**.

## Pemeriksaan

Dengan backend dan database siap, jalankan:

```bash
cd backend
npm run verify:api

cd ../frontend
npm run build
npm run lint
```

## Variabel environment backend

Salin `backend/.env.example` menjadi `backend/.env`. Untuk Docker bawaan, nilai default sudah sesuai. Ganti `AUTH_SECRET` sebelum deployment.

## Struktur

```text
frontend/    React + Vite
backend/     Express API + PostgreSQL
ai-service/  Layanan AI FastAPI (opsional)
```
