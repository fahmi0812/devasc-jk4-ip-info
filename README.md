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
- CI Jenkins melalui `Jenkinsfile` (lihat bagian 6).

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

## 4. Instalasi

Butuh Python 3.10 atau lebih baru. Dari root proyek:

```bash
pip install -r requirements.txt
```

`requirements.txt` berisi dependensi proyek, yaitu `requests` dan
`pytest`.

## 5. Cara penggunaan

### 5.1 CLI `main.py`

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

### 5.2 API client

```python
from src.api_client import get_ip_info, get_multiple_ip_info

info = get_ip_info("8.8.8.8")
# {'ip': '8.8.8.8', 'country': ..., 'city': ..., 'org': ..., 'isp': ...}

batch = get_multiple_ip_info(["8.8.8.8", "999.1.1.1", "1.1.1.1"])
# IP tidak valid menghasilkan {'ip': ..., 'error': ...} tanpa
# menghentikan pemrosesan IP lain.
```

Timeout request dapat diatur, misalnya `get_ip_info("8.8.8.8", timeout=10)`.

### 5.3 Validator

```python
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
```

Validator menolak string kosong, spasi di tengah alamat, notasi
CIDR (misalnya `192.168.1.0/24`), dan zone identifier IPv6
(misalnya `fe80::1%eth0`).

### 5.4 Tabel CLI

```python
from src.api_client import get_multiple_ip_info
from src.cli_output import format_ip_table, print_ip_table

results = get_multiple_ip_info(["8.8.8.8", "999.1.1.1"])
print_ip_table(results)
# atau ambil string-nya saja:
teks_tabel = format_ip_table(results)
```

Kolom tabel: `No`, `IP`, `Status`, `Negara`, `Kota`, `Organisasi`,
`ISP`, `Keterangan`. Baris yang gagal ditandai `GAGAL` dengan pesan
kesalahan pada kolom `Keterangan`.

### 5.5 Ekspor JSON/CSV

```python
from src.cli_output import export_results

export_results(results, "hasil/ip_info.json")
export_results(results, "hasil/ip_info.csv")
export_results(results, "hasil/ip_info.txt", file_format="csv")
```

Format ditentukan dari `file_format` bila diberikan, atau dari
ekstensi berkas (`.json` / `.csv`). Folder tujuan dibuat otomatis
bila belum ada.

## 6. CI (Jenkins)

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

## 7. Pengujian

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

## 8. Kontributor

Daftar kontributor dan kontribusi masing-masing anggota dicatat di
[`CONTRIBUTORS.md`](CONTRIBUTORS.md).

## 9. Catatan

- Pengambilan informasi IP membutuhkan koneksi internet ke
  ipapi.co; validasi dan unit test validator tidak membutuhkan
  jaringan.
- Alamat IP privat (misalnya `192.168.1.1`) valid secara format,
  tetapi layanan eksternal mungkin tidak memiliki data lokasinya.
