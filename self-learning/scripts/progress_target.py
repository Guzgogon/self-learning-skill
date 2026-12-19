#!/usr/bin/env python3
"""Riwayat catatan per target Skill dari ledger.jsonl.

Pemakaian:
    python scripts/progress_target.py [--file LEDGER] [--target NAMA]

Untuk setiap target di ledger, urut nama, mencetak:
  - jumlah catatan
  - tanggal terakhir
  - keputusan terakhir
  - sebaran keyakinan: A, B, C, U

Catatan tanpa target dikelompokkan sebagai `(tanpa target)`. Dengan --target,
hanya target itu yang dicetak, atau `belum tercatat` bila target tidak punya
catatan di ledger.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Ledger yang
tidak ada digagalkan dengan kode keluar 2. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import sys

CONFIDENCE = ("A", "B", "C", "U")
WITHOUT_TARGET = "(tanpa target)"
NO_DATE = "(tanpa tanggal)"


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# -------------------------------------------------------------------- membaca


def target_of(entry):
    target = " ".join(str(entry.get("target") or "").split())
    return target or WITHOUT_TARGET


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
    """Urutkan catatan dari yang paling lama, supaya entri terakhir bisa dibaca."""
    return sorted(
        entries,
        key=lambda entry: (
            parsed_date(entry) is None,
            parsed_date(entry) or dt.date.min,
            id_key(entry),
        ),
    )


def build_history(entries):
    """Kembalikan daftar (nama target, catatan urut waktu), urut nama target."""
    groups = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        groups.setdefault(target_of(entry), []).append(entry)
    return [(name, ordered(groups[name])) for name in sorted(groups)]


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


def shown_date(entry):
    parsed = parsed_date(entry)
    if parsed is not None:
        return parsed.isoformat()
    for field in ("date", "verified"):
        value = " ".join(str(entry.get(field) or "").split())
        if value:
            return value
    return NO_DATE


def print_report(name, entries):
    last = entries[-1]
    print("== %s (%d catatan)" % (name, len(entries)))
    print("   tanggal terakhir: %s" % shown_date(last))
    print("   keputusan terakhir: %s" % (last.get("decision") or "?"))
    print(
        "   keyakinan: %s"
        % " | ".join("%s=%d" % pair for pair in tally(entries, "confidence", CONFIDENCE))
    )
    print("")


def cmd_target(args):
    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0

    history = build_history(entries)
    wanted = " ".join((args.target or "").split())
    if wanted:
        match = [items for name, items in history if name == wanted]
        print("== Riwayat target %s (1 target)" % path)
        if match:
            print_report(wanted, match[0])
        else:
            print("   %s  belum tercatat" % wanted)
        print("")
        print("== Ringkasan")
        print(
            "   target: 1 | tercatat: %d | belum tercatat: %d"
            % (1 if match else 0, 0 if match else 1)
        )
        return 0

    print("== Riwayat target %s (%d target)" % (path, len(history)))
    for name, items in history:
        print_report(name, items)
    print("== Ringkasan")
    print(
        "   target: %d | tercatat: %d | belum tercatat: 0"
        % (len(history), len(history))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Riwayat catatan per target Skill dari ledger."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--target", help="hanya cetak riwayat satu target Skill"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_target(args)


if __name__ == "__main__":
    sys.exit(main())
