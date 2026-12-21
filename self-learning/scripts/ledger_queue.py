#!/usr/bin/env python3
"""Cetak antrean catatan ledger yang perlu diverifikasi.

Pemakaian:
    python scripts/ledger_queue.py [--file LEDGER] [--days 90]
        [--limit N] [--out BERKAS.md]

Skrip membaca ledger lalu mencetak antrean catatan yang perlu diverifikasi,
urut paling lama (paling lama diverifikasi dulu; yang belum punya verified di
awal), lengkap dengan id, tanggal, gap, target, dan saran perintah
`ledger.py verify <id>`. Catatan masuk antrean bila confidence-nya `U`, belum
punya `verified`, atau `verified`-nya lebih dari `--days` hari (default 90).

`--limit` membatasi jumlah baris yang ditampilkan (0 = semua). Dengan `--out`,
antrean yang sama ditulis sebagai berkas Markdown (direktori induk dibuat bila
belum ada) tanpa mengubah ledger; tanpa `--out`, antrean dicetak ke stdout.
Hanya membaca ledger; ledger yang tidak ada digagalkan dengan pesan jelas dan
kode keluar 2, berkas tujuan yang gagal ditulis kode keluar 1. Hanya stdlib;
Python 3.8+.
"""

import argparse
import datetime as dt
import importlib.util
import os
import sys


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_sibling("ledger")


# ------------------------------------------------------------------ membaca


def shown(value):
    text = " ".join(str("" if value is None else value).split())
    return text if text else "-"


def shown_id(entry):
    value = entry.get("id")
    return "?" if value is None or str(value).strip() == "" else str(value)


def id_key(entry):
    try:
        return (0, int(entry.get("id")), "")
    except (TypeError, ValueError):
        return (1, 0, str(entry.get("id") or ""))


def verified_date(entry):
    raw = " ".join(str(entry.get("verified") or "").split())
    if not raw:
        return None
    return ledger.parse_date(raw)


def needs_verification(entry, cutoff):
    confidence = str(entry.get("confidence") or "").strip()
    verified = verified_date(entry)
    if confidence == "U":
        return True
    if verified is None:
        return True
    return verified < cutoff


def collect_queue(entries, today, days):
    """Kembalikan catatan yang perlu diverifikasi, urut paling lama."""
    cutoff = today - dt.timedelta(days=days)
    queue = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        if needs_verification(entry, cutoff):
            queue.append((entry, verified_date(entry)))
    queue.sort(
        key=lambda item: (
            (0, dt.date.min, id_key(item[0]))
            if item[1] is None
            else (1, item[1], id_key(item[0]))
        )
    )
    return [entry for entry, _verified in queue]


# -------------------------------------------------------------------- laporan


def entry_line(entry):
    return (
        "   [%s] %s  gap=%s  target=%s  saran: ledger.py verify %s"
        % (
            shown_id(entry),
            shown(entry.get("date")),
            shown(entry.get("gap")),
            shown(entry.get("target")),
            shown_id(entry),
        )
    )


def render_markdown(path, days, queue, shown_items, total):
    lines = [
        "# Antrean Verifikasi Ledger",
        "",
        "Ledger: %s (%d catatan)" % (path, total),
        "Hari: %d" % days,
        "",
    ]
    if not shown_items:
        lines += ["tidak ada catatan yang perlu diverifikasi", ""]
    for entry in shown_items:
        lines.append("- " + entry_line(entry).strip())
    if shown_items:
        lines.append("")
    lines += [
        "## Ringkasan",
        "",
        "antrean: %d | catatan: %d" % (len(queue), total),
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


def cmd_queue(args):
    if args.days < 0:
        print("ERROR --days tidak boleh negatif", file=sys.stderr)
        return 2
    if args.limit < 0:
        print("ERROR --limit tidak boleh negatif", file=sys.stderr)
        return 2

    path = args.file or ledger.default_path()
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    queue = collect_queue(entries, dt.date.today(), args.days)
    shown_items = queue[:args.limit] if args.limit else queue

    if args.out:
        text = render_markdown(
            path, args.days, queue, shown_items, len(entries)
        )
        if not write_markdown(args.out, text):
            return 1
        print(
            "Antrean verifikasi: %s (%d antrean | %d catatan)"
            % (args.out, len(queue), len(entries))
        )
        return 0

    print(
        "== Antrean verifikasi ledger %s (hari %d)" % (path, args.days)
    )
    if not shown_items:
        print("   tidak ada catatan yang perlu diverifikasi")
    for entry in shown_items:
        print(entry_line(entry))
    print("")
    print("== Ringkasan")
    print("   antrean: %d | catatan: %d" % (len(queue), len(entries)))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Cetak antrean catatan ledger yang perlu diverifikasi."
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="batas umur verifikasi, hari (default 90)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="tampilkan N baris pertama (0 = semua)",
    )
    parser.add_argument(
        "--out",
        help="tulis antrean yang sama sebagai berkas Markdown (default: stdout)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_queue(args)


if __name__ == "__main__":
    sys.exit(main())
