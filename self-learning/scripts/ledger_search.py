#!/usr/bin/env python3
"""Cari catatan ledger dengan satu pola regex atau kata.

Pemakaian:
    python scripts/ledger_search.py <pola> [--file LEDGER] [--out BERKAS.md]

Skrip membaca ledger lalu mencari pola regex (tanpa peka baris baru) di `gap`,
`note`, dan `target` tiap catatan, lalu mencetak catatan yang cocok urut tanggal
lalu id dengan format ringkas ledger, beserta ringkasan jumlah catatan.

Dengan --out, laporan yang sama ditulis sebagai berkas Markdown (judul, baris
pencarian dengan pola dan lokasi ledger, satu baris per catatan yang cocok, dan
bagian `## Ringkasan`); direktori induknya dibuat bila belum ada. Keluaran
stdout tetap sama, baik dengan maupun tanpa --out.

Ledger hanya dibaca; tidak ada yang diubah. Pola yang tidak sah (termasuk pola
kosong) dan ledger yang tidak ada digagalkan dengan kode keluar 2, berkas tujuan
yang gagal ditulis kode keluar 1. Hanya stdlib; Python 3.8+.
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

    if args.out:
        text = render_markdown(path, pattern, len(entries), picked)
        if not write_markdown(args.out, text):
            return 1
    return 0


def render_markdown(path, pattern, total, picked):
    """Teks Markdown hasil pencarian ledger, sama dengan laporan stdout."""
    lines = [
        "# Pencarian Ledger",
        "",
        "Cari: %s" % pattern,
        "Ledger: %s" % path,
        "",
    ]
    if not picked:
        lines += ["tidak ada catatan yang cocok", ""]
    for entry in picked:
        lines.append("- " + ledger.summarize(entry))
    if picked:
        lines.append("")
    lines += [
        "## Ringkasan",
        "",
        "catatan: %d | cocok: %d" % (total, len(picked)),
    ]
    return "\n".join(lines) + "\n"


def write_markdown(target, text):
    try:
        parent = os.path.dirname(os.path.abspath(target))
        os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (target, exc), file=sys.stderr)
        return False
    return True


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
    parser.add_argument(
        "--out",
        help="tulis laporan Markdown ke berkas ini (direktori induk dibuat bila belum ada)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_search(args)


if __name__ == "__main__":
    sys.exit(main())
