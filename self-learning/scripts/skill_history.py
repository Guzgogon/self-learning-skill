#!/usr/bin/env python3
"""Riwayat versi Skill: potret sebelum patch, daftar, dan rollback.

Pemakaian:
    python scripts/skill_history.py [--snapshots DIR] snapshot <dir-skill> [--note "..."]
    python scripts/skill_history.py [--snapshots DIR] list <dir-skill>
    python scripts/skill_history.py [--snapshots DIR] restore <dir-skill> <id>

Potret menyimpan SKILL.md, reference/, dan evals/ ke <snapshots>/<nama>/<id>/,
satu folder per potret, dengan meta.json berisi waktu dan catatannya. Lokasi
default: .learning/snapshots di direktori kerja saat ini.

Pemulihan mengembalikan SKILL.md, reference/, dan evals/ ke keadaan saat potret
dibuat, tanpa menyentuh potret lain. Hanya stdlib; Python 3.8+.
"""

import argparse
import datetime as dt
import json
import os
import shutil
import sys

# Bagian direktori Skill yang dipotret dan dipulihkan; berkas lain tidak ikut.
SNAPSHOT_ITEMS = ("SKILL.md", "reference", "evals")


def default_snapshots():
    return os.path.join(os.getcwd(), ".learning", "snapshots")


def timestamp():
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


# -------------------------------------------------------------------- potret


def collect_files(base, item):
    """Daftar berkas relatif (garis miring depan) untuk satu bagian Skill."""
    path = os.path.join(base, item)
    if os.path.isfile(path):
        return [item]
    found = []
    for root, _dirs, filenames in os.walk(path):
        for filename in sorted(filenames):
            full = os.path.join(root, filename)
            found.append(os.path.relpath(full, base).replace(os.sep, "/"))
    return sorted(found)


def copy_item(source, target):
    if os.path.isdir(source):
        shutil.copytree(source, target)
    else:
        shutil.copy2(source, target)


def next_id(bucket):
    """Id berdasarkan waktu sekarang; akhiran -2, -3, ... bila bentrok."""
    stamp = timestamp()
    candidate = stamp
    suffix = 2
    while os.path.exists(os.path.join(bucket, candidate)):
        candidate = "%s-%d" % (stamp, suffix)
        suffix += 1
    return candidate


def read_meta(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except (OSError, json.JSONDecodeError) as exc:
        return None, "tidak bisa membaca %s: %s" % (path, exc)


def list_snapshots(root, name):
    """Kembalikan daftar meta potret milik satu Skill."""
    bucket = os.path.join(root, name)
    snapshots = []
    if not os.path.isdir(bucket):
        return snapshots
    for entry in sorted(os.listdir(bucket)):
        snap_dir = os.path.join(bucket, entry)
        meta_path = os.path.join(snap_dir, "meta.json")
        if entry.startswith(".") or not os.path.isdir(snap_dir):
            continue
        if not os.path.isfile(meta_path):
            continue
        meta, error = read_meta(meta_path)
        if error:
            print("WARNING " + error, file=sys.stderr)
            continue
        meta.setdefault("id", entry)
        snapshots.append(meta)
    return snapshots


# ------------------------------------------------------------------ perintah


def cmd_snapshot(args):
    skill_dir = args.skill
    if not os.path.isdir(skill_dir):
        print("ERROR bukan direktori: %s" % skill_dir, file=sys.stderr)
        return 2
    skill_dir = os.path.abspath(skill_dir)
    if not os.path.isfile(os.path.join(skill_dir, "SKILL.md")):
        print("ERROR SKILL.md tidak ada di %s" % skill_dir, file=sys.stderr)
        return 2

    name = os.path.basename(skill_dir)
    root = args.snapshots or default_snapshots()
    bucket = os.path.join(root, name)
    snapshot_id = next_id(bucket)
    items = [item for item in SNAPSHOT_ITEMS if os.path.exists(os.path.join(skill_dir, item))]

    tmp_dir = os.path.join(bucket, ".tmp-" + snapshot_id)
    try:
        if os.path.isdir(tmp_dir):
            shutil.rmtree(tmp_dir)
        os.makedirs(tmp_dir)
        files = []
        for item in items:
            copy_item(os.path.join(skill_dir, item), os.path.join(tmp_dir, item))
            files.extend(collect_files(tmp_dir, item))
        note = " ".join(args.note.split()) if args.note else ""
        meta = {
            "v": 1,
            "id": snapshot_id,
            "skill": name,
            "created": dt.datetime.now().isoformat(timespec="seconds"),
            "note": note,
            "items": items,
            "files": files,
        }
        with open(os.path.join(tmp_dir, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_dir, os.path.join(bucket, snapshot_id))
    except OSError as exc:
        if os.path.isdir(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)
        print("ERROR gagal memotret %s: %s" % (skill_dir, exc), file=sys.stderr)
        return 1

    print("Potret dibuat: %s [%s] (%d berkas)" % (name, snapshot_id, len(files)))
    if note:
        print("   catatan: %s" % note)
    print("   lokasi: %s" % os.path.join(bucket, snapshot_id))
    return 0


def cmd_list(args):
    skill_dir = os.path.abspath(args.skill)
    name = os.path.basename(skill_dir)
    root = args.snapshots or default_snapshots()
    snapshots = list_snapshots(root, name)
    if not snapshots:
        print("Belum ada potret untuk %s di %s" % (name, os.path.join(root, name)))
        return 0

    snapshots.sort(key=lambda meta: (meta.get("created", ""), meta.get("id", "")), reverse=True)
    print("== Potret %s (%d)" % (name, len(snapshots)))
    for meta in snapshots:
        note = meta.get("note") or "-"
        print("[%s] %s  %s" % (meta.get("id", "?"), meta.get("created", "?"), note))
        files = meta.get("files") or []
        if files:
            print("    berkas: %s" % ", ".join(files))
    return 0


def cmd_restore(args):
    skill_dir = args.skill
    if not os.path.isdir(skill_dir):
        print("ERROR bukan direktori: %s" % skill_dir, file=sys.stderr)
        return 2
    skill_dir = os.path.abspath(skill_dir)
    name = os.path.basename(skill_dir)
    root = args.snapshots or default_snapshots()
    snap_dir = os.path.join(root, name, args.id)
    meta_path = os.path.join(snap_dir, "meta.json")
    if not os.path.isfile(meta_path):
        print("ERROR potret '%s' tidak ditemukan untuk %s" % (args.id, name), file=sys.stderr)
        return 2

    meta, error = read_meta(meta_path)
    if error:
        print("ERROR " + error, file=sys.stderr)
        return 1

    restored = []
    try:
        for item in SNAPSHOT_ITEMS:
            target = os.path.join(skill_dir, item)
            source = os.path.join(snap_dir, item)
            if os.path.isdir(target):
                shutil.rmtree(target)
            elif os.path.exists(target):
                os.remove(target)
            if os.path.exists(source):
                copy_item(source, target)
                restored.append(item)
    except OSError as exc:
        print("ERROR gagal memulihkan %s: %s" % (skill_dir, exc), file=sys.stderr)
        return 1

    note = meta.get("note") or "-"
    print("Dipulihkan: %s dari potret [%s] (%s)" % (name, args.id, note))
    print("   item: %s" % (", ".join(restored) if restored else "-"))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Potret Skill sebelum patch, lihat daftarnya, dan pulihkan bila patch gagal."
    )
    parser.add_argument(
        "--snapshots",
        help="lokasi folder potret (default: .learning/snapshots)",
    )
    sub = parser.add_subparsers(dest="command")

    p_snapshot = sub.add_parser("snapshot", help="potret direktori Skill")
    p_snapshot.add_argument("skill", help="direktori Skill (berisi SKILL.md)")
    p_snapshot.add_argument("--note", help="catatan potret, mis. alasan patch")
    p_snapshot.set_defaults(func=cmd_snapshot)

    p_list = sub.add_parser("list", help="daftar potret Skill beserta waktu dan catatannya")
    p_list.add_argument("skill", help="direktori Skill")
    p_list.set_defaults(func=cmd_list)

    p_restore = sub.add_parser("restore", help="pulihkan Skill dari satu potret")
    p_restore.add_argument("skill", help="direktori Skill")
    p_restore.add_argument("id", help="id potret, seperti yang ditampilkan list")
    p_restore.set_defaults(func=cmd_restore)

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
