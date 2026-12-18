#!/usr/bin/env python3
"""Jalankan checks eval yang bisa dinilai mesin untuk satu atau banyak Skill.

Pemakaian:
    python scripts/run_evals.py [path ...] [--only <skill>] [--selection]
                                [--cwd DIR] [--timeout DETIK] [--json]

Tanpa path, direktori Skill tempat skrip ini berada yang dipakai. Sebuah path boleh
direktori Skill (berisi SKILL.md dan evals/evals.json) atau pustaka Skill, yang
anak-anaknya diperiksa satu tingkat.

Keluar dengan kode 1 bila ada check yang gagal. Hanya stdlib; Python 3.8+.
"""

import argparse
import json
import os
import subprocess
import sys

# Perintah probe biasanya selesai di bawah 10 detik; 60 detik memberi ruang untuk
# pemasangan paket atau panggilan jaringan yang lambat tanpa menggantung selamanya.
DEFAULT_TIMEOUT = 60

# Potongan keluaran yang ditampilkan hanya perlu cukup untuk mengenali penyebabnya.
TRIM_OUTPUT = 200
TRIM_QUERY = 90

CHECK_TYPES = ("structure", "probe", "file_exists", "file_contains", "not_contains")

LABEL = {"lulus": "LULUS", "gagal": "GAGAL", "manual": "MANUAL"}


def find_groups(paths):
    """Kembalikan daftar (direktori_skill, path_evals) tanpa duplikat."""
    found = []
    seen = set()
    for path in paths:
        if not os.path.isdir(path):
            print("ERROR bukan direktori: %s" % path, file=sys.stderr)
            continue
        direct = os.path.join(path, "evals", "evals.json")
        if os.path.isfile(direct):
            candidates = [(path, direct)]
        else:
            candidates = []
            for name in sorted(os.listdir(path)):
                child = os.path.join(path, name)
                evals_file = os.path.join(child, "evals", "evals.json")
                if os.path.isdir(child) and os.path.isfile(evals_file):
                    candidates.append((child, evals_file))
        for skill_dir, evals_file in candidates:
            key = os.path.realpath(evals_file)
            if key in seen:
                continue
            seen.add(key)
            found.append((skill_dir, evals_file))
    return found


def load_cases(evals_path):
    try:
        with open(evals_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return None, "tidak bisa membaca %s: %s" % (evals_path, exc)
    if not isinstance(data, list):
        return None, "%s harus berisi daftar kasus" % evals_path
    return data, None


def expect_list(value):
    """Terima satu string atau daftar; kembalikan daftar."""
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    return list(value)


def resolve_path(path, cwd):
    if not path:
        return ""
    if os.path.isabs(path):
        return path
    return os.path.join(cwd, path)


def first_line(text):
    for line in (text or "").splitlines():
        if line.strip():
            return line.strip()[:TRIM_OUTPUT]
    return ""


def run_command(command, cwd, timeout):
    """Jalankan perintah lewat shell; kembalikan (kode, keluaran gabungan, masalah).

    Kode None berarti perintah tidak pernah selesai dan `masalah` menjelaskan sebabnya.
    """
    try:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            text=True,
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        return None, "", "melewati batas %d detik" % timeout
    except OSError as exc:
        return None, "", "gagal menjalankan perintah: %s" % exc
    output = proc.stdout
    if isinstance(output, bytes):
        output = output.decode("utf-8", "replace")
    return proc.returncode, output or "", ""


def run_structure(skill_dir):
    """Validasi direktori Skill ini sendiri lewat validate_skill, tanpa shell."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    try:
        import validate_skill
    except ImportError as exc:
        return False, "validate_skill tidak bisa diimpor: %s" % exc
    _, _, errors, _ = validate_skill.validate(skill_dir)
    if errors:
        return False, "%d ERROR — %s" % (len(errors), errors[0])
    return True, "ok"


def run_check(check, skill_dir, cwd, timeout):
    """Jalankan satu check; kembalikan (lulus, keterangan)."""
    if not isinstance(check, dict):
        return False, "check bukan objek JSON"

    ctype = check.get("type")

    if ctype == "structure":
        command = check.get("command")
        if not command:
            return run_structure(skill_dir)
        code, output, problem = run_command(command, cwd, timeout)
        if code is None:
            return False, problem
        if code != 0:
            return False, "keluar %d — %s" % (code, first_line(output) or "tanpa keluaran")
        return True, "ok"

    if ctype == "probe":
        command = check.get("command")
        if not command:
            return False, "probe tanpa 'command'"
        expect_exit = check.get("expect_exit", 0)
        code, output, problem = run_command(command, cwd, timeout)
        if code is None:
            return False, problem
        if code != expect_exit:
            return False, "keluar %s, diharapkan %s — %s" % (
                code,
                expect_exit,
                first_line(output) or "tanpa keluaran",
            )
        for needle in expect_list(check.get("stdout_contains")):
            if needle not in output:
                return False, "keluaran tidak memuat %r" % needle
        return True, "ok"

    if ctype == "file_exists":
        path = resolve_path(check.get("path"), cwd)
        if not path:
            return False, "file_exists tanpa 'path'"
        if not os.path.exists(path):
            return False, "tidak ada: %s" % check.get("path")
        return True, "ok"

    if ctype in ("file_contains", "not_contains"):
        path = resolve_path(check.get("path"), cwd)
        text = check.get("text")
        if not path:
            return False, "%s tanpa 'path'" % ctype
        if text is None:
            return False, "%s tanpa 'text'" % ctype
        if not os.path.isfile(path):
            return False, "berkas tidak ada: %s" % check.get("path")
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError as exc:
            return False, "tidak bisa membaca %s: %s" % (check.get("path"), exc)
        found = text in content
        if ctype == "file_contains" and not found:
            return False, "%s tidak memuat %r" % (check.get("path"), text)
        if ctype == "not_contains" and found:
            return False, "%s memuat %r padahal tidak boleh" % (check.get("path"), text)
        return True, "ok"

    return False, "jenis check tidak dikenal: %r (yang dikenal: %s)" % (
        ctype,
        ", ".join(CHECK_TYPES),
    )


def run_case(case, index, skill_dir, cwd, timeout):
    """Jalankan semua checks satu kasus; kasus tanpa checks berstatus manual."""
    result = {
        "index": index,
        "query": "",
        "skills": [],
        "should_trigger": None,
        "status": "manual",
        "checks": [],
    }
    if not isinstance(case, dict):
        result["status"] = "gagal"
        result["checks"].append({"type": "kasus", "passed": False, "detail": "kasus bukan objek JSON"})
        return result

    result["query"] = case.get("query", "")
    result["skills"] = expect_list(case.get("skills"))
    result["should_trigger"] = case.get("should_trigger")

    checks = case.get("checks") or []
    if not checks:
        return result

    result["status"] = "lulus"
    for check in checks:
        passed, detail = run_check(check, skill_dir, cwd, timeout)
        ctype = check.get("type") if isinstance(check, dict) else "?"
        result["checks"].append({"type": ctype, "passed": passed, "detail": detail})
        if not passed:
            result["status"] = "gagal"
    return result


def filter_case(case, only, skill_name):
    if not only:
        return True
    if only == skill_name:
        return True
    return isinstance(case, dict) and only in expect_list(case.get("skills"))


def describe(case_result):
    query = " ".join(case_result["query"].split())
    if len(query) > TRIM_QUERY:
        query = query[: TRIM_QUERY - 1] + "…"
    return query or "<tanpa query>"


def print_groups(groups):
    total = {"lulus": 0, "gagal": 0, "manual": 0}
    checks_run = 0
    checks_failed = 0

    for group in groups:
        print("== %s  (%d kasus)" % (group["skill"], len(group["cases"])))
        if group.get("error"):
            print("   [GAGAL] %s" % group["error"])
            total["gagal"] += 1
            continue
        for case_result in group["cases"]:
            total[case_result["status"]] += 1
            print("   [%s] %s" % (LABEL[case_result["status"]], describe(case_result)))
            for check in case_result["checks"]:
                checks_run += 1
                if check["passed"]:
                    continue
                checks_failed += 1
                print("      %s: %s" % (check["type"], check["detail"]))
        print("")

    print("== Ringkasan")
    print(
        "   kasus: %d | lulus: %d | gagal: %d | manual: %d"
        % (total["lulus"] + total["gagal"] + total["manual"], total["lulus"], total["gagal"], total["manual"])
    )
    print("   check: %d dijalankan | %d gagal" % (checks_run, checks_failed))
    if total["manual"]:
        print(
            "   %d kasus tanpa checks mesin: nilai 'expected_behavior'-nya secara manual"
            % total["manual"]
        )
    return total, checks_run, checks_failed


def print_selection(groups):
    tested = 0
    untested = 0
    print("== Pemilihan Skill (kasus ber- should_trigger)")
    for group in groups:
        if group.get("error"):
            continue
        for case_result in group["cases"]:
            if case_result["should_trigger"] is None:
                continue
            has_checks = bool(case_result["checks"])
            if has_checks:
                tested += 1
            else:
                untested += 1
            print(
                "   [%s] %s  should_trigger=%s  %s  %s"
                % (
                    "TERUJI" if has_checks else "BELUM",
                    group["skill"],
                    str(case_result["should_trigger"]).lower(),
                    "1 check" if has_checks else "tanpa checks",
                    describe(case_result),
                )
            )
    print("")
    print("== Ringkasan")
    print("   ber- should_trigger: %d | teruji mesin: %d | belum teruji: %d"
          % (tested + untested, tested, untested))
    if untested:
        print(
            "   Kasus 'belum teruji' hanya bisa dinilai manual: catat hasilnya di review "
            "sebelum status Skill dinaikkan."
        )
    return tested, untested


def build_parser():
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Jalankan checks eval yang bisa dinilai mesin.")
    parser.add_argument(
        "paths",
        nargs="*",
        default=[default_root],
        help="direktori Skill atau pustaka Skill (default: direktori skrip ini)",
    )
    parser.add_argument("--only", help="hanya jalankan kasus untuk Skill dengan nama ini")
    parser.add_argument(
        "--selection",
        action="store_true",
        help="laporkan kasus should_trigger yang belum punya checks mesin",
    )
    parser.add_argument(
        "--cwd",
        default=None,
        help="direktori kerja untuk perintah dan path relatif (default: direktori saat ini)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help="batas waktu satu perintah, detik (default: %d)" % DEFAULT_TIMEOUT,
    )
    parser.add_argument("--json", action="store_true", help="keluarkan hasil sebagai JSON")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    cwd = args.cwd or os.getcwd()
    if not os.path.isdir(cwd):
        print("ERROR cwd bukan direktori: %s" % cwd, file=sys.stderr)
        return 2

    groups = []
    for skill_dir, evals_file in find_groups(args.paths):
        skill_name = os.path.basename(os.path.abspath(skill_dir))
        cases, error = load_cases(evals_file)
        if error:
            groups.append({"skill": skill_name, "path": evals_file, "cases": [], "error": error})
            continue
        selected = [
            (index, case)
            for index, case in enumerate(cases, 1)
            if filter_case(case, args.only, skill_name)
        ]
        if not selected:
            continue
        results = [run_case(case, index, skill_dir, cwd, args.timeout) for index, case in selected]
        groups.append({"skill": skill_name, "path": evals_file, "cases": results, "error": None})

    if not groups:
        if args.only:
            print("Tidak ada kasus untuk Skill '%s' di %s" % (args.only, ", ".join(args.paths)))
        else:
            print("Tidak ada evals/evals.json yang ditemukan di %s" % ", ".join(args.paths))
        return 0

    if args.selection:
        tested, untested = print_selection(groups)
        if args.json:
            print(json.dumps({"groups": groups, "selection": {"tested": tested, "untested": untested}},
                             indent=2, ensure_ascii=False))
        return 0

    if args.json:
        total = {"lulus": 0, "gagal": 0, "manual": 0}
        checks_run = checks_failed = 0
        for group in groups:
            for case_result in group["cases"]:
                total[case_result["status"]] += 1
                for check in case_result["checks"]:
                    checks_run += 1
                    checks_failed += 0 if check["passed"] else 1
        print(json.dumps({"groups": groups, "summary": {"cases": total, "checks_run": checks_run,
                                                        "checks_failed": checks_failed}},
                         indent=2, ensure_ascii=False))
        return 1 if (total["gagal"] or checks_failed) else 0

    total, _, checks_failed = print_groups(groups)
    return 1 if (total["gagal"] or checks_failed) else 0


if __name__ == "__main__":
    sys.exit(main())
