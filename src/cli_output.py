"""Output CLI dan ekspor hasil pencarian informasi IP.

Fungsi utama:

* :func:`render_ip_table` — tabel teks yang mudah dibaca di terminal.
* :func:`export_results` — ekspor hasil batch ke JSON atau CSV (PB-05).

Format hasil mengikuti kontrak ``src.api_client``: setiap item adalah
dict dengan key ``ip``, ``version``, ``country``, ``city``, ``org``,
``isp``, ``source_api``, ``status``, dan ``message``. Key yang hilang
diperlakukan sebagai ``"Unknown"`` agar satu item yang tidak lengkap
tidak membuat seluruh output gagal.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable, Mapping

RESULT_FIELDS = [
    "ip",
    "version",
    "country",
    "city",
    "org",
    "isp",
    "source_api",
    "status",
    "message",
]

_TABLE_COLUMNS = [
    ("ip", "IP"),
    ("version", "Version"),
    ("country", "Country"),
    ("city", "City"),
    ("org", "Organization"),
    ("status", "Status"),
]


def _cell(result: Mapping[str, object], key: str) -> str:
    value = result.get(key)
    if value is None or value == "":
        return "Unknown"
    return str(value).replace("\r", " ").replace("\n", " ")


def render_ip_table(results: Iterable[Mapping[str, object]]) -> str:
    """Render hasil pencarian IP sebagai tabel teks.

    Args:
        results: Iterable berisi dict hasil, misalnya keluaran
            ``fetch_batch_ip_info``.

    Returns:
        String multi-baris. Jika tidak ada hasil, dikembalikan pesan
        singkat yang tetap aman ditampilkan di CLI.
    """
    rows = list(results)
    if not rows:
        return "Tidak ada hasil untuk ditampilkan."

    widths = []
    for key, header in _TABLE_COLUMNS:
        widths.append(max(len(header), *(len(_cell(row, key)) for row in rows)))

    def format_row(values: list[str]) -> str:
        return " | ".join(
            value.ljust(width) for value, width in zip(values, widths)
        ).rstrip()

    lines = [
        format_row([header for _, header in _TABLE_COLUMNS]),
        "-+-" .join("-" * width for width in widths),
    ]
    for row in rows:
        lines.append(format_row([_cell(row, key) for key, _ in _TABLE_COLUMNS]))

    # Item gagal tetap terlihat alasannya, tanpa merusak bentuk tabel.
    for row in rows:
        if _cell(row, "status").lower() == "error":
            message = row.get("message")
            if message:
                lines.append(f"Error {_cell(row, 'ip')}: {message}")

    return '\n'.join(lines)


def print_ip_table(results: Iterable[Mapping[str, object]]) -> None:
    """Cetak :func:`render_ip_table` ke terminal."""
    print(render_ip_table(results))


def export_results(
    results: Iterable[Mapping[str, object]],
    output_path: str | Path,
    output_format: str | None = None,
) -> Path:
    """Ekspor hasil batch ke berkas JSON atau CSV (PB-05).

    Args:
        results: Iterable berisi dict hasil pencarian IP.
        output_path: Lokasi berkas tujuan. Folder induk dibuat otomatis.
        output_format: ``"json"`` atau ``"csv"``. Jika ``None``, format
            ditentukan dari ekstensi ``output_path`` (``.json``/``.csv``).

    Returns:
        :class:`pathlib.Path` berkas yang ditulis.

    Raises:
        ValueError: Jika format tidak didukung atau tidak dapat
            ditentukan dari ekstensi berkas.
    """
    path = Path(output_path)
    fmt = (output_format or path.suffix.lstrip(".")).lower()
    if fmt not in {"json", "csv"}:
        raise ValueError(
            "Format ekspor harus 'json' atau 'csv' "
            f"(diterima: {fmt or 'tidak diketahui'})."
        )

    rows = [
        {field: row.get(field, "Unknown") for field in RESULT_FIELDS}
        for row in results
    ]

    path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        path.write_text(
            json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    else:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    return path
