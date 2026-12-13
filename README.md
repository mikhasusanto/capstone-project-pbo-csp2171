# capstone-project-pbo-csp2171
```markdown
# Capstone Project PBO (CSP2171) - E-Commerce Inventory & Order Processing System

Aplikasi inventaris dan pemrosesan pesanan e-commerce berbasis Python 3.12 untuk tugas akhir mata kuliah Pemrograman Berorientasi Objek (CSP2171), Program Studi Teknik Informatika, Fakultas Teknik, Universitas Sam Ratulangi.

## Anggota Kelompok & Pembagian Tugas

- **Mikha Andrea Timothy Susanto - F - (250211060067)**: `models/__init__.py`, `models/base.py` (`PaymentGateway` ABC), `models/domain.py` (`CreditCardPayment`, `EWalletPayment`, enkapsulasi & validasi harga/stok produk, composition `Order`–`OrderItem`, aggregation `Order`–`Customer`–`Product`, `@classmethod`, `@staticmethod`), `models/services.py`, serta `main.py` & alur demo utama
- **Brian Junianto Kabo - F - (250211060032)**: `exceptions/__init__.py`, `exceptions/custom_exceptions.py` (hirarki custom exception) & pengecekan validasi/edge case pada domain
- **Gilbert Ulag (250211060060) - F -**: `storage/__init__.py`, `storage/persistence.py` (baca/tulis JSON pakai `pathlib.Path` dan `json`) & `data/app_data.json`

## Struktur Folder


capstone_project/
├── models/
│   ├── __init__.py
│   ├── base.py
│   ├── domain.py
│   └── services.py
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py
├── storage/
│   ├── __init__.py
│   └── persistence.py
├── data/
│   └── app_data.json
└── main.py

```

## Video Demo

* Tempat video demo: `[https://drive.google.com/file/d/1aqn8tvK881kOhc5dUpUgxJI1wPXJVK_V/view?usp=sharing]`

