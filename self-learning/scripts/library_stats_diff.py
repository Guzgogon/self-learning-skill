#!/usr/bin/env python3
"""Bandingkan statistik dua direktori pustaka Skill berdampingan.

Pemakaian:
    python scripts/library_stats_diff.py <kiri> <kanan>

Statistik tiap sisi dihitung dengan aturan `library_stats.py` (Skill, berkas, dan
baris per bagian, sebaran status, klaim Sumber per keyakinan, rata-rata panjang
deskripsi) lalu ditampilkan berdampingan sebagai `<kiri> <-> <kanan>`. Angka yang
berbeda di kedua sisi ditandai `[beda]`.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Keluar dengan kode
1 bila ada angka yang berbeda, 0 bila kedua sisi sama, 2 bila direktori tidak
sah. Hanya stdlib; Python 3.8+.
"""

import argparse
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


library_stats = load_sibling("library_stats")


# -------------------------------------------------------------------- baris


def marked(left, right):
    """Kembalikan `(teks, beda)` untuk satu baris pembanding kiri dan kanan."""
    text = "%s <-> %s" % (left, right)
    return text, left != right


def status_text(status_counts, labels):
    if not labels:
        return "-"
    return " | ".join("%s %d" % (name, status_counts.get(name, 0)) for name in labels)


def average_text(stats):
    lengths = stats["description_lengths"]
    average = sum(lengths) / len(lengths) if lengths else 0.0
    return "rata-rata %.0f karakter" % average


def confidence_text(stats):
    return " | ".join(
        "%s %d" % (label, stats["confidence"][label])
        for label in library_stats.CONFIDENCE_LABELS
    )


# -------------------------------------------------------------------- laporan


def cmd_diff(args):
    left = args.left
    right = args.right
    for side, path in (("kiri", left), ("kanan", right)):
        if not os.path.isdir(path):
            print(
                "ERROR %s bukan direktori: %s" % (side, path),
                file=sys.stderr,
            )
            return 2

    kiri = library_stats.collect_stats(left)
    kanan = library_stats.collect_stats(right)

    print("== Bandingkan statistik %s <-> %s" % (left, right))
    rows = []

    rows.append(marked(str(kiri["skills"]), str(kanan["skills"])))
    rows.append(marked(
        "%d berkas | %d baris"
        % (sum(kiri["files"].values()), sum(kiri["lines"].values())),
        "%d berkas | %d baris"
        % (sum(kanan["files"].values()), sum(kanan["lines"].values())),
    ))
    for section in library_stats.SECTIONS:
        rows.append(marked(
            "%d berkas | %d baris" % (kiri["files"][section], kiri["lines"][section]),
            "%d berkas | %d baris" % (kanan["files"][section], kanan["lines"][section]),
        ))

    labels = sorted(set(kiri["status"]) | set(kanan["status"]))
    rows.append(marked(
        status_text(kiri["status"], labels),
        status_text(kanan["status"], labels),
    ))
    rows.append(marked(average_text(kiri), average_text(kanan)))
    rows.append(marked(confidence_text(kiri), confidence_text(kanan)))

    names = (
        ["Skill", "berkas", "baris"]
        + list(library_stats.SECTIONS)
        + ["status", "deskripsi", "keyakinan"]
    )
    differences = 0
    for name, (text, differs) in zip(names, rows):
        line = "   %s: %s" % (name, text)
        if differs:
            line += " [beda]"
            differences += 1
        print(line)
    return 1 if differences else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Bandingkan statistik dua direktori pustaka Skill berdampingan."
    )
    parser.add_argument("left", help="direktori pustaka kiri: berisi <nama>/SKILL.md")
    parser.add_argument("right", help="direktori pustaka kanan: berisi <nama>/SKILL.md")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_diff(args)


if __name__ == "__main__":
    sys.exit(main())
