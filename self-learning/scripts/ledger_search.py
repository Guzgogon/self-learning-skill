#!/usr/bin/env python3
"""Cari catatan ledger dengan satu pola regex atau kata.

Pemakaian:
    python scripts/ledger_search.py <pola> [--file LEDGER]

Skrip membaca ledger lalu mencari pola regex (tanpa peka baris baru) di `gap`,
`note`, dan `target` tiap catatan, lalu mencetak catatan yang cocok urut tanggal
lalu id dengan format ringkas ledger, beserta ringkasan jumlah catatan.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Pola yang tidak
sah (termasuk pola kosong) dan ledger yang tidak ada digagalkan dengan kode
keluar 2. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import re
import sys


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- mencari


def parsed_date(entry):
    """Tanggal ISO entri dari `date`, lalu `verified`; None bila tidak sah."""
    for field in ("date", "verified"):
        parsed = ledger.parse_date(entry.get(field))
        if parsed is not None:
            return parsed
    return None


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


def ordered(entries):
    """Urutkan catatan: bertanggal urut tanggal lalu id, tanpa tanggal di akhir."""
    return sorted(
        entries,
        key=lambda entry: (
            parsed_date(entry) is None,
            parsed_date(entry) or dt.date.min,
            id_key(entry),
        ),
    )


def searchable(entry):
    """Teks yang dicari: gabungan `gap`, `note`, dan `target`."""
    return "\n".join(
        str(entry.get(field) or "") for field in ("gap", "note", "target")
    )


def matching(entries, regex):
    """Catatan yang pola regex-nya cocok di gap, note, atau target, urut tanggal lalu id."""
    picked = [
        entry
        for entry in entries
        if isinstance(entry, dict) and regex.search(searchable(entry))
    ]
    return ordered(picked)


# -------------------------------------------------------------------- laporan


def cmd_search(args):
    pattern = args.pattern
    if not pattern:
        print("ERROR pola tidak boleh kosong", file=sys.stderr)
        return 2
    try:
        regex = re.compile(pattern)
    except re.error as exc:
        print(
            "ERROR pola tidak sah: %s (%s)" % (pattern, exc),
            file=sys.stderr,
        )
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0

    picked = matching(entries, regex)
    print(
        "== Cari catatan ledger %s (%s) (%d cocok)"
        % (path, pattern, len(picked))
    )
    if not picked:
        print("   tidak ada catatan yang cocok")
    for entry in picked:
        print("   " + ledger.summarize(entry))

    print("")
    print("== Ringkasan")
    print("   catatan: %d | cocok: %d" % (len(entries), len(picked)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cari catatan ledger dengan satu pola regex atau kata."
    )
    parser.add_argument(
        "pattern",
        help="pola regex yang dicari di gap, note, dan target tiap catatan",
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_search(args)


if __name__ == "__main__":
    sys.exit(main())
