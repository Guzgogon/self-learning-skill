#!/usr/bin/env python3
"""Tulis catatan rilis Markdown dari perbandingan dua arsip atau pustaka.

Pemakaian:
    python scripts/release_notes.py <kiri> <kanan> [--out rilis.md]

`<kiri>` adalah versi lama dan `<kanan>` versi baru; masing-masing boleh arsip
zip hasil `library_pack.py` atau direktori pustaka Skill. Catatan rilis Markdown
yang dihasilkan memuat, dikelompokkan per Skill:
  - Skill baru (hanya ada di kanan)
  - Skill dihapus (hanya ada di kiri)
  - deskripsi berubah (sebelum dan sesudah)
  - berkas berubah (ditambah, dihapus, berubah isinya)

Tanpa --out, catatan rilis dicetak ke stdout. Skrip hanya membaca; arsip dan
pustaka tidak diubah. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

TRIM_DESCRIPTION = 120


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


library_diff = load_sibling("library_diff")


def trim(text):
    text = " ".join((text or "").split())
    if len(text) <= TRIM_DESCRIPTION:
        return text
    return text[: TRIM_DESCRIPTION - 3] + "..."


# -------------------------------------------------------------------- catatan


def render_notes(left_label, right_label, right, only_left, only_right,
                 description_diffs, file_diffs):
    lines = [
        "# Catatan Rilis",
        "",
        "Perbandingan: %s -> %s" % (left_label, right_label),
        "",
    ]

    lines += ["## Skill baru", ""]
    if only_right:
        for prefix in only_right:
            description = trim(right[prefix]["description"])
            entry = "- `%s`" % prefix
            if description:
                entry += " — %s" % description
            lines.append(entry)
    else:
        lines.append("- tidak ada")
    lines.append("")

    lines += ["## Skill dihapus", ""]
    if only_left:
        for prefix in only_left:
            lines.append("- `%s`" % prefix)
    else:
        lines.append("- tidak ada")
    lines.append("")

    lines += ["## Deskripsi berubah", ""]
    if description_diffs:
        for prefix, left_desc, right_desc in description_diffs:
            lines += [
                "### `%s`" % prefix,
                "",
                "- Sebelum: %s" % (trim(left_desc) or "-"),
                "- Sesudah: %s" % (trim(right_desc) or "-"),
                "",
            ]
    else:
        lines += ["- tidak ada", ""]

    lines += ["## Berkas berubah", ""]
    if file_diffs:
        for prefix, added, removed, changed in file_diffs:
            lines += ["### `%s`" % prefix, ""]
            for label, paths in (
                ("ditambah", added), ("dihapus", removed), ("berubah", changed),
            ):
                if paths:
                    lines.append(
                        "- %s: %s" % (label, ", ".join("`%s`" % path for path in paths))
                    )
            lines.append("")
    else:
        lines += ["- tidak ada", ""]

    return "\n".join(lines).rstrip("\n") + "\n"


def cmd_notes(args):
    left, error = library_diff.load_side(args.left)
    if error:
        print("ERROR kiri: %s" % error, file=sys.stderr)
        return 2
    right, error = library_diff.load_side(args.right)
    if error:
        print("ERROR kanan: %s" % error, file=sys.stderr)
        return 2

    only_left, only_right, description_diffs, file_diffs = library_diff.compare(
        left, right
    )
    text = render_notes(
        args.left, args.right, right, only_left, only_right, description_diffs, file_diffs
    )

    if not args.out:
        sys.stdout.write(text)
        return 0

    try:
        parent = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(parent, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (args.out, exc), file=sys.stderr)
        return 1
    print(
        "Catatan rilis: %s (%d Skill baru | %d dihapus | %d deskripsi | %d berkas)"
        % (
            args.out,
            len(only_right),
            len(only_left),
            len(description_diffs),
            len(file_diffs),
        )
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Tulis catatan rilis Markdown dari perbandingan dua arsip atau pustaka."
    )
    parser.add_argument("left", help="sisi kiri (versi lama): arsip zip atau direktori pustaka")
    parser.add_argument("right", help="sisi kanan (versi baru): arsip zip atau direktori pustaka")
    parser.add_argument("--out", help="berkas Markdown tujuan (default: stdout)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_notes(args)


if __name__ == "__main__":
    sys.exit(main())
