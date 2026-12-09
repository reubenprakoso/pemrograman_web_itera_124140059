# Praktikum Pengembangan Aplikasi Web — Pertemuan 7

## Identitas

- **Nama:** Reuben Prakoso
- **NIM:** 124140059
- **Kelas Praktikum:** RA
- **Program Studi:** Teknik Informatika

## Deskripsi aplikasi

ProductsAPI adalah REST API Pyramid untuk mengelola kategori dan produk. Aplikasi
menggunakan SQLAlchemy 2 ORM, PostgreSQL, Alembic, Marshmallow, dan service layer.

Dua model saling berelasi **one-to-many**: sebuah `Category` dapat memiliki
banyak `Product`, sementara setiap produk wajib mempunyai satu kategori melalui
`products.category_id` (foreign key dengan aturan `ON DELETE RESTRICT`). Produk
yang dihapus menggunakan soft delete (`is_active = false`) agar riwayatnya tetap
tersimpan; produk nonaktif tidak tampil di daftar atau endpoint detail. Kategori
yang masih memiliki produk tidak dapat dihapus.

## Persyaratan dan instalasi

- Python 3.10+
- PostgreSQL 12+

Buka PowerShell di folder ini:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[testing]"
```

Jika kebijakan PowerShell memblokir aktivasi, gunakan `venv\Scripts\activate.bat`
di Command Prompt. Untuk kendala panjang path Windows, buat venv di path pendek,
misalnya `C:\p7env`, dan aktifkan `C:\p7env\Scripts\Activate.ps1`.

## Konfigurasi PostgreSQL dan `.env`

Buat database PostgreSQL sebagai administrator di `psql`. Jika role
`pyramid_user` dari praktikum sebelumnya sudah tersedia, cukup buat databasenya;
jika belum, buat role terlebih dahulu:

```sql
CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
CREATE DATABASE products_api_db OWNER pyramid_user;
```

Jika role tersebut sudah ada, lewati baris `CREATE USER`.

Salin `.env.example` menjadi `.env` di folder proyek dan atur nilai koneksi:

```dotenv
DATABASE_URL=postgresql+psycopg2://pyramid_user:pyramid_pass@localhost:5432/products_api_db
```

Aplikasi dan Alembic membaca `DATABASE_URL` dari `.env`. File `.env` tidak
termasuk ke Git; jangan memasukkan kredensial produksi ke repository. Konfigurasi
contoh yang tertanam di `development.ini` hanya untuk PostgreSQL lokal praktikum.

## Migrasi, data contoh, dan server

Jalankan dari direktori yang berisi `development.ini`:

```powershell
alembic -c development.ini upgrade head
python -m products_api.scripts.initialize_db
pserve development.ini --reload
```

Migrasi awal membuat tabel `categories` dan `products`, termasuk indeks, batasan
harga positif, SKU unik, dan foreign key. Script seeding dapat dijalankan ulang
secara aman; script menambah kategori Electronics dan dua produk contoh.

## Endpoint API

Server lokal berjalan pada `http://127.0.0.1:6543`.

| Method | Endpoint               | Keterangan                                      |
| ------ | ---------------------- | ----------------------------------------------- |
| GET    | `/api/categories`      | Daftar kategori                                 |
| POST   | `/api/categories`      | Buat kategori                                   |
| GET    | `/api/categories/{id}` | Detail kategori                                 |
| PUT    | `/api/categories/{id}` | Ubah kategori secara parsial                    |
| DELETE | `/api/categories/{id}` | Hapus kategori yang belum memiliki produk (204) |
| GET    | `/api/products`        | Daftar produk aktif                             |
| POST   | `/api/products`        | Buat produk terkait kategori (201)              |
| GET    | `/api/products/{id}`   | Detail produk aktif                             |
| PUT    | `/api/products/{id}`   | Ubah produk secara parsial                      |
| DELETE | `/api/products/{id}`   | Soft delete produk (204)                        |

Contoh request:

```powershell
curl.exe -X POST http://127.0.0.1:6543/api/categories `
  -H "Content-Type: application/json" `
  -d '{"name":"Accessories","description":"Computer accessories"}'

curl.exe -X POST http://127.0.0.1:6543/api/products `
  -H "Content-Type: application/json" `
  -d '{"category_id":1,"name":"Wireless Mouse","description":"Bluetooth mouse","price":24.99,"sku":"MOUSE-01"}'
```

Marshmallow memvalidasi panjang teks, harga positif, SKU, dan tipe field. API
mengembalikan `400` untuk input tidak valid, `404` untuk resource yang tidak
ditemukan, dan `409` untuk SKU/nama kategori duplikat atau kategori yang masih
memiliki produk.

## Pengujian

Pengujian memakai SQLite sementara, sehingga tidak membutuhkan PostgreSQL atau
server aktif:

```powershell
pytest
```

`tests/test_api.py` menguji operasi CRUD produk dan kategori, relasi foreign key,
validasi masukan, soft delete, serta pencegahan penghapusan kategori yang masih
memiliki produk.

## Susunan layer

- `products_api/models/`: model SQLAlchemy dan session per request.
- `products_api/schemas/`: validasi input dan serialisasi Marshmallow.
- `products_api/services/`: logika bisnis serta akses data.
- `products_api/views/`: HTTP handlers Pyramid.
- `products_api/alembic/`: konfigurasi dan revision migrasi.
- `tests/`: pengujian endpoint WebTest.

Bonus frontend React bersifat opsional dan tidak disertakan; fokus implementasi
ini adalah semua komponen backend wajib pada rubrik.
