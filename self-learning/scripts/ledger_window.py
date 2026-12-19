#!/usr/bin/env python3
"""Saring catatan ledger per rentang tanggal.

Pemakaian:
    python scripts/ledger_window.py [--file LEDGER]
                                    [--from YYYY-MM-DD] [--to YYYY-MM-DD]

Mencetak catatan ledger yang tanggalnya di antara --from dan --to (inklusif),
urut tanggal lalu id. Salah satu batas boleh tidak diberi; tanpa keduanya, semua
catatan bertanggal dicetak. Entri tanpa tanggal yang sah tidak masuk rentang
mana pun.

Tiap baris memakai format ringkas ledger: id, tanggal, celah, keputusan, target,
keyakinan. Akhirnya ringkasan: jumlah catatan, sebaran keputusan, dan sebaran
keyakinan.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Tanggal yang
tidak sah (bukan YYYY-MM-DD) dan ledger yang tidak ada digagalkan dengan kode
keluar 2. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

DECISIONS = ("skill", "patch", "memory", "none")
CONFIDENCE = ("A", "B", "C", "U")


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def entry_date(entry):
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


def selected(entries, start, end):
    """Catatan bertanggal di antara start dan end (inklusif), urut tanggal lalu id."""
    picked = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        parsed = entry_date(entry)
        if parsed is None:
            continue
        if start is not None and parsed < start:
            continue
        if end is not None and parsed > end:
            continue
        picked.append((parsed, entry))
    picked.sort(key=lambda pair: (pair[0], id_key(pair[1])))
    return [entry for _parsed, entry in picked]


def tally(entries, field, known):
    """Hitung nilai field; kunci yang dikenal selalu muncul walau nol."""
    counts = {}
    for key in known:
        counts[key] = 0
    for entry in entries:
        value = str(entry.get(field) or "?")
        counts[value] = counts.get(value, 0) + 1
    pairs = [(key, counts.pop(key, 0)) for key in known]
    pairs.extend(sorted(counts.items()))
    return pairs


# -------------------------------------------------------------------- laporan


def parse_bound(value, flag):
    """Kembalikan (tanggal, None) atau (None, pesan galat)."""
    if value is None:
        return None, None
    parsed = ledger.parse_date(value)
    if parsed is None:
        return None, "ERROR tanggal %s tidak sah: %s (pakai YYYY-MM-DD)" % (
            flag,
            value,
        )
    return parsed, None


def window_label(start, end):
    if start is not None and end is not None:
        return "%s s.d. %s" % (start.isoformat(), end.isoformat())
    if start is not None:
        return "sejak %s" % start.isoformat()
    if end is not None:
        return "sampai %s" % end.isoformat()
    return "semua tanggal"


def cmd_window(args):
    start, problem = parse_bound(args.from_date, "--from")
    if problem:
        print(problem, file=sys.stderr)
        return 2
    end, problem = parse_bound(args.to_date, "--to")
    if problem:
        print(problem, file=sys.stderr)
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0

    picked = selected(entries, start, end)
    print(
        "== Catatan ledger %s (%s)" % (path, window_label(start, end))
    )
    if not picked:
        print("   tidak ada catatan di rentang ini")
    for entry in picked:
        print("   " + ledger.summarize(entry))

    print("")
    print("== Ringkasan")
    print("   catatan: %d" % len(picked))
    print(
        "   keputusan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(picked, "decision", DECISIONS))
    )
    print(
        "   keyakinan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(picked, "confidence", CONFIDENCE))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Saring catatan ledger per rentang tanggal."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--from",
        dest="from_date",
        help="batas awal tanggal, format YYYY-MM-DD (inklusif)",
    )
    parser.add_argument(
        "--to",
        dest="to_date",
        help="batas akhir tanggal, format YYYY-MM-DD (inklusif)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_window(args)


if __name__ == "__main__":
    sys.exit(main())
