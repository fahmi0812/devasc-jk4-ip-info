"""
Modul API Client untuk mengambil informasi IP address menggunakan ipapi.co atau penyedia serupa.
Memuat custom exceptions, deteksi versi IP (IPv4/IPv6), dan batch processing.
"""

import os
import ipaddress
import requests


class APITimeoutError(Exception):
    """Exception yang dilempar ketika permintaan ke API mengalami timeout."""
    pass


class APIResponseError(Exception):
    """Exception yang dilempar ketika respons API tidak valid, error HTTP, atau format salah."""
    pass


class UnsupportedIPVersionError(Exception):
    """Exception yang dilempar ketika versi IP tidak didukung oleh endpoint tertentu."""
    pass


def _detect_ip_version(ip: str) -> str:
    """
    Mendeteksi apakah string IP merupakan IPv4 atau IPv6 menggunakan modul ipaddress.
    
    Args:
        ip (str): Alamat IP yang akan dicek.
        
    Returns:
        str: "IPv4" atau "IPv6".
        
    Raises:
        ValueError: Jika format IP tidak valid.
    """
    obj = ipaddress.ip_address(ip)
    if isinstance(obj, ipaddress.IPv4Address):
        return "IPv4"
    elif isinstance(obj, ipaddress.IPv6Address):
        return "IPv6"
    else:
        raise ValueError(f"Format IP tidak dikenal: {ip}")


def fetch_ip_info(ip: str, timeout: int = 5) -> dict:
    """
    Mengambil informasi detail mengenai suatu alamat IP dari layanan eksternal (ipapi.co).
    
    Args:
        ip (str): Alamat IP (IPv4 atau IPv6) yang ingin dicari.
        timeout (int): Batas waktu maksimal (detik) untuk permintaan HTTP.
        
    Returns:
        dict: Kamus berisi informasi standar dengan key:
              ip, version, country, city, org, isp, source_api, status, message.
              
    Raises:
        APITimeoutError: Jika request mengalami timeout.
        UnsupportedIPVersionError: Jika API menolak/tidak mendukung versi IP tersebut.
        APIResponseError: Jika terjadi error HTTP, JSON tidak valid, atau error dari API.
    """
    # Deteksi versi IP terlebih dahulu untuk validasi dasar
    try:
        version_str = _detect_ip_version(ip)
    except ValueError as e:
        raise APIResponseError(f"Format IP tidak valid: {e}")

    base_url = os.environ.get("IP_API_BASE_URL", "https://ipapi.co")
    api_key = os.environ.get("IP_API_KEY", "")
    
    # Format URL endpoint standar ipapi.co: {base_url}/{ip}/json/
    url = f"{base_url.rstrip('/')}/{ip}/json/"
    
    headers = {
        "User-Agent": "DEVAsc-JK4-IP-Info/1.0"
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        response = requests.get(url, timeout=timeout, headers=headers)
    except requests.exceptions.Timeout as err:
        raise APITimeoutError(f"Koneksi ke API mengalami timeout setelah {timeout} detik untuk IP {ip}") from err
    except requests.exceptions.RequestException as err:
        raise APIResponseError(f"Kesalahan jaringan saat menghubungi API: {err}") from err

    # Periksa status HTTP
    if response.status_code == 429:
        raise APIResponseError(f"Terlalu banyak permintaan (Rate Limit 429) untuk IP {ip}")
    elif response.status_code >= 400:
        if response.status_code == 404 or "not supported" in response.text.lower():
            raise UnsupportedIPVersionError(f"Versi IP atau alamat tidak didukung oleh API (HTTP {response.status_code})")
        raise APIResponseError(f"API mengembalikan error HTTP status {response.status_code}")

    # Parse JSON
    try:
        data = response.json()
    except ValueError as err:
        raise APIResponseError(f"Respons API bukan format JSON yang valid untuk IP {ip}") from err

    # Periksa apakah payload JSON mengandung indikator error dari ipapi.co
    if isinstance(data, dict):
        if data.get("error") is True:
            reason = data.get("reason", "Unknown API error")
            if "version" in reason.lower() or "not supported" in reason.lower():
                raise UnsupportedIPVersionError(f"API menolak versi IP: {reason}")
            raise APIResponseError(f"API melaporkan error: {reason}")
        if "reserved" in str(data.get("message", "")).lower():
            # Terkadang ipapi.co mengembalikan pesan khusus
            pass

    # Ekstraksi field standar dengan fallback yang aman
    country = data.get("country_name") or data.get("country") or "Unknown"
    city = data.get("city") or "Unknown"
    org = data.get("org") or "Unknown"
    isp = data.get("isp") or org

    return {
        "ip": data.get("ip", ip),
        "version": version_str,
        "country": country,
        "city": city,
        "org": org,
        "isp": isp,
        "source_api": base_url,
        "status": "ok",
        "message": "Berhasil mengambil informasi IP"
    }


def fetch_batch_ip_info(ips: list[str], timeout: int = 5) -> list[dict]:
    """
    Memproses daftar alamat IP secara batch satu per satu menggunakan fetch_ip_info.
    Jika salah satu IP gagal, item tersebut dikembalikan dengan status 'error'
    tanpa membuat seluruh batch mengalami crash (PB-05).
    
    Args:
        ips (list[str]): Daftar alamat IP.
        timeout (int): Batas waktu per request.
        
    Returns:
        list[dict]: Daftar hasil untuk tiap IP (status 'ok' atau 'error').
    """
    results = []
    for ip in ips:
        ip_stripped = ip.strip()
        if not ip_stripped:
            continue
        try:
            info = fetch_ip_info(ip_stripped, timeout=timeout)
            results.append(info)
        except (APITimeoutError, APIResponseError, UnsupportedIPVersionError, ValueError) as exc:
            # Tentukan versi jika memungkinkan, jika tidak default ke Unknown/IPv4
            try:
                v = _detect_ip_version(ip_stripped)
            except Exception:
                v = "Unknown"
            
            error_item = {
                "ip": ip_stripped,
                "version": v,
                "country": "Unknown",
                "city": "Unknown",
                "org": "Unknown",
                "isp": "Unknown",
                "source_api": os.environ.get("IP_API_BASE_URL", "https://ipapi.co"),
                "status": "error",
                "message": str(exc)
            }
            results.append(error_item)
    return results
