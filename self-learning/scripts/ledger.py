#!/usr/bin/env python3
"""Ledger belajar: catat, tinjau, verifikasi ulang, dan audit riwayat belajar.

Berkas default: .learning/ledger.jsonl (satu JSON per baris; add menambah, verify memperbarui baris dengan id sama).

Pemakaian:
    python scripts/ledger.py add --gap "cara X untuk Y" --decision skill \\
        --target nama-skill --source https://... --confidence B
    python scripts/ledger.py list [--target nama-skill] [--limit 20]
    python scripts/ledger.py verify <id> [--confidence A] [--note "dicek ulang"]
    python scripts/ledger.py audit [--skills-dir DIR] [--max-age 90]
    python scripts/ledger.py stats

Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import json
import os
import sys

LEDGER_VERSION = 1
DECISIONS = ("skill", "patch", "memory", "none")
CONFIDENCE = ("A", "B", "C", "U")


def today():
    return dt.date.today().isoformat()


def parse_date(value):
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def default_path():
    return os.path.join(os.getcwd(), ".learning", "ledger.jsonl")


def read_entries(path):
    """Baca seluruh entri; lewati baris rusak dengan peringatan ke stderr."""
    entries = []
    if not os.path.isfile(path):
        return entries
    try:
        with open(path, encoding="utf-8") as fh:
            for number, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    print(
                        "WARNING baris %d rusak di %s, dilewati" % (number, path),
                        file=sys.stderr,
                    )
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
    return entries


def append_entry(path, entry):
    try:
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (path, exc), file=sys.stderr)
        return False
    return True


def write_entries(path, entries):
    """Tulis ulang seluruh ledger lewat berkas sementara, agar satu id tetap satu baris."""
    tmp = path + ".tmp"
    try:
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (path, exc), file=sys.stderr)
        return False
    return True


def next_id(entries):
    highest = 0
    for entry in entries:
        try:
            highest = max(highest, int(entry.get("id", 0)))
        except (TypeError, ValueError):
            continue
    return highest + 1


def summarize(entry):
    return "[%s] %s  gap=%s  decision=%s  target=%s  confidence=%s" % (
        entry.get("id", "?"),
        entry.get("date", "?"),
        entry.get("gap", "-"),
        entry.get("decision", "-"),
        entry.get("target") or "-",
        entry.get("confidence", "U"),
    )


def cmd_add(args):
    path = args.file or default_path()
    entries = read_entries(path)

    if args.confidence in ("A", "B") and not args.source:
        print(
            "ERROR keyakinan %s butuh --source (sumber primer atau probe yang dijalankan)"
            % args.confidence,
            file=sys.stderr,
        )
        return 2
    if args.decision in ("skill", "patch", "memory") and not args.target:
        print("ERROR keputusan '%s' butuh --target" % args.decision, file=sys.stderr)
        return 2

    entry = {
        "v": LEDGER_VERSION,
        "id": next_id(entries),
        "date": args.date or today(),
        "gap": " ".join(args.gap.split()),
        "decision": args.decision,
        "target": args.target or "",
        "sources": args.source or [],
        "confidence": args.confidence,
        "note": " ".join(args.note.split()) if args.note else "",
        "verified": args.date or today(),
    }
    if not append_entry(path, entry):
        return 1
    print("Tercatat: %s" % summarize(entry))
    return 0


def cmd_list(args):
    path = args.file or default_path()
    entries = read_entries(path)
    if args.target:
        entries = [e for e in entries if e.get("target") == args.target]
    if args.confidence:
        entries = [e for e in entries if e.get("confidence") == args.confidence]
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0
    shown = entries[-args.limit:] if args.limit else entries
    for entry in shown:
        print(summarize(entry))
        for source in entry.get("sources", []):
            print("      sumber: %s" % source)
        if entry.get("note"):
            print("      catatan: %s" % entry["note"])
    print("")
    print("%d dari %d catatan" % (len(shown), len(entries)))
    return 0


def cmd_verify(args):
    path = args.file or default_path()
    entries = read_entries(path)
    match = None
    for entry in entries:
        if str(entry.get("id")) == str(args.id):
            match = entry
            break
    if match is None:
        print("ERROR id %s tidak ditemukan di %s" % (args.id, path), file=sys.stderr)
        return 2

    updated = dict(match)
    updated["confidence"] = args.confidence or match.get("confidence", "U")
    updated["verified"] = args.date or today()
    updated["note"] = " ".join(args.note.split()) if args.note else match.get("note", "")
    updated["revisions"] = match.get("revisions", 0) + 1
    if args.source:
        updated["sources"] = list(dict.fromkeys(list(match.get("sources", [])) + args.source))

    replaced = [updated if e is match else e for e in entries]
    if not write_entries(path, replaced):
        return 1
    print("Diperbarui: %s" % summarize(updated))
    return 0


def cmd_audit(args):
    path = args.file or default_path()
    entries = read_entries(path)
    problems = 0

    print("== Verifikasi kedaluwarsa (lebih dari %d hari)" % args.max_age)
    cutoff = dt.date.today() - dt.timedelta(days=args.max_age)
    stale = []
    for entry in entries:
        checked = parse_date(entry.get("verified"))
        if checked is None or checked < cutoff:
            stale.append(entry)
    if stale:
        problems += len(stale)
        for entry in stale:
            print("   " + summarize(entry))
    else:
        print("   tidak ada")

    print("")
    print("== Catatan tanpa sumber")
    unsourced = [e for e in entries if not e.get("sources")]
    problems += len(unsourced)
    for entry in unsourced:
        print("   " + summarize(entry))
    if not unsourced:
        print("   tidak ada")

    print("")
    print("== Keyakinan U (belum terbukti)")
    unproven = [e for e in entries if e.get("confidence") == "U"]
    problems += len(unproven)
    for entry in unproven:
        print("   " + summarize(entry))
    if not unproven:
        print("   tidak ada")

    print("")
    print("== Pustaka Skill")
    if not args.skills_dir:
        print("   dilewati (tidak ada --skills-dir)")
    elif not os.path.isdir(args.skills_dir):
        print("   ERROR direktori tidak ditemukan: %s" % args.skills_dir)
        problems += 1
    else:
        names = sorted(
            d for d in os.listdir(args.skills_dir)
            if os.path.isfile(os.path.join(args.skills_dir, d, "SKILL.md"))
        )
        covered = {e.get("target") for e in entries if e.get("decision") in ("skill", "patch")}
        uncovered = [n for n in names if n not in covered]
        if uncovered:
            print("   Skill tanpa catatan sumber di ledger: %s" % ", ".join(uncovered))
            problems += len(uncovered)
        else:
            print("   semua Skill punya catatan")
        without_evals = [
            n for n in names
            if not os.path.isdir(os.path.join(args.skills_dir, n, "evals"))
        ]
        if without_evals:
            print("   Skill tanpa evals/: %s" % ", ".join(without_evals))
            problems += len(without_evals)
        print("   total Skill: %d" % len(names))

    print("")
    print("== Ringkasan")
    print("   catatan: %d | temuan audit: %d" % (len(entries), problems))
    return 0


def cmd_stats(args):
    path = args.file or default_path()
    entries = read_entries(path)
    if not entries:
        print("Belum ada catatan di %s" % path)
        return 0
    by_decision = {}
    by_confidence = {}
    by_month = {}
    for entry in entries:
        by_decision[entry.get("decision", "?")] = by_decision.get(entry.get("decision", "?"), 0) + 1
        by_confidence[entry.get("confidence", "U")] = by_confidence.get(entry.get("confidence", "U"), 0) + 1
        month = str(entry.get("date", ""))[:7]
        by_month[month] = by_month.get(month, 0) + 1

    print("Total catatan: %d" % len(entries))
    print("Per keputusan : " + ", ".join("%s=%d" % kv for kv in sorted(by_decision.items())))
    print("Per keyakinan : " + ", ".join("%s=%d" % kv for kv in sorted(by_confidence.items())))
    print("Per bulan     : " + ", ".join("%s=%d" % kv for kv in sorted(by_month.items())))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Ledger belajar untuk skill self-learning.")
    parser.add_argument("--file", help="lokasi ledger (default: .learning/ledger.jsonl)")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="catat satu pelajaran")
    p_add.add_argument("--gap", required=True, help="celah yang dipelajari, satu kalimat")
    p_add.add_argument("--decision", required=True, choices=DECISIONS)
    p_add.add_argument("--target", help="nama Skill atau kunci memori")
    p_add.add_argument("--source", action="append", help="URL/sumber atau perintah probe (boleh lebih dari satu)")
    p_add.add_argument("--confidence", default="U", choices=CONFIDENCE)
    p_add.add_argument("--note", help="catatan singkat")
    p_add.add_argument("--date", help="tanggal ISO (default: hari ini)")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="lihat catatan")
    p_list.add_argument("--target", help="filter berdasarkan target")
    p_list.add_argument("--confidence", choices=CONFIDENCE, help="filter berdasarkan keyakinan")
    p_list.add_argument("--limit", type=int, default=20, help="tampilkan N catatan terakhir (0 = semua)")
    p_list.set_defaults(func=cmd_list)

    p_verify = sub.add_parser("verify", help="verifikasi ulang sebuah catatan")
    p_verify.add_argument("id", help="id catatan")
    p_verify.add_argument("--confidence", choices=CONFIDENCE, help="keyakinan baru")
    p_verify.add_argument("--source", action="append", help="sumber atau probe baru")
    p_verify.add_argument("--note", help="catatan hasil verifikasi")
    p_verify.add_argument("--date", help="tanggal verifikasi ISO")
    p_verify.set_defaults(func=cmd_verify)

    p_audit = sub.add_parser("audit", help="cari yang perlu diperbaiki")
    p_audit.add_argument("--skills-dir", help="direktori pustaka Skill untuk diperiksa")
    p_audit.add_argument("--max-age", type=int, default=90, help="umur maksimum verifikasi, hari")
    p_audit.set_defaults(func=cmd_audit)

    p_stats = sub.add_parser("stats", help="ringkasan statistik")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
