import json
import csv

import pytest

from src.cli_output import export_results, render_ip_table
from src.validator import is_valid_ip, validate_ip, validate_ips


SAMPLE_RESULTS = [
    {
        "ip": "8.8.8.8",
        "version": "IPv4",
        "country": "United States",
        "city": "Mountain View",
        "org": "Google LLC",
        "isp": "Google",
        "source_api": "https://ipapi.co",
        "status": "ok",
        "message": "Berhasil mengambil informasi IP",
    },
    {
        "ip": "2001:4860:4860::8888",
        "version": "IPv6",
        "country": "United States",
        "city": "Mountain View",
        "org": "Google LLC",
        "isp": "Google",
        "source_api": "https://ipapi.co",
        "status": "ok",
        "message": "Berhasil mengambil informasi IP",
    },
    {
        "ip": "999.1.1.1",
        "version": "Unknown",
        "country": "Unknown",
        "city": "Unknown",
        "org": "Unknown",
        "isp": "Unknown",
        "source_api": "https://ipapi.co",
        "status": "error",
        "message": "Format IP tidak valid",
    },
]


def test_tc01_valid_ipv4():
    """TC-01: IPv4 valid -> (True, 'IPv4', None)."""
    assert validate_ip("8.8.8.8") == (True, "IPv4", None)
    assert validate_ip(" 192.168.1.1 ") == (True, "IPv4", None)
    assert is_valid_ip("127.0.0.1") is True


def test_tc01_valid_ipv6():
    """TC-01: IPv6 valid -> (True, 'IPv6', None)."""
    assert validate_ip("2001:4860:4860::8888") == (True, "IPv6", None)
    assert validate_ip("::1") == (True, "IPv6", None)
    assert is_valid_ip("fe80::1") is True


def test_tc02_invalid_ip_formats():
    """TC-02: Format salah -> (False, None, pesan), tanpa exception."""
    invalid_inputs = [
        "999.1.1.1",
        "256.256.256.256",
        "bukan-ip",
        "example.com",
        "192.168.1.0/24",
        "2001:db8::1%eth0",
        "8.8.8",
        "8.8.8.8.8",
        "",
        "   ",
        None,
        8888,
    ]
    for value in invalid_inputs:
        is_valid, version, error = validate_ip(value)
        assert is_valid is False, value
        assert version is None, value
        assert isinstance(error, str) and error, value
        assert is_valid_ip(value) is False


def test_tc02_validate_ips_batch_mixed():
    """TC-02/PB-05: Batch campuran tidak berhenti pada item yang salah."""
    results = validate_ips(["8.8.8.8", "salah", "2001:db8::1"])
    assert [item["is_valid"] for item in results] == [True, False, True]
    assert [item["version"] for item in results] == ["IPv4", None, "IPv6"]
    assert results[1]["error"]


def test_tc03_export_results_json(tmp_path):
    """TC-03: Ekspor JSON ke tmp_path lalu baca kembali isinya."""
    output = tmp_path / "hasil" / "ip_info.json"

    returned = export_results(SAMPLE_RESULTS, output)

    assert returned == output
    assert output.exists()
    loaded = json.loads(output.read_text(encoding="utf-8"))
    assert loaded == SAMPLE_RESULTS
    assert loaded[0]["status"] == "ok"
    assert loaded[2]["status"] == "error"


def test_tc04_render_ip_table():
    """TC-04: Tabel CLI memuat header, baris IPv4/IPv6, dan pesan error."""
    table = render_ip_table(SAMPLE_RESULTS)

    assert "IP" in table
    assert "Version" in table
    assert "Country" in table
    assert "8.8.8.8" in table
    assert "2001:4860:4860::8888" in table
    assert "IPv4" in table
    assert "IPv6" in table
    assert "Error 999.1.1.1: Format IP tidak valid" in table
    # Header + separator + 3 baris data + 1 baris error.
    assert len(table.splitlines()) == 6


def test_tc04_render_ip_table_empty_and_incomplete():
    """TC-04: Tabel kosong dan item tidak lengkap tidak menimbulkan crash."""
    assert render_ip_table([]) == "Tidak ada hasil untuk ditampilkan."

    table = render_ip_table([{"ip": "1.1.1.1", "status": "ok"}])
    assert "1.1.1.1" in table
    assert "Unknown" in table


def test_tc05_export_results_csv(tmp_path):
    """TC-05: Ekspor CSV ke tmp_path lalu verifikasi header dan barisnya."""
    output = tmp_path / "ip_info.csv"

    returned = export_results(SAMPLE_RESULTS, output)

    assert returned == output
    with output.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 3
    assert rows[0]["ip"] == "8.8.8.8"
    assert rows[0]["version"] == "IPv4"
    assert rows[1]["version"] == "IPv6"
    assert rows[2]["status"] == "error"
    assert rows[2]["message"] == "Format IP tidak valid"


def test_tc05_export_results_rejects_unknown_format(tmp_path):
    """TC-05: Format selain JSON/CSV ditolak dengan ValueError yang jelas."""
    with pytest.raises(ValueError, match="json.*csv"):
        export_results(SAMPLE_RESULTS, tmp_path / "hasil.txt")

    with pytest.raises(ValueError, match="json.*csv"):
        export_results(SAMPLE_RESULTS, tmp_path / "hasil.json", "xml")
