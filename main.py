"""CLI untuk mencari informasi alamat IP."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from src.api_client import fetch_batch_ip_info
from src.cli_output import export_results, render_ip_table
from src.validator import validate_ip


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Cari informasi satu atau beberapa alamat IP publik."
    )
    parser.add_argument(
        "ips",
        nargs="+",
        metavar="IP",
        help="alamat IP yang akan dicari",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="timeout request API dalam detik (default: 5)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="path file hasil ekspor (.json atau .csv)",
    )
    parser.add_argument(
        "--format",
        choices=("json", "csv"),
        help="format ekspor; jika kosong, ditentukan dari ekstensi --output",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.timeout <= 0:
        parser.error("--timeout harus lebih besar dari 0")
    if args.format and not args.output:
        parser.error("--format hanya dapat digunakan bersama --output")

    valid_ips: list[str] = []
    invalid_results: list[dict] = []

    for ip in args.ips:
        is_valid, _version, error_message = validate_ip(ip)
        if is_valid:
            valid_ips.append(ip)
        else:
            invalid_results.append(
                {
                    "ip": ip,
                    "version": "Unknown",
                    "country": "Unknown",
                    "city": "Unknown",
                    "org": "Unknown",
                    "isp": "Unknown",
                    "source_api": "Unknown",
                    "status": "error",
                    "message": error_message or "Alamat IP tidak valid.",
                }
            )

    results = fetch_batch_ip_info(valid_ips, timeout=args.timeout)
    results.extend(invalid_results)

    print(render_ip_table(results))

    if args.output:
        try:
            output_path = export_results(results, args.output, args.format)
        except (OSError, ValueError) as exc:
            print(f"Gagal mengekspor hasil: {exc}", file=sys.stderr)
            return 2
        print(f"\nHasil diekspor ke: {output_path}")

    return 0 if all(result.get("status") == "ok" for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
