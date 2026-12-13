# devasc-jk4-ip-info

## 1. Ringkasan

`devasc-jk4-ip-info` adalah proyek CLI Python untuk memvalidasi alamat
IPv4/IPv6, mengambil informasi alamat IP dari layanan eksternal
(ipapi.co), menampilkan hasilnya sebagai tabel di terminal, dan
mengekspor hasil batch ke berkas JSON atau CSV.

README ini selaras dengan isi branch `main` saat ini, yaitu hasil
*final integration* seluruh bagian proyek: API client, validator,
tabel CLI, error handler, unit test, CLI `main.py` sebagai entry
point, serta CI Jenkins (`Jenkinsfile`). Bagian-bagian tersebut
sebelumnya dikerjakan bertahap per *act* (antara lain Act 3:
validator dan tabel CLI, Act 4: unit test) lalu digabungkan ke
`main`.

## 2. Fitur

- CLI `main.py`: menerima satu atau lebih alamat IP, menampilkan
  tabel hasil, dan dapat mengekspor hasil ke JSON atau CSV.
- Validasi IPv4 dan IPv6 tanpa koneksi jaringan (`src/validator.py`),
  dengan hasil terstruktur `(is_valid, version, error)`.
- Pengambilan informasi IP — negara, kota, organisasi, dan ISP —
  melalui ipapi.co (`src/api_client.py`).
- Pemrosesan batch: satu IP yang gagal tidak menggagalkan seluruh
  batch.
- Tabel terminal yang rata untuk hasil batch (`src/cli_output.py`).
- Ekspor hasil batch ke berkas JSON atau CSV, termasuk pembuatan
  folder tujuan secara otomatis.
- Pesan kesalahan yang ramah pengguna (`src/error_handler.py`).
- Unit test dengan pytest di folder `tests/`.
- CI Jenkins melalui `Jenkinsfile` (lihat bagian 9).

## 3. Struktur proyek

```text
devasc-jk4-ip-info/
├── .gitignore
├── CONTRIBUTORS.md
├── Jenkinsfile
├── README.md
├── main.py
├── requirements.txt
├── docs/
│   ├── Prompt_4_Test_Plan_Refleksi_Slide.md
│   └── Refleksi_Prompt_3_Validator_dan_Tabel_CLI.md
├── src/
│   ├── __init__.py
│   ├── api_client.py
│   ├── cli_output.py
│   ├── error_handler.py
│   └── validator.py
└── tests/
    ├── test_api_client.py
    ├── test_cli_output.py
    ├── test_error_handler.py
    └── test_validator.py
```

## 4. Prasyarat

- Python 3.10 atau lebih baru
- `pip`
- Koneksi internet untuk memanggil API informasi IP
  (validasi dan unit test tidak membutuhkan koneksi)

## 5. Instalasi

```bash
git clone https://github.com/fahmi0812/devasc-jk4-ip-info.git
cd devasc-jk4-ip-info
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Di Windows, aktivasi virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

`requirements.txt` berisi dependensi proyek, yaitu `requests` dan
`pytest`.

## 6. Konfigurasi

Konfigurasi dibaca dari environment variable; semua bersifat opsional:

| Variable          | Default                  | Keterangan                |
| ----------------- | ------------------------ | ------------------------- |
| `IP_API_BASE_URL` | `https://ipapi.co`       | Base URL layanan IP info. |
| `IP_API_KEY`      | kosong                   | API key bila diperlukan.  |
| `IP_API_TIMEOUT`  | `5`                      | Timeout request (detik).  |

Jangan commit berkas `.env` atau API key asli ke repository.

## 7. Cara penggunaan

### 7.1 CLI `main.py`

Jalankan CLI dari root proyek dengan satu atau lebih alamat IP:

```bash
python main.py 8.8.8.8
python main.py 8.8.8.8 2001:4860:4860::8888 999.1.1.1
python main.py 8.8.8.8 --timeout 10
python main.py 8.8.8.8 -o hasil/ip_info.json
python main.py 8.8.8.8 -o hasil/ip_info.csv --format csv
python main.py --help
```

Opsi yang tersedia sesuai `main.py`:

- `ips` (posisional, wajib, satu atau lebih): alamat IPv4/IPv6 yang
  akan diproses.
- `--timeout DETIK`: timeout request API dalam detik, bilangan
  bulat positif, default `5`.
- `-o` / `--output PATH`: simpan hasil ke berkas JSON atau CSV;
  folder tujuan dibuat otomatis bila belum ada.
- `--format {json,csv}`: format berkas keluaran; hanya boleh
  dipakai bersama `-o`/`--output`. Bila tidak disebutkan, format
  ditentukan dari ekstensi berkas (`.json` atau `.csv`).

IP yang tidak valid ditampilkan sebagai baris gagal di tabel tanpa
menghentikan pemrosesan IP lainnya. Exit code CLI:

- `0`: semua IP berhasil diproses (dan ekspor berhasil bila diminta).
- `1`: ada minimal satu IP yang gagal (tidak valid atau gagal
  diambil informasinya).
- `2`: ekspor berkas gagal.

### 7.2 Validator, API client, tabel, dan ekspor (sebagai library)

```python
from src.api_client import fetch_batch_ip_info
from src.cli_output import export_results, render_ip_table
from src.validator import validate_ip, validate_ips

validate_ip("8.8.8.8")
# (True, 'IPv4', None)

validate_ip("2001:4860:4860::8888")
# (True, 'IPv6', None)

validate_ip("999.1.1.1")
# (False, None, 'Format alamat IP tidak valid: 999.1.1.1')

validate_ips(["8.8.8.8", "bukan-ip"])
# [{'ip': '8.8.8.8', 'is_valid': True, 'version': 'IPv4', 'error': None},
#  {'ip': 'bukan-ip', 'is_valid': False, 'version': None,
#   'error': 'Format alamat IP tidak valid: bukan-ip'}]

results = fetch_batch_ip_info(["8.8.8.8", "999.1.1.1"], timeout=10)
print(render_ip_table(results))
export_results(results, "hasil/ip_info.json")
export_results(results, "hasil/ip_info.csv")
```

Validator menolak string kosong, spasi di tengah alamat, notasi
CIDR (misalnya `192.168.1.0/24`), dan zone identifier IPv6
(misalnya `fe80::1%eth0`).

## 8. Contoh output

```text
+---------------+---------+----------------+---------------+----------------+---------+
| IP            | Version | Country        | City          | Organization   | Status  |
+---------------+---------+----------------+---------------+----------------+---------+
| 8.8.8.8       | IPv4    | United States  | Mountain View | Google LLC     | success |
+---------------+---------+----------------+---------------+----------------+---------+
```

## 9. CI (Jenkins)

Pipeline CI didefinisikan di `Jenkinsfile` dengan stage berikut:

1. **Checkout** — mengambil kode dari repository (`checkout scm`).
2. **Install Dependencies** — membuat virtual environment `.venv`
   lalu memasang dependensi dari `requirements.txt`
   (`pip install -r requirements.txt`).
3. **Syntax Check** — memeriksa sintaks berkas Python dengan
   `python -m py_compile main.py src/*.py tests/*.py`.
4. **Test** — menjalankan unit test dengan pytest dan menulis
   laporan JUnit ke `reports/junit.xml`
   (`pytest -q --junitxml=reports/junit.xml`).

Setelah pipeline selesai (`post`), Jenkins mempublikasikan laporan
JUnit dari `reports/junit.xml` dan mengarsipkan berkas laporan
tersebut sebagai artifact.

## 10. Pengujian

Dari root proyek:

```bash
pytest -q
```

Test yang tersedia:

- `tests/test_api_client.py` — API client (respons sukses, error,
  batch, timeout).
- `tests/test_cli_output.py` — tabel CLI dan ekspor JSON/CSV.
- `tests/test_error_handler.py` — pesan kesalahan yang ramah
  pengguna.
- `tests/test_validator.py` — validator IPv4/IPv6 (TC-01 s.d. TC-05):
  IPv4 valid, IPv6 valid, IPv4 tidak valid, string kosong, dan
  input bukan string.

Rencana pengujian dan refleksi Act 4 ada di
`docs/Prompt_4_Test_Plan_Refleksi_Slide.md`.

Rencana pengujian:

| ID    | Skenario                           | Input               | Hasil yang diharapkan          |
| ----- | ---------------------------------- | ------------------- | ------------------------------ |
| TC-01 | IPv4 valid                         | `8.8.8.8`           | `(True, "IPv4", None)`         |
| TC-02 | IPv6 valid                         | `2001:4860::8888`   | `(True, "IPv6", None)`         |
| TC-03 | IPv4 tidak valid                   | `999.1.1.1`         | `(False, None, <pesan error>)` |
| TC-04 | String kosong                      | `""`                | `(False, None, <pesan error>)` |
| TC-05 | Input bukan string                 | `123`               | `(False, None, <pesan error>)` |
| TC-06 | Batch berisi IP valid dan invalid  | `["8.8.8.8", "x"]`  | Hasil valid dan error terpisah |
| TC-07 | Ekspor hasil ke JSON dan CSV       | Hasil batch contoh  | Berkas terbentuk dan terbaca   |

## 11. Kontributor

Daftar kontributor dan kontribusi masing-masing anggota dicatat di
[`CONTRIBUTORS.md`](CONTRIBUTORS.md).

## 12. Kontribusi, branch, dan keamanan

- Gunakan branch fitur terpisah dan buat pull request ke `main`.
- Branch `main` dilindungi; perubahan masuk melalui pull request.
- Jangan commit `.env`, API key, token, password, atau data sensitif.
- Alamat IP privat (misalnya `192.168.1.1`) valid secara format,
  tetapi layanan eksternal mungkin tidak memiliki data lokasinya.
