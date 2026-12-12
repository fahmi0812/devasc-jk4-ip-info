"""Validasi alamat IPv4 dan IPv6 untuk proyek devasc-jk4-ip-info.

Modul ini sengaja tidak melakukan koneksi jaringan. Tujuannya adalah
memastikan input pengguna sudah berbentuk alamat IP yang valid sebelum
diteruskan ke API client, sehingga kesalahan format dapat dilaporkan
dengan cepat dan jelas.
"""

from __future__ import annotations

import ipaddress


def validate_ip(ip: object) -> tuple[bool, str | None, str | None]:
    """Validasi satu alamat IP.

    Args:
        ip: Nilai yang akan divalidasi. Nilai non-string dianggap tidak
            valid, bukan memicu exception.

    Returns:
        Tuple ``(is_valid, version, error)``:

        * IP valid: ``(True, "IPv4", None)`` atau
          ``(True, "IPv6", None)``.
        * IP tidak valid: ``(False, None, "pesan kesalahan")``.

    Contoh:
        >>> validate_ip("8.8.8.8")
        (True, 'IPv4', None)
        >>> validate_ip("2001:4860:4860::8888")
        (True, 'IPv6', None)
        >>> validate_ip("999.1.1.1")[0]
        False
    """
    if not isinstance(ip, str):
        return False, None, "Alamat IP harus berupa teks."

    candidate = ip.strip()
    if not candidate:
        return False, None, "Alamat IP tidak boleh kosong."
    if any(character.isspace() for character in candidate):
        return False, None, "Alamat IP tidak boleh mengandung spasi."
    if "/" in candidate:
        return False, None, "Masukkan alamat IP saja, bukan notasi CIDR."
    if "%" in candidate:
        return False, None, "Zone identifier IPv6 tidak didukung."

    try:
        address = ipaddress.ip_address(candidate)
    except ValueError:
        return False, None, f"Format alamat IP tidak valid: {candidate}"

    version = "IPv4" if isinstance(address, ipaddress.IPv4Address) else "IPv6"
    return True, version, None


def is_valid_ip(ip: object) -> bool:
    """Kembalikan ``True`` jika ``ip`` adalah alamat IPv4/IPv6 valid."""
    return validate_ip(ip)[0]


def validate_ips(ips: list[object]) -> list[dict[str, object]]:
    """Validasi daftar IP tanpa menghentikan proses pada item yang salah.

    Setiap item hasil berbentuk::

        {"ip": <input>, "is_valid": bool,
         "version": "IPv4" | "IPv6" | None, "error": str | None}
    """
    results: list[dict[str, object]] = []
    for ip in ips:
        is_valid, version, error = validate_ip(ip)
        results.append(
            {
                "ip": ip.strip() if isinstance(ip, str) else ip,
                "is_valid": is_valid,
                "version": version,
                "error": error,
            }
        )
    return results
