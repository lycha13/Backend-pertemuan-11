# Frontend Pertemuan 10 — Integrasi RESTful API AgriManage (Flask + MySQL + MongoDB)

**Nama:** Dhini Alycha Suwandi  
**NIM:** 1125102224  
**Mata Kuliah:** Dasar Pemrograman Frontend (KK112104)  
**Repositori:** https://github.com/lycha13/frontend-pertemuan-10

## 1. Deskripsi Sistem
Aplikasi frontend modular berbasis **ES Modules** dan **Fetch API** yang terintegrasi dengan backend **AgriManage** (`Flask` + `MySQL` + `MongoDB`). Antarmuka terdiri dari:
- **Halaman User (Beranda):** Katalog publik (*read-only*) untuk melihat data PPKL (Lahan), Analisis Data (Tanaman), dan Administrasi dengan fitur pencarian dan paginasi.
- **Dashboard Admin (PPKL, Analisis Data, Administrasi):** Operasi **CRUD lengkap** (`GET`, `POST`, `PUT`, `DELETE`), relasi 1:N Lahan–Tanaman, serta pencatatan otomatis *audit log* aktivitas admin ke endpoint MongoDB (`/api/v1/logs`).

## 2. Penerapan Konsep Pertemuan 9 & 10
1. **Asynchronous Non-Blocking & Promise Chaining (Pertemuan 9):** Seluruh permintaan jaringan menggunakan rantai `.then()`, `.catch()` terpusat, tanpa memblokir *Call Stack* utama peramban.
2. **Siklus Dua Tahap Fetch API & Validasi `response.ok` (Pertemuan 10):** Memeriksa status HTTP sebelum memanggil `response.json()` agar galat validasi `400` maupun `404` tertangkap dengan pesan yang jelas.
3. **Query Parameters (`URLSearchParams`) & Serialisasi JSON:** Menyusun parameter `?page`, `?per_page`, dan `?search` secara dinamis serta men-serialisasi payload `POST`/`PUT` menggunakan `JSON.stringify()` dengan header `Content-Type: application/json`.

## 3. Skenario Pengujian & Bukti Inspeksi DevTools
1. **GET Paginated & Search (`200 OK`):** Memuat daftar lahan, tanaman, dan administrasi dengan parameter `?page=1&per_page=5&search=...`.
2. **POST Create & Audit Log (`201 Created`):** Menyimpan data baru ke MySQL dan mencatat aktivitas ke koleksi MongoDB `pertemuan-9`.
3. **PUT Update (`200 OK`):** Memperbarui lokasi lahan, status pertumbuhan tanaman, atau kontak pengelola.
4. **DELETE (`200 OK`) & Error Handling (`400 Bad Request`):** Menghapus item berdasarkan ID serta menampilkan pesan galat merah di UI saat validasi backend gagal.

*(Lampirkan tangkapan layar DevTools tab Network: Request Headers, Request Payload JSON, Status Code 200/201, dan Preview JSON Envelope di bawah bagian ini.)*