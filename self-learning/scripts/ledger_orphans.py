#!/usr/bin/env python3
"""Temukan target di ledger yang tidak punya direktori Skill di pustaka.

Pemakaian:
    python scripts/ledger_orphans.py <dir-pustaka> [--file LEDGER]

Skrip membaca ledger dan satu direktori pustaka Skill, lalu mencetak target di
ledger yang tidak punya direktori Skill berisi `SKILL.md` di pustaka itu, urut
nama, beserta jumlah catatan dan tanggal terakhirnya.

Target berpola kunci memori (memuat titik dua, mis. `env:python` atau
`project:toolchain`) bukan nama Skill: dilewati dan dilaporkan terpisah.

Skrip hanya membaca; tidak ada berkas yang ditulis atau diubah. Ledger atau
direktori pustaka yang tidak ada digagalkan dengan kode keluar 2. Hanya stdlib;
Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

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


def library_skills(library):
    """Nama direktori Skill di pustaka (berisi SKILL.md)."""
    names = set()
    for name in os.listdir(library):
        skill_dir = os.path.join(library, name)
        if os.path.isdir(skill_dir) and os.path.isfile(
            os.path.join(skill_dir, "SKILL.md")
        ):
            names.add(name)
    return names


def target_groups(entries):
    """Kelompokkan entri ledger per target; entri tanpa target dilewati."""
    groups = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        target = " ".join(str(entry.get("target") or "").split())
        if not target:
            continue
        groups.setdefault(target, []).append(entry)
    return groups


def is_memory_key(target):
    """Kunci memori berpola `namespace:nama` (memuat titik dua), bukan nama Skill."""
    return ":" in target


def latest_date(entries):
    """Tanggal ISO terbaru dari `date`, lalu `verified`; None bila tidak ada."""
    latest = None
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        parsed = ledger.parse_date(entry.get("date"))
        if parsed is None:
            parsed = ledger.parse_date(entry.get("verified"))
        if parsed is None:
            continue
        if latest is None or parsed >= latest:
            latest = parsed
    return latest


# -------------------------------------------------------------------- laporan


def cmd_orphans(args):
    path = args.file or ledger.default_path()
    library = args.library
    if not os.path.exists(library):
        print(
            "ERROR direktori pustaka tidak ada: %s" % library, file=sys.stderr
        )
        return 2
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2
    if not os.path.isfile(path):
        print("ERROR ledger tidak ditemukan: %s" % path, file=sys.stderr)
        return 2

    entries = ledger.read_entries(path)
    groups = target_groups(entries)
    skills = library_skills(library)

    orphans = []
    memory_keys = []
    present = 0
    for target in sorted(groups):
        items = groups[target]
        if is_memory_key(target):
            memory_keys.append((target, items))
        elif target in skills:
            present += 1
        else:
            orphans.append((target, items))

    print("== Target tanpa Skill %s (%d target)" % (library, len(orphans)))
    if not orphans:
        print("   tidak ada target tanpa Skill di ledger")
    for target, items in orphans:
        latest = latest_date(items)
        print(
            "   %s  %d catatan  tanggal terakhir: %s"
            % (
                target,
                len(items),
                latest.isoformat() if latest is not None else NO_DATE,
            )
        )

    if memory_keys:
        print("")
        print("== Kunci memori (dilewati, %d)" % len(memory_keys))
        for target, items in memory_keys:
            print("   %s  %d catatan" % (target, len(items)))

    print("")
    print("== Ringkasan")
    print(
        "   target: %d | di pustaka: %d | tanpa Skill: %d | kunci memori: %d"
        % (len(groups), present, len(orphans), len(memory_keys))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Temukan target di ledger yang tidak punya direktori Skill di pustaka."
    )
    parser.add_argument(
        "library", help="direktori pustaka yang berisi <nama>/SKILL.md"
    )
    parser.add_argument(
        "--file", help="lokasi ledger (default: .learning/ledger.jsonl)"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_orphans(args)


if __name__ == "__main__":
    sys.exit(main())
