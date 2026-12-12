# devasc-jk4-ip-info

## 1. Ringkasan

`devasc-jk4-ip-info` adalah proyek CLI Python untuk memvalidasi alamat
IPv4/IPv6, mengambil informasi alamat IP dari layanan eksternal
(ipapi.co), menampilkan hasilnya sebagai tabel di terminal, dan
mengekspor hasil batch ke berkas JSON atau CSV.

Proyek ini dikerjakan bertahap per *act*. Dokumen ini mencakup hasil
Act 3 (validator dan tabel CLI) serta Act 4 (unit test), di atas API
client yang sudah ada di `src/api_client.py`.

## 2. Fitur

- Validasi IPv4 dan IPv6 tanpa koneksi jaringan (`src/validator.py`),
  dengan hasil terstruktur `(is_valid, version, error)`.
- Pengambilan informasi IP — negara, kota, organisasi, dan ISP —
  melalui ipapi.co (`src/api_client.py`).
- Pemrosesan batch: satu IP yang gagal tidak menggagalkan seluruh
  batch; item tersebut dikembalikan dengan `status: "error"` (PB-05).
- Tabel hasil yang mudah dibaca di terminal (`src/cli_output.py`).
- Ekspor hasil batch ke JSON dan CSV (`export_results`, PB-05).
- Unit test tanpa koneksi internet: respons API di-*mock*, dan ekspor
  berkas diuji di folder sementara pytest (`tmp_path`).

## 3. Struktur Proyek

```text
devasc-jk4-ip-info/
├── .env.example            # Contoh konfigurasi (tanpa rahasia asli)
├── .gitignore
├── README.md
├── docs/
│   └── Prompt_4_Test_Plan_Refleksi_Slide.md
├── src/
│   ├── __init__.py
│   ├── api_client.py       # Klien ipapi.co + batch processing
│   ├── validator.py        # Act 3: validate_ip / validate_ips
│   └── cli_output.py       # Act 3: render_ip_table / export_results
└── tests/
    ├── test_api_client.py  # TC-01, TC-02, TC-04, PB-05 (mock API)
    └── test_validator.py   # Act 4: TC-01 s.d. TC-05 (validator, tabel, ekspor)
```

## 4. Prasyarat

- Python 3.10 atau lebih baru.
- `pip` untuk memasang dependensi.
- Koneksi internet hanya diperlukan saat benar-benar memanggil API;
  seluruh unit test berjalan luring (*offline*).

## 5. Instalasi

```bash
git clone https://github.com/fahmi0812/devasc-jk4-ip-info.git
cd devasc-jk4-ip-info
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install requests pytest
```

## 6. Konfigurasi

Salin `.env.example` menjadi `.env`, lalu sesuaikan bila perlu:

```bash
cp .env.example .env
```

| Variabel          | Keterangan                                   | Default            |
| ----------------- | -------------------------------------------- | ------------------ |
| `IP_API_BASE_URL` | URL dasar layanan informasi IP               | `https://ipapi.co` |
| `IP_API_TIMEOUT`  | Batas waktu permintaan (detik)               | `5`                |
| `IP_API_KEY`      | Kunci API bila penyedia memerlukannya        | *(kosong)*         |

Berkas `.env` tidak boleh di-*commit* (sudah tercantum di
`.gitignore`). Jangan pernah menulis kunci API asli di README, kode,
atau commit.

## 7. Cara Penggunaan

Validasi IP sebelum memanggil API:

```python
from src.validator import validate_ip

print(validate_ip("8.8.8.8"))
# (True, 'IPv4', None)

print(validate_ip("2001:4860:4860::8888"))
# (True, 'IPv6', None)

print(validate_ip("999.1.1.1"))
# (False, None, 'Format alamat IP tidak valid: 999.1.1.1')
```

Ambil informasi, tampilkan sebagai tabel, lalu ekspor:

```python
from src.api_client import fetch_batch_ip_info
from src.cli_output import export_results, render_ip_table

results = fetch_batch_ip_info(["8.8.8.8", "2001:4860:4860::8888", "999.1.1.1"])

print(render_ip_table(results))
export_results(results, "hasil/ip_info.json")   # JSON (PB-05)
export_results(results, "hasil/ip_info.csv")    # CSV  (PB-05)
```

`export_results` menentukan format dari ekstensi berkas, atau dari
argumen ketiga (`"json"` / `"csv"`), dan membuat folder tujuan secara
otomatis.

## 8. Contoh Output

```text
IP                   | Version | Country       | City          | Organization | Status
---------------------+---------+---------------+---------------+--------------+--------
8.8.8.8              | IPv4    | United States | Mountain View | Google LLC   | ok
2001:4860:4860::8888 | IPv6    | United States | Mountain View | Google LLC   | ok
999.1.1.1            | Unknown | Unknown       | Unknown       | Unknown      | error
Error 999.1.1.1: Format IP tidak valid: ...
```

Setiap hasil berbentuk dict dengan key `ip`, `version`, `country`,
`city`, `org`, `isp`, `source_api`, `status`, dan `message`, sehingga
struktur yang sama dapat ditampilkan sebagai tabel maupun diekspor ke
JSON/CSV tanpa konversi tambahan.

## 9. Pengujian

Jalankan seluruh unit test dari root proyek:

```bash
python -m pytest -q
```

Cakupan test plan:

| ID    | Fokus                                                                 |
| ----- | --------------------------------------------------------------------- |
| TC-01 | IP valid (IPv4 & IPv6) dan respons API sukses                         |
| TC-02 | Input tidak valid, timeout, error HTTP, dan JSON tidak valid          |
| TC-03 | Ekspor JSON terverifikasi dengan membaca ulang berkas (`tmp_path`)    |
| TC-04 | Tabel CLI (termasuk item error/kosong) dan versi IP tidak didukung    |
| TC-05 | Ekspor CSV dan penolakan format ekspor yang tidak dikenal (`tmp_path`) |

Detail langkah, data uji, dan hasil yang diharapkan ada di
`docs/Prompt_4_Test_Plan_Refleksi_Slide.md`.

## 10. Kontribusi, Branch, dan Keamanan

- Kerjakan perubahan pada branch fitur, bukan langsung di `main`:
  Act 3 di `feat/zura-cli-table`, Act 4 di `feat/zura-unit-tests`.
- Pastikan `python -m pytest -q` hijau sebelum membuka pull request.
- Tulis pesan commit yang menjelaskan *apa* dan *mengapa*, misalnya
  `feat(cli): tambah tabel hasil dan ekspor JSON/CSV`.
- Jangan meng-*commit* `.env`, kunci API, atau data pribadi. Gunakan
  `.env.example` untuk mendokumentasikan nama variabel saja.
- Laporkan hasil test plan dan refleksi ke grup kelompok setelah
  pengujian selesai.
