#!/usr/bin/env python3
"""Memori jangka panjang: simpan fakta, bukan prosedur.

Mengimplementasikan skema record di reference/memory.md. Penyimpanan default satu
berkas JSONL; satu record = satu baris, satu id = satu baris.

Pemakaian:
    python scripts/memory.py remember --id env-python --statement "..." --subject env:python \\
        --confidence A --source "python -V" --ttl 90
    python scripts/memory.py recall [--query TEKS] [--subject SUBJECT] [--include-stale]
    python scripts/memory.py supersede <id-lama> --id <id-baru> --statement "..." --confidence A
    python scripts/memory.py retract <id> --note "alasannya"
    python scripts/memory.py export [--out memory-export.jsonl]
    python scripts/memory.py list [--subject SUBJECT] [--limit 20]
    python scripts/memory.py audit [--max-age 90]

Keluar dengan kode 1 bila perintahnya gagal, dan `audit` keluar 1 bila menemukan
masalah. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

MEMORY_VERSION = 1
CONFIDENCE = ("A", "B", "C", "U")
STATUSES = ("active", "disputed", "retracted")

# Yang diurutkan dari paling kuat ke paling lemah; dipakai memutuskan siapa
# menggantikan siapa saat dua record tentang subject yang sama bertentangan.
CONFIDENCE_RANK = {"A": 3, "B": 2, "C": 1, "U": 0}

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._:-]*$")
MAX_ID = 120

# Bidang yang ikut diekspor sebagai metadata vector store (lihat reference/memory.md).
VECTOR_METADATA = ("id", "kind", "subject", "confidence", "verified", "ttl_days", "status", "tags")


def today():
    return dt.date.today().isoformat()


def parse_date(value):
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def default_path():
    return os.path.join(os.getcwd(), ".learning", "memory.jsonl")


def slugify(raw):
    slug = re.sub(r"[^a-z0-9._:-]+", "-", (raw or "").strip().lower())
    return slug.strip("-")


# ---------------------------------------------------------------- penyimpanan


def read_records(path):
    """Baca semua record; baris rusak dilewati dengan peringatan. Satu id dipakai sekali."""
    records = []
    index = {}
    if not os.path.isfile(path):
        return records, index
    try:
        with open(path, encoding="utf-8") as fh:
            for number, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    print("WARNING baris %d rusak di %s, dilewati" % (number, path), file=sys.stderr)
                    continue
                if not isinstance(record, dict) or not record.get("id"):
                    print("WARNING baris %d tanpa id di %s, dilewati" % (number, path), file=sys.stderr)
                    continue
                records.append(record)
                index[record["id"]] = len(records) - 1
    except OSError as exc:
        print("ERROR tidak bisa membaca %s: %s" % (path, exc), file=sys.stderr)
    return records, index


def write_records(path, records):
    """Tulis ulang seluruh berkas lewat berkas sementara, agar satu id tetap satu baris."""
    tmp = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as fh:
            for record in records:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
    except OSError as exc:
        print("ERROR gagal menulis %s: %s" % (path, exc), file=sys.stderr)
        return False
    return True


# ------------------------------------------------------------------ kualitas


def is_fresh(record, reference=None, max_age=None):
    """Fakta masih berlaku: `verified + ttl_days` belum lewat.

    `ttl_days` null berarti tidak kedaluwarsa. `max_age` memperketat umur untuk
    satu pemakaian tanpa mengubah TTL yang tersimpan.
    """
    reference = reference or dt.date.today()
    checked = parse_date(record.get("verified"))
    if checked is None:
        return False
    limits = []
    ttl = record.get("ttl_days")
    if ttl is not None:
        try:
            limits.append(int(ttl))
        except (TypeError, ValueError):
            return False
    if max_age is not None:
        limits.append(int(max_age))
    if not limits:
        return True
    return checked + dt.timedelta(days=min(limits)) >= reference


def usable(record, reference=None, max_age=None):
    """Boleh dipakai untuk bertindak: aktif, terbukti, dan belum kedaluwarsa."""
    if record.get("status", "active") != "active":
        return False
    if record.get("confidence") == "U":
        return False
    return is_fresh(record, reference, max_age)


def secret_warning(statement):
    """Peringatkan bila statement tampak memuat kredensial (reference/memory.md)."""
    lowered = statement.lower()
    for marker in ("api_key=", "password:", "secret:", "token:", "bearer ", "-----begin"):
        if marker in lowered:
            return "statement tampak memuat kredensial; simpan lokasinya, bukan nilainya"
    return ""


def validate(args_confidence, args_id, statement, sources):
    problems = []
    if not statement or not statement.strip():
        problems.append("statement kosong")
    if args_id:
        if len(args_id) > MAX_ID:
            problems.append("id lebih dari %d karakter" % MAX_ID)
        if not ID_RE.match(args_id):
            problems.append("id '%s' harus huruf kecil, angka, dan . _ : -" % args_id)
    if args_confidence in ("A", "B") and not sources:
        problems.append("keyakinan %s butuh --source (probe atau sumber primer)" % args_confidence)
    return problems


def build_record(args, supersedes=None):
    stamp = args.date or today()
    record = {
        "v": MEMORY_VERSION,
        "id": args.id,
        "kind": args.kind,
        "subject": args.subject or "",
        "statement": " ".join(args.statement.split()),
        "sources": args.source or [],
        "confidence": args.confidence,
        "created": stamp,
        "verified": stamp,
        "ttl_days": args.ttl,
        "supersedes": supersedes,
        "status": "active",
        "tags": args.tag or [],
    }
    warning = secret_warning(record["statement"])
    if warning:
        record["warning"] = warning
    return record


def summarize(record):
    flags = []
    if record.get("status", "active") != "active":
        flags.append(record["status"])
    if record.get("confidence") == "U":
        flags.append("belum terbukti")
    if not is_fresh(record):
        flags.append("kedaluwarsa")
    suffix = ("  [%s]" % ", ".join(flags)) if flags else ""
    return "[%s] %s  %s%s" % (
        record.get("id", "?"),
        record.get("subject") or "-",
        record.get("statement", "")[:160],
        suffix,
    )


# ----------------------------------------------------------------- perintah


def cmd_remember(args):
    path = args.file or default_path()
    if not args.id:
        print("ERROR --id wajib", file=sys.stderr)
        return 2
    problems = validate(args.confidence, args.id, args.statement, args.source)
    if problems:
        for problem in problems:
            print("ERROR %s" % problem, file=sys.stderr)
        return 2

    records, index = read_records(path)
    record = build_record(args)
    if record.get("warning"):
        print("WARNING %s" % record["warning"], file=sys.stderr)

    existing_at = index.get(record["id"])
    if existing_at is None:
        records.append(record)
        if not write_records(path, records):
            return 1
        print("Tersimpan: %s" % summarize(record))
        return 0

    existing = records[existing_at]
    same_fact = existing.get("statement") == record["statement"]
    if same_fact:
        existing["verified"] = record["verified"]
        if args.confidence == existing.get("confidence") and args.source:
            existing["sources"] = list(dict.fromkeys(list(existing.get("sources", [])) + args.source))
        records[existing_at] = existing
        if not write_records(path, records):
            return 1
        print("Sudah ada; verifikasi diperbarui: %s" % summarize(existing))
        return 0

    # Fakta berbeda tentang id yang sama. Jangan menimpa tanpa jejak.
    if existing.get("subject") != record.get("subject"):
        print(
            "ERROR id '%s' sudah dipakai untuk subject '%s'. Pakai id lain atau --subject yang sama."
            % (record["id"], existing.get("subject") or "-"),
            file=sys.stderr,
        )
        return 2

    new_rank = CONFIDENCE_RANK.get(record["confidence"], 0)
    old_rank = CONFIDENCE_RANK.get(existing.get("confidence", "U"), 0)
    if new_rank > old_rank:
        record["supersedes"] = existing["id"]
        records[existing_at] = dict(existing, status="superseded", superseded_by=record["id"])
        records.append(record)
        if not write_records(path, records):
            return 1
        print("Menggantikan fakta lama (keyakinan lebih kuat): %s" % summarize(record))
        return 0

    if new_rank == old_rank:
        # Keyakinan setara: simpan keduanya, tandai berselisih, jangan memilih sendiri.
        records[existing_at] = dict(existing, status="disputed")
        record["status"] = "disputed"
        records.append(record)
        if not write_records(path, records):
            return 1
        print(
            "BERSELISIH: '%s' dan '%s' sama kuat. Keduanya disimpan; cari probe penengah."
            % (existing.get("statement")[:80], record["statement"][:80]),
            file=sys.stderr,
        )
        return 0

    # Fakta baru lebih lemah dari yang sudah ada: jangan turunkan yang lama.
    print(
        "Ditolak: '%s' (keyakinan %s) lebih lemah dari yang tersimpan (keyakinan %s). "
        "Pakai --id lain bila ini fakta untuk konteks berbeda."
        % (record["statement"][:80], record["confidence"], existing.get("confidence")),
        file=sys.stderr,
    )
    return 0


def cmd_supersede(args):
    path = args.file or default_path()
    records, index = read_records(path)
    old_id = args.id_lama
    if old_id not in index:
        print("ERROR id lama '%s' tidak ditemukan di %s" % (old_id, path), file=sys.stderr)
        return 2
    if not args.id:
        print("ERROR --id untuk record baru wajib", file=sys.stderr)
        return 2
    if args.id == old_id:
        print("ERROR id baru harus berbeda dari id lama", file=sys.stderr)
        return 2
    if args.id in index:
        print("ERROR id '%s' sudah ada; supersede hanya untuk id baru" % args.id, file=sys.stderr)
        return 2
    problems = validate(args.confidence, args.id, args.statement, args.source)
    if problems:
        for problem in problems:
            print("ERROR %s" % problem, file=sys.stderr)
        return 2

    old = records[index[old_id]]
    record = build_record(args, supersedes=old_id)
    record["subject"] = record["subject"] or old.get("subject", "")
    records[index[old_id]] = dict(old, status="superseded", superseded_by=record["id"])
    records.append(record)
    if not write_records(path, records):
        return 1
    print("Digantikan: %s" % summarize(record))
    return 0


def cmd_retract(args):
    path = args.file or default_path()
    records, index = read_records(path)
    if args.id not in index:
        print("ERROR id '%s' tidak ditemukan di %s" % (args.id, path), file=sys.stderr)
        return 2
    at = index[args.id]
    updated = dict(records[at], status="retracted")
    if args.note:
        updated["note"] = " ".join(args.note.split())
    records[at] = updated
    if not write_records(path, records):
        return 1

    print("Ditarik: %s" % summarize(updated))
    restoring = updated.get("supersedes")
    if restoring and restoring in index:
        at_old = index[restoring]
        restored = dict(records[at_old], status="active")
        restored.pop("superseded_by", None)
        records[at_old] = restored
        if not write_records(path, records):
            return 1
        print("Dipulihkan: %s" % summarize(restored))
    return 0


def cmd_recall(args):
    path = args.file or default_path()
    records, _ = read_records(path)
    if not records:
        print("Belum ada record di %s" % path)
        return 0

    hits = []
    query = (args.query or "").lower()
    for record in records:
        if args.subject and record.get("subject") != args.subject:
            continue
        if args.status and record.get("status", "active") != args.status:
            continue
        if not args.include_stale and not usable(record, max_age=args.max_age):
            continue
        if query:
            haystack = " ".join(
                [record.get("subject", ""), record.get("statement", ""), " ".join(record.get("tags", []))]
            ).lower()
            if query not in haystack:
                continue
        hits.append(record)

    if not hits:
        print("Tidak ada record yang memenuhi kriteria")
        return 0
    for record in hits:
        print(summarize(record))
        for source in record.get("sources", []):
            print("      sumber: %s" % source)
    print("")
    print("%d record" % len(hits))
    return 0


def cmd_list(args):
    path = args.file or default_path()
    records, _ = read_records(path)
    if args.subject:
        records = [r for r in records if r.get("subject") == args.subject]
    if args.status:
        records = [r for r in records if r.get("status", "active") == args.status]
    if not records:
        print("Belum ada record di %s" % path)
        return 0
    shown = records[-args.limit:] if args.limit else records
    for record in shown:
        print(summarize(record))
    print("")
    print("%d dari %d record" % (len(shown), len(records)))
    return 0


def cmd_export(args):
    path = args.file or default_path()
    records, _ = read_records(path)
    exported = []
    for record in records:
        if record.get("status", "active") != "active":
            continue
        if not args.include_unproven and record.get("confidence") == "U":
            continue
        if not is_fresh(record):
            continue
        metadata = {key: record.get(key) for key in VECTOR_METADATA}
        metadata["ttl_days"] = record.get("ttl_days")
        exported.append(
            {
                "id": record["id"],
                "text": "%s - %s" % (record.get("subject") or "", record.get("statement", "")),
                "metadata": metadata,
            }
        )

    if not exported:
        print("Tidak ada record yang layak diekspor")
        return 0

    payload = "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in exported)
    if args.out:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(payload)
        except OSError as exc:
            print("ERROR gagal menulis %s: %s" % (args.out, exc), file=sys.stderr)
            return 1
        print("%d record diekspor ke %s" % (len(exported), args.out))
        return 0

    sys.stdout.write(payload)
    return 0


def cmd_audit(args):
    path = args.file or default_path()
    records, _ = read_records(path)
    problems = 0

    print("== Kedaluwarsa (verified + ttl_days lewat)")
    stale = [
        r for r in records
        if r.get("status", "active") == "active" and not is_fresh(r)
    ]
    problems += len(stale)
    for record in stale:
        print("   " + summarize(record))
    if not stale:
        print("   tidak ada")

    print("")
    print("== Belum terbukti (keyakinan U)")
    unproven = [r for r in records if r.get("confidence") == "U" and r.get("status", "active") != "retracted"]
    problems += len(unproven)
    for record in unproven:
        checked = parse_date(record.get("verified"))
        age = (dt.date.today() - checked).days if checked else None
        note = " (%d hari)" % age if age is not None else ""
        print("   " + summarize(record) + note)
    if not unproven:
        print("   tidak ada")

    print("")
    print("== Berselisih (status disputed)")
    disputed = [r for r in records if r.get("status") == "disputed"]
    problems += len(disputed)
    by_subject = {}
    for record in disputed:
        by_subject.setdefault(record.get("subject", ""), []).append(record)
    for subject, group in sorted(by_subject.items()):
        print("   subject '%s': %d record" % (subject or "-", len(group)))
        for record in group:
            print("      " + summarize(record))
    if not disputed:
        print("   tidak ada")

    print("")
    print("== Record tanpa sumber")
    unsourced = [
        r for r in records
        if not r.get("sources") and r.get("status", "active") != "retracted"
    ]
    problems += len(unsourced)
    for record in unsourced:
        print("   " + summarize(record))
    if not unsourced:
        print("   tidak ada")

    print("")
    print("== Ringkasan")
    print("   record: %d | temuan audit: %d" % (len(records), problems))
    return 1 if problems else 0


# -------------------------------------------------------------------- parser


def add_record_args(sub, require_statement=True):
    sub.add_argument("--id", required=True, help="id stabil dan deskriptif")
    sub.add_argument("--statement", required=require_statement, help="satu kalimat fakta")
    sub.add_argument("--subject", help="topik, mis. env:python atau project:toolchain")
    sub.add_argument("--kind", default="fact", help="jenis record (default: fact)")
    sub.add_argument("--confidence", default="U", choices=CONFIDENCE)
    sub.add_argument("--source", action="append", help="probe atau URL (boleh lebih dari satu)")
    sub.add_argument("--ttl", type=int, default=None, help="umur dalam hari; kosong = tidak kedaluwarsa")
    sub.add_argument("--tag", action="append", help="tag (boleh lebih dari satu)")
    sub.add_argument("--date", help="tanggal ISO untuk created/verified (default: hari ini)")


def build_parser():
    parser = argparse.ArgumentParser(description="Memori jangka panjang untuk skill self-learning.")
    parser.add_argument("--file", help="lokasi memori (default: .learning/memory.jsonl)")
    sub = parser.add_subparsers(dest="command")

    p_remember = sub.add_parser("remember", help="simpan satu fakta")
    add_record_args(p_remember)
    p_remember.set_defaults(func=cmd_remember)

    p_supersede = sub.add_parser("supersede", help="ganti fakta lama dengan yang baru")
    p_supersede.add_argument("id_lama", help="id record yang digantikan")
    add_record_args(p_supersede)
    p_supersede.set_defaults(func=cmd_supersede)

    p_retract = sub.add_parser("retract", help="tarik fakta yang ternyata salah")
    p_retract.add_argument("id", help="id record")
    p_retract.add_argument("--note", help="alasan penarikan")
    p_retract.set_defaults(func=cmd_retract)

    p_recall = sub.add_parser("recall", help="cari fakta yang boleh dipakai")
    p_recall.add_argument("--query", help="teks yang dicari pada subject, statement, dan tag")
    p_recall.add_argument("--subject", help="filter subject")
    p_recall.add_argument("--status", choices=STATUSES, help="filter status")
    p_recall.add_argument("--max-age", type=int, help="perketat umur verifikasi, hari")
    p_recall.add_argument(
        "--include-stale",
        action="store_true",
        help="ikutkan yang kedaluwarsa, U, disputed, atau retracted",
    )
    p_recall.set_defaults(func=cmd_recall)

    p_list = sub.add_parser("list", help="lihat record apa adanya")
    p_list.add_argument("--subject", help="filter subject")
    p_list.add_argument("--status", choices=STATUSES, help="filter status")
    p_list.add_argument("--limit", type=int, default=20, help="tampilkan N terakhir (0 = semua)")
    p_list.set_defaults(func=cmd_list)

    p_export = sub.add_parser("export", help="ekspor metadata siap vektor")
    p_export.add_argument("--out", help="berkas tujuan (default: stdout)")
    p_export.add_argument("--include-unproven", action="store_true", help="ikutkan keyakinan U")
    p_export.set_defaults(func=cmd_export)

    p_audit = sub.add_parser("audit", help="cari record yang perlu dirawat")
    p_audit.add_argument("--max-age", type=int, default=90, help="umur maksimum verifikasi, hari")
    p_audit.set_defaults(func=cmd_audit)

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
