# Prompt 4 — Test Plan, Refleksi Manager, dan Kerangka Slide

Dokumen ini adalah hasil Act 4 untuk proyek `devasc-jk4-ip-info`:
test plan TC-01 s.d. TC-05, enam pertanyaan refleksi Manager Act 4
beserta draf jawabannya, dan kerangka slide presentasi Act 3 & Act 4.

Branch terkait:

- Act 3: `feat/zura-cli-table` — `src/validator.py`,
  `src/cli_output.py`, `README.md`.
- Act 4: `feat/zura-unit-tests` — `tests/test_validator.py` dan
  dokumen ini (dibuat dari branch Act 3 agar test dapat mengimpor
  modul yang diuji).

---

## A. Test Plan TC-01 s.d. TC-05

### A.1 Ruang lingkup dan strategi

- **Yang diuji:** validasi IP, penanganan error API, tabel CLI, dan
  ekspor JSON/CSV (PB-05).
- **Yang tidak diuji:** ketersediaan dan isi data layanan ipapi.co
  yang sebenarnya; respons API di-*mock* agar test cepat, stabil, dan
  dapat berjalan tanpa internet.
- **Alat:** Python 3.10+, `pytest`, `unittest.mock`, dan fixture
  `tmp_path` untuk berkas hasil ekspor.
- **Kriteria lulus:** seluruh test hijau (`python -m pytest -q`),
  tidak ada test yang bergantung pada jaringan, dan setiap TC di
  bawah terwakili minimal satu test otomatis.

### A.2 Rincian kasus uji

| ID | Tujuan | Data / skenario | Hasil yang diharapkan | Test otomatis |
| --- | --- | --- | --- | --- |
| TC-01 | IP valid diterima dan dikenali versinya; respons API sukses dipetakan ke key standar | `8.8.8.8`, `192.168.1.1`, `2001:4860:4860::8888`, `::1`; mock API 200 OK | `(True, "IPv4", None)` / `(True, "IPv6", None)`; hasil API `status="ok"` dengan `version`, `country`, `city`, `org`, `isp`, `source_api` terisi | `test_tc01_valid_ipv4`, `test_tc01_valid_ipv6`, `test_tc01_ipv4_success`, `test_tc01_ipv6_success` |
| TC-02 | Input dan respons yang salah ditangani tanpa crash | `999.1.1.1`, hostname, CIDR `192.168.1.0/24`, zone ID, string kosong, `None`, angka; mock timeout, HTTP 500/429, JSON tidak valid | Validator mengembalikan `(False, None, pesan)`; API client melempar `APITimeoutError` / `APIResponseError` yang spesifik | `test_tc02_invalid_ip_formats`, `test_tc02_validate_ips_batch_mixed`, `test_tc02_timeout`, `test_tc02_http_error_500`, `test_tc02_invalid_json` |
| TC-03 | Ekspor JSON (PB-05) menulis data yang sama persis dengan hasil batch | 3 hasil campuran (IPv4 ok, IPv6 ok, 1 error) diekspor ke `tmp_path/hasil/ip_info.json` | Folder tujuan dibuat otomatis; berkas terbaca kembali dengan `json.loads` dan isinya sama persis, termasuk item `status="error"` | `test_tc03_export_results_json` |
| TC-04 | Tabel CLI menampilkan seluruh hasil dengan jelas; versi IP yang tidak didukung API dilaporkan khusus | Hasil campuran yang sama; tabel kosong; item tidak lengkap; mock API menolak IPv6 | Header dan baris IPv4/IPv6 tampil; alasan item error tampil di bawah tabel; tabel kosong menampilkan pesan, bukan crash; penolakan API melempar `UnsupportedIPVersionError` | `test_tc04_render_ip_table`, `test_tc04_render_ip_table_empty_and_incomplete`, `test_tc04_unsupported_ip_version` |
| TC-05 | Ekspor CSV (PB-05) benar strukturnya; format ekspor yang tidak dikenal ditolak | Hasil campuran diekspor ke `tmp_path/ip_info.csv`; percobaan ekspor `.txt` dan format `"xml"` | CSV memiliki header 9 kolom standar dan 3 baris data yang sesuai; format tidak dikenal melempar `ValueError` yang menjelaskan pilihan `json`/`csv` | `test_tc05_export_results_csv`, `test_tc05_export_results_rejects_unknown_format` |

Catatan PB-05: batch campuran (sukses + gagal) juga diuji pada level
API client melalui `test_pb05_batch_mixed` — satu IP yang gagal
menghasilkan item `status="error"` tanpa menghentikan IP lain, dan
item error tersebut tetap ikut tertampil di tabel serta tereksport ke
JSON/CSV.

### A.3 Cara menjalankan dan mencatat hasil

```bash
python -m pytest -q
```

Catat pada laporan kelompok: tanggal pengujian, branch dan commit
yang diuji, jumlah test lulus/gagal, serta tangkapan layar atau
salinan keluaran terminal sebagai bukti. Jika ada test gagal, catat
ID TC-nya, pesan error, dan tindak lanjutnya sebelum branch
di-*merge*.

---

## B. Enam Pertanyaan Refleksi Manager Act 4

Draf jawaban di bawah ini ditulis dari sudut pandang pelaksana Act 3
& 4 dan dapat disesuaikan dengan pengalaman masing-masing sebelum
dikirim ke grup.

1. **Apa tujuan utama Act 4, dan bagaimana kita tahu tujuan itu
   tercapai?**
   Tujuannya membuktikan perilaku Act 3 (validator, tabel CLI, ekspor)
   benar dan tidak mudah rusak saat diubah. Buktinya adalah test plan
   TC-01 s.d. TC-05 yang seluruhnya terwakili test otomatis dan
   berjalan hijau tanpa koneksi internet.

2. **Risiko apa yang paling besar pada fitur ini, dan bagaimana test
   menguranginya?**
   Risiko terbesar adalah input pengguna yang tidak terduga dan
   respons API yang berubah/gagal. Validator menolak format salah
   sebelum API dipanggil, error API dipisahkan menjadi exception yang
   spesifik, dan batch tidak crash karena satu item gagal — ketiganya
   dikunci oleh TC-02, TC-04, dan PB-05.

3. **Mengapa respons API di-mock dan ekspor diuji dengan `tmp_path`,
   bukan memakai layanan dan berkas sungguhan?**
   Agar test cepat, deterministik, dan aman diulang di komputer siapa
   pun: tidak bergantung pada jaringan, kuota API, atau isi folder
   proyek. `tmp_path` memberi folder bersih per test sehingga hasil
   ekspor dapat diverifikasi lalu dibuang otomatis.

4. **Apa yang belum tercakup oleh pengujian saat ini?**
   Panggilan API sungguhan (integrasi), batas rate-limit penyedia,
   tampilan tabel untuk data yang sangat panjang, dan antarmuka CLI
   ujung-ke-ujung (argumen baris perintah). Itu kandidat Act
   berikutnya bila waktu memungkinkan.

5. **Bagaimana pembagian branch membantu kerja kelompok?**
   Act 3 (`feat/zura-cli-table`) dan Act 4 (`feat/zura-unit-tests`)
   terpisah dari `main`, sehingga perubahan dapat ditinjau per tahap
   dan `main` selalu berisi kode yang sudah teruji. Branch Act 4
   dibuat dari Act 3 karena test-nya mengimpor modul Act 3.

6. **Apa langkah berikutnya setelah Act 4 selesai?**
   Menjalankan seluruh test, membuka pull request untuk ditinjau
   kelompok, mengirim ringkasan test plan dan refleksi ke grup
   WhatsApp, lalu menyiapkan slide presentasi Act 3 & Act 4. Perbaikan
   dari masukan peninjau dikerjakan di branch yang sama sebelum
   *merge*.

---

## C. Kerangka Slide Presentasi Act 3 & Act 4

### Act 3 — Validator & Tabel CLI (`feat/zura-cli-table`)

1. **Judul** — Nama proyek, act, nama pelaksana, branch.
2. **Masalah** — Input IP bebas rawan salah format; hasil API mentah
   sulit dibaca; belum ada cara menyimpan hasil batch.
3. **Validator** — Kontrak `(True, "IPv4"|"IPv6", None)` dan
   `(False, None, pesan)`; contoh valid vs tidak valid; tanpa
   jaringan sehingga gagalnya cepat dan jelas.
4. **Tabel CLI** — Contoh output `render_ip_table`; item error tetap
   tampil beserta alasannya; data tidak lengkap menjadi `Unknown`.
5. **Ekspor PB-05** — `export_results` ke JSON/CSV; format dari
   ekstensi; folder tujuan dibuat otomatis.
6. **Demo singkat** — Validasi → ambil data batch campuran → tabel →
   berkas JSON/CSV hasil ekspor.
7. **README** — 10 bagian: ringkasan s.d. kontribusi dan keamanan.

### Act 4 — Unit Test (`feat/zura-unit-tests`)

8. **Strategi pengujian** — Mock API, `tmp_path`, tanpa internet;
   kriteria lulus seluruh test hijau.
9. **Test plan TC-01 s.d. TC-05** — Tabel ringkas tujuan dan hasil
   yang diharapkan (dari Bagian A dokumen ini).
10. **Bukti hasil** — Keluaran `python -m pytest -q` dan jumlah test.
11. **Refleksi Manager** — Enam pertanyaan dan jawaban inti (Bagian B).
12. **Keterbatasan & langkah berikutnya** — Integrasi API sungguhan,
    CLI ujung-ke-ujung, pull request, dan *merge* setelah peninjauan.
13. **Penutup / tanya jawab** — Ringkasan satu kalimat per act dan
    tautan repository serta branch.
