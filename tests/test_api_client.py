"""
Unit test komprehensif untuk modul src/api_client.py menggunakan pytest dan unittest.mock.
Memastikan seluruh TC (TC-01, TC-02, TC-04, PB-05) terpenuhi tanpa koneksi internet.
"""

import pytest
from unittest.mock import patch, MagicMock
import requests

from src.api_client import (
    fetch_ip_info,
    fetch_batch_ip_info,
    APITimeoutError,
    APIResponseError,
    UnsupportedIPVersionError
)


class MockResponse:
    def __init__(self, json_data, status_code=200, text=""):
        self._json_data = json_data
        self.status_code = status_code
        self.text = text or str(json_data)

    def json(self):
        return self._json_data


@patch("src.api_client.requests.get")
def test_tc01_ipv4_success(mock_get):
    """TC-01: IPv4 200 OK JSON valid -> verifikasi key standar dan status ok."""
    mock_get.return_value = MockResponse({
        "ip": "8.8.8.8",
        "country_name": "United States",
        "city": "Mountain View",
        "org": "Google LLC",
        "isp": "Google"
    }, status_code=200)

    result = fetch_ip_info("8.8.8.8")
    assert result["status"] == "ok"
    assert result["version"] == "IPv4"
    assert result["ip"] == "8.8.8.8"
    assert result["country"] == "United States"
    assert result["city"] == "Mountain View"
    assert result["org"] == "Google LLC"
    assert result["isp"] == "Google"
    assert "source_api" in result


@patch("src.api_client.requests.get")
def test_tc01_ipv6_success(mock_get):
    """TC-01: IPv6 200 OK JSON valid -> verifikasi version == 'IPv6'."""
    mock_get.return_value = MockResponse({
        "ip": "2001:4860:4860::8888",
        "country_name": "United States",
        "city": "Mountain View",
        "org": "Google LLC",
        "isp": "Google"
    }, status_code=200)

    result = fetch_ip_info("2001:4860:4860::8888")
    assert result["status"] == "ok"
    assert result["version"] == "IPv6"
    assert result["ip"] == "2001:4860:4860::8888"


@patch("src.api_client.requests.get")
def test_tc02_timeout(mock_get):
    """TC-02: requests.exceptions.Timeout -> APITimeoutError."""
    mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

    with pytest.raises(APITimeoutError):
        fetch_ip_info("1.1.1.1")


@patch("src.api_client.requests.get")
def test_tc02_http_error_500(mock_get):
    """TC-02: HTTP 500 / 429 rate limit -> APIResponseError."""
    mock_get.return_value = MockResponse({}, status_code=500, text="Internal Server Error")

    with pytest.raises(APIResponseError):
        fetch_ip_info("8.8.8.8")


@patch("src.api_client.requests.get")
def test_tc02_invalid_json(mock_get):
    """TC-02: JSON tidak valid -> APIResponseError."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.side_effect = ValueError("Invalid JSON")
    mock_get.return_value = mock_resp

    with pytest.raises(APIResponseError):
        fetch_ip_info("8.8.8.8")


@patch("src.api_client.requests.get")
def test_tc04_unsupported_ip_version(mock_get):
    """TC-04: Respons API menyatakan versi IPv6 tidak didukung -> UnsupportedIPVersionError."""
    mock_get.return_value = MockResponse({
        "error": True,
        "reason": "IPv6 version not supported on this endpoint"
    }, status_code=200)

    with pytest.raises(UnsupportedIPVersionError):
        fetch_ip_info("2001:db8::1")


@patch("src.api_client.fetch_ip_info")
def test_pb05_batch_mixed(mock_fetch):
    """PB-05: fetch_batch_ip_info campuran IP sukses + 1 IP gagal -> tidak crash, status ok & error."""
    def side_effect(ip, timeout=5):
        if ip == "8.8.8.8":
            return {
                "ip": "8.8.8.8",
                "version": "IPv4",
                "country": "US",
                "city": "Mountain View",
                "org": "Google",
                "isp": "Google",
                "source_api": "https://ipapi.co",
                "status": "ok",
                "message": "Berhasil"
            }
        elif ip == "bad.ip.here":
            raise APIResponseError("Gagal mengambil data")
        else:
            raise APITimeoutError("Timeout")

    mock_fetch.side_effect = side_effect

    ips = ["8.8.8.8", "bad.ip.here", "1.1.1.1"]
    results = fetch_batch_ip_info(ips)

    assert len(results) == 3
    assert results[0]["status"] == "ok"
    assert results[0]["ip"] == "8.8.8.8"

    assert results[1]["status"] == "error"
    assert results[1]["ip"] == "bad.ip.here"
    assert "Gagal mengambil data" in results[1]["message"]

    assert results[2]["status"] == "error"
    assert results[2]["ip"] == "1.1.1.1"
    assert "Timeout" in results[2]["message"]
