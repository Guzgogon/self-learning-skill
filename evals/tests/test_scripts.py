"""Uji skrip skill self-learning: scaffold, validate, ledger.

Dijalankan tanpa dependensi: python -m unittest discover -s evals/tests
"""

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2] / "self-learning"
EXAMPLES_DIR = SKILL_DIR.parent / "examples"


def load_script(name):
    path = SKILL_DIR / "scripts" / ("%s.py" % name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skill = load_script("validate_skill")
scaffold_skill = load_script("scaffold_skill")
ledger = load_script("ledger")
run_evals = load_script("run_evals")
memory = load_script("memory")
distill = load_script("distill")
skill_index = load_script("skill_index")
promote = load_script("promote")
skill_history = load_script("skill_history")
progress = load_script("progress")
source_audit = load_script("source_audit")
skill_merge = load_script("skill_merge")
selection_eval = load_script("selection_eval")
stale_skills = load_script("stale_skills")
library_health = load_script("library_health")
skill_find = load_script("skill_find")
library_pack = load_script("library_pack")
library_unpack = load_script("library_unpack")
library_diff = load_script("library_diff")
link_check = load_script("link_check")
library_slice = load_script("library_slice")
library_catalog = load_script("library_catalog")
release_notes = load_script("release_notes")
release_cut = load_script("release_cut")
catalog_insert = load_script("catalog_insert")
skill_grep = load_script("skill_grep")
link_fix = load_script("link_fix")
library_stats = load_script("library_stats")
catalog_check = load_script("catalog_check")
catalog_update = load_script("catalog_update")
ci_check = load_script("ci_check")
library_stats_diff = load_script("library_stats_diff")
release_list = load_script("release_list")
health_report = load_script("health_report")
skill_archive = load_script("skill_archive")
skill_restore = load_script("skill_restore")
archive_list = load_script("archive_list")
help_all = load_script("help_all")
skill_replace = load_script("skill_replace")
release_publish = load_script("release_publish")
ci_fix = load_script("ci_fix")
skill_copy = load_script("skill_copy")
progress_target = load_script("progress_target")
ledger_orphans = load_script("ledger_orphans")
ledger_window = load_script("ledger_window")
ledger_dedupe = load_script("ledger_dedupe")
ledger_search = load_script("ledger_search")
ledger_edit = load_script("ledger_edit")
ledger_delete = load_script("ledger_delete")
ledger_export = load_script("ledger_export")
ledger_lint = load_script("ledger_lint")
ledger_import = load_script("ledger_import")
ledger_repair = load_script("ledger_repair")
ledger_merge = load_script("ledger_merge")
ledger_backup = load_script("ledger_backup")
ledger_doctor = load_script("ledger_doctor")
ledger_report = load_script("ledger_report")
ledger_trim = load_script("ledger_trim")
ledger_diff = load_script("ledger_diff")
ledger_queue = load_script("ledger_queue")
ledger_batch_verify = load_script("ledger_batch_verify")
ledger_health = load_script("ledger_health")
ledger_untrim = load_script("ledger_untrim")


def run_quiet(func, *args):
    """Jalankan fungsi sambil menelan stdout/stderr; kembalikan (kode, stdout)."""
    out = io.StringIO()
    with redirect_stdout(out), redirect_stderr(io.StringIO()):
        code = func(*args)
    return code, out.getvalue()


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_shipped_skill_is_valid(self):
        skill_dir, meta, errors, warnings = validate_skill.validate(str(SKILL_DIR))
        self.assertEqual(errors, [])
        self.assertEqual(meta["name"], "self-learning")
        self.assertEqual(warnings, [], "skill yang dikirim harus lolos --strict")

    def test_missing_frontmatter(self):
        self.write("contoh/SKILL.md", "# Tanpa frontmatter\n")
        _, _, errors, _ = validate_skill.validate(str(self.root / "contoh"))
        self.assertTrue(any("frontmatter" in e for e in errors))

    def test_unclosed_frontmatter(self):
        self.write("contoh/SKILL.md", "---\nname: contoh\ndescription: x\n")
        _, _, errors, _ = validate_skill.validate(str(self.root / "contoh"))
        self.assertTrue(any("tidak ditutup" in e for e in errors))

    def test_bad_name_and_description(self):
        self.write(
            "Salah/SKILL.md",
            "---\nname: Salah Nama\ndescription: %s\n---\n\n# X\n" % ("a" * 1100),
        )
        _, _, errors, _ = validate_skill.validate(str(self.root / "Salah"))
        joined = " ".join(errors)
        self.assertIn("huruf kecil", joined)
        self.assertIn("maksimum 1024", joined)

    def test_reserved_word_in_name(self):
        self.write(
            "claude-bantu/SKILL.md",
            "---\nname: claude-bantu\ndescription: Membantu hal.\n---\n\n# X\n",
        )
        _, _, errors, _ = validate_skill.validate(str(self.root / "claude-bantu"))
        self.assertTrue(any("terlarang" in e for e in errors))

    def test_warnings_for_link_and_missing_parts(self):
        self.write(
            "contoh/SKILL.md",
            "---\nname: contoh\ndescription: Mengolah X. Gunakan saat X.\n---\n\n"
            "# Contoh\n\nLihat [detail](reference/hilang.md).\n",
        )
        _, _, errors, warnings = validate_skill.validate(str(self.root / "contoh"))
        self.assertEqual(errors, [])
        joined = " ".join(warnings)
        self.assertIn("tautan rusak", joined)
        self.assertIn("Sumber", joined)
        self.assertIn("evals", joined)

    def test_strict_mode_fails_on_warning(self):
        self.write(
            "contoh/SKILL.md",
            "---\nname: contoh\ndescription: Mengolah X. Gunakan saat X.\n---\n\n# Contoh\n",
        )
        code, _ = run_quiet(validate_skill.main, [str(self.root / "contoh")])
        self.assertEqual(code, 0)
        code_strict, _ = run_quiet(validate_skill.main, [str(self.root / "contoh"), "--strict"])
        self.assertEqual(code_strict, 1)

    def test_json_output(self):
        code, out = run_quiet(validate_skill.main, [str(SKILL_DIR), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload[0]["ok"])


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def test_creates_valid_skill(self):
        code, _ = run_quiet(
            scaffold_skill.main,
            ["Memproses  PDF!!", "--description", "Mengekstrak teks dari PDF. Gunakan saat ada berkas PDF.", "--dir", self.root],
        )
        self.assertEqual(code, 0)
        created = os.path.join(self.root, "memproses-pdf")
        self.assertTrue(os.path.isfile(os.path.join(created, "SKILL.md")))
        self.assertTrue(os.path.isfile(os.path.join(created, "evals", "evals.json")))
        _, meta, errors, warnings = validate_skill.validate(created)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(meta["name"], "memproses-pdf")

    def test_refuses_to_overwrite_without_force(self):
        run_quiet(scaffold_skill.main, ["contoh", "--description", "Mengolah X.", "--dir", self.root])
        code, _ = run_quiet(
            scaffold_skill.main, ["contoh", "--description", "Mengolah X.", "--dir", self.root]
        )
        self.assertEqual(code, 2)
        code_force, _ = run_quiet(
            scaffold_skill.main,
            ["contoh", "--description", "Mengolah X.", "--dir", self.root, "--force"],
        )
        self.assertEqual(code_force, 0)

    def test_rejects_reserved_and_long_description(self):
        code, _ = run_quiet(
            scaffold_skill.main, ["claude-helper", "--description", "Mengolah X.", "--dir", self.root]
        )
        self.assertEqual(code, 2)
        code_long, _ = run_quiet(
            scaffold_skill.main, ["panjang", "--description", "x" * 1100, "--dir", self.root]
        )
        self.assertEqual(code_long, 2)

    def test_dry_run_writes_nothing(self):
        code, out = run_quiet(
            scaffold_skill.main,
            ["kering", "--description", "Mengolah X.", "--dir", self.root, "--dry-run"],
        )
        self.assertEqual(code, 0)
        self.assertIn("Rencana", out)
        self.assertFalse(os.path.exists(os.path.join(self.root, "kering")))


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def entries(self):
        return ledger.read_entries(self.path)

    def test_add_requires_source_for_high_confidence(self):
        code, _ = run_quiet(
            ledger.main,
            ["--file", self.path, "add", "--gap", "cara X", "--decision", "skill", "--target", "x", "--confidence", "A"],
        )
        self.assertEqual(code, 2)
        self.assertEqual(self.entries(), [])

    def test_add_requires_target_for_skill(self):
        code, _ = run_quiet(
            ledger.main,
            ["--file", self.path, "add", "--gap", "cara X", "--decision", "skill", "--confidence", "C"],
        )
        self.assertEqual(code, 2)

    def test_add_and_list(self):
        code, _ = run_quiet(
            ledger.main,
            [
                "--file", self.path, "add",
                "--gap", "cara memakai SDK X",
                "--decision", "skill",
                "--target", "pakai-sdk-x",
                "--source", "https://docs.contoh.dev",
                "--confidence", "B",
                "--note", "signature dicek",
            ],
        )
        self.assertEqual(code, 0)
        rows = self.entries()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], 1)
        self.assertEqual(rows[0]["sources"], ["https://docs.contoh.dev"])
        self.assertEqual(rows[0]["confidence"], "B")

        code, out = run_quiet(ledger.main, ["--file", self.path, "list"])
        self.assertEqual(code, 0)
        self.assertIn("pakai-sdk-x", out)

    def test_ids_increment(self):
        for gap in ("pertama", "kedua", "ketiga"):
            run_quiet(
                ledger.main,
                ["--file", self.path, "add", "--gap", gap, "--decision", "none", "--confidence", "C"],
            )
        self.assertEqual([e["id"] for e in self.entries()], [1, 2, 3])

    def test_verify_updates_single_row(self):
        run_quiet(
            ledger.main,
            ["--file", self.path, "add", "--gap", "fakta Y", "--decision", "memory",
             "--target", "y", "--source", "probe", "--confidence", "C"],
        )
        code, _ = run_quiet(
            ledger.main,
            ["--file", self.path, "verify", "1", "--confidence", "A", "--source", "probe ulang"],
        )
        self.assertEqual(code, 0)
        rows = self.entries()
        self.assertEqual(len(rows), 1, "verify tidak boleh menggandakan catatan")
        self.assertEqual(rows[0]["confidence"], "A")
        self.assertEqual(rows[0]["revisions"], 1)
        self.assertEqual(rows[0]["sources"], ["probe", "probe ulang"])

    def test_verify_unknown_id(self):
        code, _ = run_quiet(ledger.main, ["--file", self.path, "verify", "99"])
        self.assertEqual(code, 2)

    def test_audit_reports_problems(self):
        skills_dir = os.path.join(self.tmp.name, "skills")
        os.makedirs(os.path.join(skills_dir, "tanpa-evidence"))
        Path(os.path.join(skills_dir, "tanpa-evidence", "SKILL.md")).write_text("---\n", encoding="utf-8")
        run_quiet(
            ledger.main,
            ["--file", self.path, "add", "--gap", "belum pasti", "--decision", "none",
             "--confidence", "U", "--date", "2020-01-01"],
        )
        code, out = run_quiet(
            ledger.main, ["--file", self.path, "audit", "--skills-dir", skills_dir, "--max-age", "30"]
        )
        self.assertEqual(code, 0)
        self.assertIn("kedaluwarsa", out)
        self.assertIn("tanpa-evidence", out)
        self.assertIn("Keyakinan U", out)

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write('{"id": 1, "gap": "ok"}\n')
            fh.write("bukan json\n")
        rows = ledger.read_entries(self.path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(ledger.next_id(rows), 2)


class FakeCompleted(object):
    def __init__(self, returncode=0, stdout=""):
        self.returncode = returncode
        self.stdout = stdout


class FakeSubprocess(object):
    """Pengganti modul subprocess: tidak menjalankan apa pun, mengembalikan hasil tetap."""

    PIPE = subprocess.PIPE
    STDOUT = subprocess.STDOUT
    TimeoutExpired = subprocess.TimeoutExpired

    def __init__(self, returncode=0, stdout="", raise_exc=None):
        self.returncode = returncode
        self.stdout = stdout
        self.raise_exc = raise_exc
        self.calls = []

    def run(self, command, **kwargs):
        self.calls.append((command, kwargs))
        if self.raise_exc is not None:
            raise self.raise_exc
        return FakeCompleted(self.returncode, self.stdout)


class RunEvalsTests(unittest.TestCase):
    """Checks yang tidak butuh proses diuji apa adanya; yang butuh proses dipalsukan."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.skill_dir = str(self.root / "skill-a")
        os.makedirs(os.path.join(self.skill_dir, "evals"))
        self.evals_path = os.path.join(self.skill_dir, "evals", "evals.json")
        self._real_run = run_evals.run_command
        self.addCleanup(self.restore_run, self._real_run)

    @staticmethod
    def restore_run(original):
        run_evals.run_command = original

    def write_skill_md(self, name="skill-a", description="Mengolah X. Gunakan saat X."):
        text = "---\nname: %s\ndescription: %s\n---\n\n# S\n\n## Sumber\n\n| a | b |\n" % (
            name,
            description,
        )
        Path(os.path.join(self.skill_dir, "SKILL.md")).write_text(text, encoding="utf-8")

    def write_evals(self, cases):
        Path(self.evals_path).write_text(json.dumps(cases), encoding="utf-8")

    # --- penemuan dan pemuatan ---

    def test_find_groups_single_skill_and_library(self):
        self.write_evals([{"skills": ["skill-a"], "query": "x"}])
        other = self.root / "library" / "skill-b"
        (other / "evals").mkdir(parents=True)
        (other / "evals" / "evals.json").write_text("[]", encoding="utf-8")
        (other / "SKILL.md").write_text("---\n", encoding="utf-8")

        direct = run_evals.find_groups([self.skill_dir])
        self.assertEqual(len(direct), 1)
        self.assertEqual(os.path.basename(direct[0][0]), "skill-a")

        library = run_evals.find_groups([str(self.root / "library")])
        self.assertEqual(len(library), 1)
        self.assertEqual(os.path.basename(library[0][0]), "skill-b")

        # path yang sama dua kali tidak dijalankan dua kali
        self.assertEqual(len(run_evals.find_groups([self.skill_dir, self.skill_dir])), 1)

    def test_load_cases_reports_bad_json(self):
        Path(self.evals_path).write_text("{bukan daftar", encoding="utf-8")
        cases, error = run_evals.load_cases(self.evals_path)
        self.assertIsNone(cases)
        self.assertIn("tidak bisa membaca", error)

        Path(self.evals_path).write_text('{"query": "x"}', encoding="utf-8")
        cases, error = run_evals.load_cases(self.evals_path)
        self.assertIsNone(cases)
        self.assertIn("daftar", error)

    # --- checks file ---

    def test_file_checks(self):
        Path(os.path.join(self.skill_dir, "out.txt")).write_text("status: ok\n", encoding="utf-8")
        ok = lambda check: run_evals.run_check(check, self.skill_dir, self.skill_dir, 5)

        self.assertEqual(ok({"type": "file_exists", "path": "out.txt"})[0], True)
        self.assertEqual(ok({"type": "file_exists", "path": "hilang.txt"})[0], False)
        self.assertEqual(ok({"type": "file_contains", "path": "out.txt", "text": "status: ok"})[0], True)
        self.assertEqual(ok({"type": "file_contains", "path": "out.txt", "text": "gagal"})[0], False)
        self.assertEqual(ok({"type": "not_contains", "path": "out.txt", "text": "gagal"})[0], True)
        self.assertEqual(ok({"type": "not_contains", "path": "out.txt", "text": "ok"})[0], False)

    def test_file_check_errors_are_explained(self):
        ok = lambda check: run_evals.run_check(check, self.skill_dir, self.skill_dir, 5)
        passed, detail = ok({"type": "file_contains", "path": "hilang.txt", "text": "x"})
        self.assertFalse(passed)
        self.assertIn("tidak ada", detail)
        passed, detail = ok({"type": "file_contains", "path": "hilang.txt"})
        self.assertFalse(passed)
        self.assertIn("tanpa 'text'", detail)
        passed, detail = ok({"type": "tidak-ada"})
        self.assertFalse(passed)
        self.assertIn("tidak dikenal", detail)

    def test_structure_without_command_uses_validator(self):
        self.write_skill_md()
        passed, detail = run_evals.run_check({"type": "structure"}, self.skill_dir, self.skill_dir, 5)
        self.assertTrue(passed, detail)

        Path(os.path.join(self.skill_dir, "SKILL.md")).write_text("# rusak\n", encoding="utf-8")
        passed, detail = run_evals.run_check({"type": "structure"}, self.skill_dir, self.skill_dir, 5)
        self.assertFalse(passed)
        self.assertIn("ERROR", detail)

    # --- checks berbasis perintah (subprocess dipalsukan) ---

    def test_structure_with_command_failure(self):
        run_evals.run_command = lambda command, cwd, timeout: (1, "ERROR nama salah\n", "")
        passed, detail = run_evals.run_check(
            {"type": "structure", "command": "python validate.py"}, self.skill_dir, self.skill_dir, 5
        )
        self.assertFalse(passed)
        self.assertIn("keluar 1", detail)
        self.assertIn("ERROR nama salah", detail)

    def test_probe_checks_exit_code_and_output(self):
        run_evals.run_command = lambda command, cwd, timeout: (0, "versi 2.4.1 siap\n", "")
        ok = lambda check: run_evals.run_check(check, self.skill_dir, self.skill_dir, 5)

        self.assertEqual(ok({"type": "probe", "command": "paket --version"})[0], True)
        self.assertEqual(
            ok({"type": "probe", "command": "paket -V", "stdout_contains": ["2.4.1"]})[0], True
        )
        passed, detail = ok({"type": "probe", "command": "paket -V", "stdout_contains": ["9.9"]})
        self.assertFalse(passed)
        self.assertIn("tidak memuat", detail)

        run_evals.run_command = lambda command, cwd, timeout: (3, "boom\n", "")
        passed, detail = ok({"type": "probe", "command": "paket", "expect_exit": 0})
        self.assertFalse(passed)
        self.assertIn("diharapkan 0", detail)
        self.assertEqual(ok({"type": "probe", "command": "paket", "expect_exit": 3})[0], True)

    def test_probe_timeout_and_missing_command(self):
        run_evals.run_command = lambda command, cwd, timeout: (None, "", "melewati batas 5 detik")
        passed, detail = run_evals.run_check(
            {"type": "probe", "command": "lambat"}, self.skill_dir, self.skill_dir, 5
        )
        self.assertFalse(passed)
        self.assertIn("batas", detail)

        passed, detail = run_evals.run_check({"type": "probe"}, self.skill_dir, self.skill_dir, 5)
        self.assertFalse(passed)
        self.assertIn("tanpa 'command'", detail)

    def test_run_command_with_fake_subprocess(self):
        """Jalur nyata run_command: perintah, cwd, timeout, dan keluaran bytes."""
        fake = FakeSubprocess(returncode=0, stdout=b"keluaran\n")
        original = run_evals.subprocess
        run_evals.subprocess = fake
        self.addCleanup(setattr, run_evals, "subprocess", original)

        run_evals.run_command = self._real_run
        code, output, problem = run_evals.run_command("paket --version", "/tmp", 7)
        self.assertEqual((code, problem), (0, ""))
        self.assertEqual(output, "keluaran\n")
        command, kwargs = fake.calls[0]
        self.assertEqual(command, "paket --version")
        self.assertEqual(kwargs["cwd"], "/tmp")
        self.assertEqual(kwargs["timeout"], 7)
        self.assertTrue(kwargs["shell"])

        fake.raise_exc = subprocess.TimeoutExpired("paket", 7)
        code, output, problem = run_evals.run_command("paket --version", "/tmp", 7)
        self.assertIsNone(code)
        self.assertIn("batas", problem)

        fake.raise_exc = OSError("emscripten does not support processes")
        code, output, problem = run_evals.run_command("paket", "/tmp", 7)
        self.assertIsNone(code)
        self.assertIn("gagal menjalankan", problem)

    # --- kasus, filter, laporan ---

    def test_case_without_checks_is_manual(self):
        result = run_evals.run_case({"query": "x", "skills": ["skill-a"]}, 1, self.skill_dir, ".", 5)
        self.assertEqual(result["status"], "manual")
        self.assertEqual(result["checks"], [])

    def test_case_aggregates_checks(self):
        Path(os.path.join(self.skill_dir, "a.txt")).write_text("ya\n", encoding="utf-8")
        case = {
            "query": "x",
            "checks": [
                {"type": "file_exists", "path": "a.txt"},
                {"type": "file_contains", "path": "a.txt", "text": "tidak"},
            ],
        }
        result = run_evals.run_case(case, 1, self.skill_dir, self.skill_dir, 5)
        self.assertEqual(result["status"], "gagal")
        self.assertEqual([c["passed"] for c in result["checks"]], [True, False])

    def test_filter_case_by_only(self):
        case = {"skills": ["skill-a"]}
        self.assertTrue(run_evals.filter_case(case, None, "lain"))
        self.assertTrue(run_evals.filter_case(case, "skill-a", "lain"))
        self.assertTrue(run_evals.filter_case(case, "skill-b", "skill-b"))
        self.assertFalse(run_evals.filter_case(case, "skill-b", "skill-a"))

    def test_main_reports_and_exit_code(self):
        self.write_skill_md()
        Path(os.path.join(self.skill_dir, "out.txt")).write_text("ok\n", encoding="utf-8")
        self.write_evals(
            [
                {"skills": ["skill-a"], "query": "lulus", "checks": [{"type": "file_exists", "path": "out.txt"}]},
                {"skills": ["skill-a"], "query": "gagal", "checks": [{"type": "file_exists", "path": "hilang"}]},
                {"skills": ["skill-a"], "query": "manual"},
            ]
        )
        code, out = run_quiet(
            run_evals.main, [self.skill_dir, "--cwd", self.skill_dir]
        )
        self.assertEqual(code, 1)
        self.assertIn("[LULUS] lulus", out)
        self.assertIn("[GAGAL] gagal", out)
        self.assertIn("[MANUAL] manual", out)
        self.assertIn("kasus: 3 | lulus: 1 | gagal: 1 | manual: 1", out)
        self.assertIn("check: 2 dijalankan | 1 gagal", out)

    def test_main_all_pass_exits_zero(self):
        self.write_skill_md()
        self.write_evals(
            [{"skills": ["skill-a"], "query": "ok", "checks": [{"type": "structure"}]}]
        )
        code, out = run_quiet(run_evals.main, [self.skill_dir, "--cwd", self.skill_dir])
        self.assertEqual(code, 0)
        self.assertIn("kasus: 1 | lulus: 1 | gagal: 0 | manual: 0", out)
        self.assertIn("check: 1 dijalankan | 0 gagal", out)

    def test_main_only_filter(self):
        self.write_skill_md()
        self.write_evals(
            [
                {"skills": ["skill-a"], "query": "punya a", "checks": [{"type": "structure"}]},
                {"skills": ["skill-b"], "query": "punya b", "checks": [{"type": "structure"}]},
            ]
        )
        code, out = run_quiet(
            run_evals.main, [self.skill_dir, "--cwd", self.skill_dir, "--only", "skill-b"]
        )
        self.assertEqual(code, 0)
        self.assertIn("punya b", out)
        self.assertNotIn("punya a", out)

    def test_main_selection_report(self):
        self.write_skill_md()
        self.write_evals(
            [
                {"skills": ["skill-a"], "query": "teruji", "should_trigger": True,
                 "checks": [{"type": "structure"}]},
                {"skills": ["skill-a"], "query": "belum", "should_trigger": False},
                {"skills": ["skill-a"], "query": "tanpa flag"},
            ]
        )
        code, out = run_quiet(
            run_evals.main, [self.skill_dir, "--cwd", self.skill_dir, "--selection"]
        )
        self.assertEqual(code, 0)
        self.assertIn("[TERUJI]", out)
        self.assertIn("[BELUM]", out)
        self.assertIn("ber- should_trigger: 2 | teruji mesin: 1 | belum teruji: 1", out)
        self.assertNotIn("tanpa flag", out)

    def test_main_json_output(self):
        self.write_skill_md()
        self.write_evals([{"skills": ["skill-a"], "query": "ok", "checks": [{"type": "structure"}]}])
        code, out = run_quiet(
            run_evals.main, [self.skill_dir, "--cwd", self.skill_dir, "--json"]
        )
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["groups"][0]["cases"][0]["status"], "lulus")
        self.assertEqual(payload["summary"]["checks_run"], 1)
        self.assertEqual(payload["summary"]["checks_failed"], 0)

    def test_main_reports_unreadable_evals(self):
        Path(self.evals_path).write_text("{rusak", encoding="utf-8")
        code, out = run_quiet(run_evals.main, [self.skill_dir, "--cwd", self.skill_dir])
        self.assertEqual(code, 1, "evals yang tidak terbaca harus menggagalkan jalannya eval")
        self.assertIn("tidak bisa membaca", out)
        self.assertIn("[GAGAL]", out)

    def test_main_without_any_evals(self):
        code, out = run_quiet(run_evals.main, [str(self.root), "--cwd", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("Tidak ada", out)

    def test_shipped_skill_cases_resolve(self):
        """Kasus di evals.json Skill ini menunjuk perintah dan check yang sah."""
        cases, error = run_evals.load_cases(str(SKILL_DIR / "evals" / "evals.json"))
        self.assertIsNone(error)
        self.assertTrue(cases)
        for case in cases:
            self.assertIn("skills", case)
            self.assertIn("query", case)
            self.assertIn("expected_behavior", case)
            for check in case.get("checks", []):
                self.assertIn(check["type"], run_evals.CHECK_TYPES)
            if "should_trigger" in case:
                self.assertIsInstance(case["should_trigger"], bool)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "memory.jsonl")

    def run_memory(self, *argv):
        return run_quiet(memory.main, ["--file", self.path] + list(argv))

    def records(self):
        return memory.read_records(self.path)[0]

    def remember(self, *args, **kwargs):
        argv = ["remember", "--id", kwargs.get("id", "env-python"),
                "--statement", kwargs.get("statement", "Proyek memakai Python 3.11"),
                "--confidence", kwargs.get("confidence", "C")]
        argv += list(kwargs.get("extra") or []) + list(args)
        return self.run_memory(*argv)

    # --- remember ---

    def test_remember_requires_source_for_strong_confidence(self):
        code, _ = self.remember(confidence="A")
        self.assertEqual(code, 2)
        self.assertEqual(self.records(), [])

    def test_remember_rejects_bad_id_and_empty_statement(self):
        code, _ = self.run_memory("remember", "--id", "Ada Spasi", "--statement", "x", "--confidence", "C")
        self.assertEqual(code, 2)
        code, _ = self.run_memory("remember", "--id", "ok", "--statement", "   ", "--confidence", "C")
        self.assertEqual(code, 2)

    def test_remember_writes_full_record(self):
        code, _ = self.remember(
            "--subject", "env:python", "--source", "python -V", "--ttl", "90",
            "--tag", "env", "--date", "2026-12-18",
        )
        self.assertEqual(code, 0)
        record = self.records()[0]
        self.assertEqual(record["id"], "env-python")
        self.assertEqual(record["subject"], "env:python")
        self.assertEqual(record["sources"], ["python -V"])
        self.assertEqual(record["ttl_days"], 90)
        self.assertEqual(record["tags"], ["env"])
        self.assertEqual(record["status"], "active")
        self.assertEqual(record["created"], "2026-12-18")
        self.assertIsNone(record["supersedes"])

    def test_remember_same_statement_refreshes_verification(self):
        self.remember(confidence="B", extra=["--source", "docs", "--date", "2026-01-01"])
        code, _ = self.remember(confidence="B", extra=["--source", "probe", "--date", "2026-06-01"])
        self.assertEqual(code, 0)
        rows = self.records()
        self.assertEqual(len(rows), 1, "fakta yang sama tidak boleh menjadi dua record")
        self.assertEqual(rows[0]["verified"], "2026-06-01")
        self.assertEqual(rows[0]["sources"], ["docs", "probe"])

    def test_remember_warns_about_credentials(self):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = memory.main(
                ["--file", self.path, "remember", "--id", "api", "--confidence", "C",
                 "--statement", "Kunci ada di .env sebagai API_KEY=x"]
            )
        self.assertEqual(code, 0)
        self.assertIn("kredensial", self.records()[0].get("warning", ""))
        self.assertIn("WARNING", err.getvalue())

    # --- konflik ---

    def test_stronger_fact_supersedes_older(self):
        self.remember(confidence="C")
        code, _ = self.remember(
            statement="Proyek memakai Python 3.12", confidence="A", extra=["--source", "python -V"]
        )
        self.assertEqual(code, 0)
        rows = self.records()
        self.assertEqual(len(rows), 2)
        old, new = rows
        self.assertEqual(old["status"], "superseded")
        self.assertEqual(old["superseded_by"], new["id"])
        self.assertEqual(new["supersedes"], "env-python")

        code, out = run_quiet(memory.main, ["--file", self.path, "recall"])
        self.assertIn("3.12", out)
        self.assertNotIn("3.11", out, "fakta yang sudah digantikan tidak boleh muncul di recall")

    def test_equal_confidence_becomes_disputed(self):
        self.remember(extra=["--source", "a"], confidence="C")
        code, _ = self.remember(statement="Proyek memakai Python 3.12",
                                extra=["--source", "b"], confidence="C")
        self.assertEqual(code, 0)
        rows = self.records()
        self.assertEqual([r["status"] for r in rows], ["disputed", "disputed"])
        code, out = run_quiet(memory.main, ["--file", self.path, "recall"])
        self.assertNotIn("3.", out, "record berselisih tidak boleh dipakai")

    def test_weaker_fact_is_rejected(self):
        self.remember(confidence="A", extra=["--source", "probe"], statement="Proyek memakai Python 3.11")
        code, err = run_quiet(
            memory.main,
            ["--file", self.path, "remember", "--id", "env-python",
             "--statement", "Proyek memakai Python 3.8", "--confidence", "U"],
        )
        self.assertEqual(code, 0)
        rows = self.records()
        self.assertEqual(len(rows), 1, "fakta lebih lemah tidak boleh menambah record")
        self.assertEqual(rows[0]["status"], "active")
        self.assertEqual(rows[0]["confidence"], "A")

    def test_same_id_different_subject_is_refused(self):
        self.remember(extra=["--subject", "env:python"])
        code, _ = self.remember(statement="Hal lain", extra=["--subject", "env:node"])
        self.assertEqual(code, 2)
        self.assertEqual(len(self.records()), 1)

    # --- supersede dan retract ---

    def test_supersede_explicit(self):
        self.remember(extra=["--subject", "env:python"], confidence="C")
        code, _ = self.run_memory(
            "supersede", "env-python", "--id", "env-python-2",
            "--statement", "Proyek memakai Python 3.12", "--confidence", "A",
            "--source", "python -V",
        )
        self.assertEqual(code, 0)
        rows = {r["id"]: r for r in self.records()}
        self.assertEqual(rows["env-python"]["status"], "superseded")
        self.assertEqual(rows["env-python-2"]["supersedes"], "env-python")
        self.assertEqual(rows["env-python-2"]["subject"], "env:python")

    def test_supersede_errors(self):
        self.remember(confidence="C")
        code, _ = self.run_memory("supersede", "tidak-ada", "--id", "x",
                                  "--statement", "x", "--confidence", "C")
        self.assertEqual(code, 2)
        code, _ = self.run_memory("supersede", "env-python", "--id", "env-python",
                                  "--statement", "x", "--confidence", "C")
        self.assertEqual(code, 2)

    def test_retract_restores_previous(self):
        self.remember(confidence="C")
        self.run_memory("supersede", "env-python", "--id", "env-python-2",
                        "--statement", "Proyek memakai Python 3.12", "--confidence", "A",
                        "--source", "python -V")
        code, _ = self.run_memory("retract", "env-python-2", "--note", "versi salah")
        self.assertEqual(code, 0)
        rows = {r["id"]: r for r in self.records()}
        self.assertEqual(rows["env-python-2"]["status"], "retracted")
        self.assertEqual(rows["env-python-2"]["note"], "versi salah")
        self.assertEqual(rows["env-python"]["status"], "active", "fakta lama dipulihkan")
        self.assertNotIn("superseded_by", rows["env-python"])

    def test_retract_unknown_id(self):
        code, _ = self.run_memory("retract", "tidak-ada")
        self.assertEqual(code, 2)

    # --- TTL ---

    def test_ttl_expiry(self):
        self.run_memory("remember", "--id", "kurs", "--statement", "Kurs 1 USD = 16000 IDR",
                        "--confidence", "B", "--source", "bank", "--ttl", "1",
                        "--date", "2026-01-01")
        record = self.records()[0]
        self.assertFalse(memory.is_fresh(record, date(2026, 1, 3)))
        self.assertTrue(memory.is_fresh(record, date(2026, 1, 2)))

    def test_null_ttl_never_expires(self):
        self.run_memory("remember", "--id", "pref", "--statement", "User suka jawaban singkat",
                        "--confidence", "B", "--source", "user", "--date", "2020-01-01")
        self.assertTrue(memory.is_fresh(self.records()[0], date(2030, 1, 1)))

    def test_recall_hides_stale_and_unproven(self):
        self.run_memory("remember", "--id", "lama", "--statement", "Versi runtime 3.10",
                        "--confidence", "B", "--source", "probe", "--ttl", "30",
                        "--date", "2020-01-01")
        self.run_memory("remember", "--id", "ragu", "--statement", "Sepertinya memakai uv",
                        "--confidence", "U", "--date", "2026-12-18")
        code, out = run_quiet(memory.main, ["--file", self.path, "recall"])
        self.assertEqual(code, 0)
        self.assertIn("Tidak ada record", out)

        code, out = run_quiet(memory.main, ["--file", self.path, "recall", "--include-stale"])
        self.assertIn("3.10", out)
        self.assertIn("uv", out)

    def test_recall_filters(self):
        self.run_memory("remember", "--id", "p", "--statement", "Python 3.11 di .venv",
                        "--subject", "env:python", "--confidence", "B", "--source", "probe",
                        "--tag", "python")
        self.run_memory("remember", "--id", "n", "--statement", "Node 20 dipakai untuk web",
                        "--subject", "env:node", "--confidence", "B", "--source", "probe")

        _, out = run_quiet(memory.main, ["--file", self.path, "recall", "--query", "python"])
        self.assertIn("3.11", out)
        self.assertNotIn("Node 20", out)

        _, out = run_quiet(memory.main, ["--file", self.path, "recall", "--subject", "env:node"])
        self.assertIn("Node 20", out)
        self.assertNotIn("3.11", out)

    def test_recall_max_age_overrides_ttl(self):
        self.run_memory("remember", "--id", "p", "--statement", "Python 3.11",
                        "--confidence", "B", "--source", "probe", "--ttl", "3650",
                        "--date", "2026-01-01")
        _, out = run_quiet(memory.main, ["--file", self.path, "recall", "--max-age", "1"])
        self.assertIn("Tidak ada record", out)
        _, out = run_quiet(memory.main, ["--file", self.path, "recall", "--max-age", "1000"])
        self.assertIn("Python 3.11", out)

    # --- export ---

    def test_export_shape(self):
        self.run_memory("remember", "--id", "p", "--statement", "Python 3.11 di .venv",
                        "--subject", "env:python", "--confidence", "B", "--source", "probe",
                        "--ttl", "90", "--tag", "python")
        self.run_memory("remember", "--id", "ragu", "--statement", "Mungkin pakai uv",
                        "--subject", "env:tool", "--confidence", "U")
        out_path = os.path.join(self.tmp.name, "export.jsonl")
        code, out = run_quiet(memory.main, ["--file", self.path, "export", "--out", out_path])
        self.assertEqual(code, 0)
        self.assertIn("1 record diekspor", out)

        with open(out_path, encoding="utf-8") as fh:
            lines = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(lines), 1, "keyakinan U tidak ikut diekspor")
        item = lines[0]
        self.assertEqual(item["id"], "p")
        self.assertTrue(item["text"].startswith("env:python - "))
        self.assertEqual(
            sorted(item["metadata"]),
            sorted(["id", "kind", "subject", "confidence", "verified", "ttl_days", "status", "tags"]),
        )
        self.assertEqual(item["metadata"]["ttl_days"], 90)

    def test_export_skips_inactive_and_stale(self):
        self.run_memory("remember", "--id", "lama", "--statement", "Versi 3.10",
                        "--confidence", "B", "--source", "probe",
                        "--date", "2020-01-01", "--ttl", "5")
        code, out = run_quiet(memory.main, ["--file", self.path, "export"])
        self.assertEqual(code, 0)
        self.assertIn("Tidak ada record", out)

    def test_export_to_stdout(self):
        self.run_memory("remember", "--id", "p", "--statement", "Python 3.11",
                        "--confidence", "B", "--source", "probe")
        code, out = run_quiet(memory.main, ["--file", self.path, "export"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.strip())["id"], "p")

    # --- list dan audit ---

    def test_list_filters_and_limit(self):
        for index in range(3):
            self.run_memory("remember", "--id", "cat-%d" % index, "--statement", "Fakta %d" % index,
                            "--subject", "a" if index == 2 else "b", "--confidence", "C")
        _, out = run_quiet(memory.main, ["--file", self.path, "list", "--subject", "a"])
        self.assertIn("Fakta 2", out)
        self.assertNotIn("Fakta 0", out)
        _, out = run_quiet(memory.main, ["--file", self.path, "list", "--limit", "1"])
        self.assertIn("1 dari 3 record", out)

    def test_audit_finds_problems(self):
        self.run_memory("remember", "--id", "lama", "--statement", "Versi 3.10",
                        "--confidence", "B", "--source", "probe",
                        "--date", "2020-01-01", "--ttl", "5")
        self.run_memory("remember", "--id", "ragu", "--statement", "Mungkin uv",
                        "--confidence", "U")
        self.run_memory("remember", "--id", "tanpa-sumber", "--statement", "Entah",
                        "--confidence", "C")
        self.run_memory("remember", "--id", "d", "--statement", "Nilai X", "--confidence", "C",
                        "--subject", "konflik")
        self.run_memory("remember", "--id", "d", "--statement", "Nilai Y", "--confidence", "C",
                        "--subject", "konflik")

        code, out = run_quiet(memory.main, ["--file", self.path, "audit", "--max-age", "30"])
        self.assertEqual(code, 1, "audit dengan temuan keluar dengan kode 1")
        self.assertIn("Kedaluwarsa", out)
        self.assertIn("Belum terbukti", out)
        self.assertIn("Berselisih", out)
        self.assertIn("tanpa-sumber", out)
        self.assertIn("subject 'konflik'", out)

    def test_audit_clean_exits_zero(self):
        self.run_memory("remember", "--id", "p", "--statement", "Python 3.11",
                        "--confidence", "B", "--source", "probe")
        code, out = run_quiet(memory.main, ["--file", self.path, "audit", "--max-age", "30"])
        self.assertEqual(code, 0)
        self.assertIn("temuan audit: 0", out)

    # --- ketahanan berkas ---

    def test_corrupt_line_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write('{"id": "ok", "statement": "x", "confidence": "C", "status": "active"}\n')
            fh.write("bukan json\n")
            fh.write('{"statement": "tanpa id"}\n')
        rows, index = memory.read_records(self.path)
        self.assertEqual(len(rows), 1)
        self.assertIn("ok", index)

    def test_slugify(self):
        self.assertEqual(memory.slugify("Env: Python Toolchain!"), "env:-python-toolchain")
        self.assertEqual(memory.slugify(""), "")


class DistillTests(unittest.TestCase):
    DESCRIPTION = "Mengekspor data lewat API. Gunakan saat menangani ekspor."

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.notes = os.path.join(self.root, "catatan.md")

    def write_notes(self, text):
        with open(self.notes, "w", encoding="utf-8") as fh:
            fh.write(text)
        return self.notes

    def run_distill(self, *extra, name="Ekspor Data"):
        argv = [self.notes, "--name", name, "--description", self.DESCRIPTION, "--dir", self.root]
        return run_quiet(distill.main, argv + list(extra))

    def skill_path(self, name="ekspor-data"):
        return os.path.join(self.root, name, "SKILL.md")

    def read_skill(self, name="ekspor-data"):
        with open(self.skill_path(name), encoding="utf-8") as fh:
            return fh.read()

    def test_session_notes_fill_three_sections(self):
        self.write_notes(
            "# Sesi 2026-12-18\n"
            "langkah: 1. Pasang paket\n"
            "langkah: Jalankan perintah ekspor\n"
            "perintah: python -m pytest -q\n"
            "perintah: curl -s https://example.test/health\n"
            "perintah: python -m pytest -q\n"
            'gagal: "404 di /export" | endpoint salah | pakai /exports\n'
            "catatan bebas yang tidak berpenanda\n"
        )
        code, out = self.run_distill()
        self.assertEqual(code, 0)
        self.assertIn("[OK]", out)

        text = self.read_skill()
        self.assertIn("# Ekspor Data", text)
        self.assertIn("1. Pasang paket\n2. Jalankan perintah ekspor\n", text)
        self.assertNotIn("1. 1. Pasang paket", text)
        self.assertEqual(text.count("python -m pytest -q"), 1, "perintah berulang disaring")
        self.assertIn("curl -s https://example.test/health", text)
        self.assertIn("| Gejala | Penyebab | Tindakan |", text)
        self.assertIn('| "404 di /export" | endpoint salah | pakai /exports |', text)
        self.assertIn("<Apa yang dilakukan skill ini", text, "bagian riset tidak diisi karangan")
        self.assertIn("Status: draft", text)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "ekspor-data", "evals", "evals.json")))

        _, meta, errors, warnings = validate_skill.validate(os.path.join(self.root, "ekspor-data"))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(meta["name"], "ekspor-data")

    def test_command_list_fills_verification_only(self):
        self.write_notes(
            "# daftar perintah yang berhasil\n"
            "curl -s https://example.test/health\n"
            "python -m pytest -q\n"
            "\n"
            "curl -s https://example.test/health\n"
        )
        code, out = self.run_distill()
        self.assertEqual(code, 0)
        self.assertIn("masih berisi placeholder: Langkah", out)
        text = self.read_skill()
        self.assertIn("```\ncurl -s https://example.test/health\npython -m pytest -q\n```", text)
        self.assertEqual(text.count("curl -s https://example.test/health"), 1)
        self.assertIn("<Langkah pertama.", text)
        self.assertIn("| <pesan error> | <penyebab> | <perbaikan> |", text)

    def test_parse_notes_reports_markers(self):
        parsed, problems = distill.parse_notes(
            "- Langkah: Bullet langkah\n"
            "PERINTAH: jalankan ini\n"
            "gagal: hanya gejala\n"
        )
        self.assertEqual(problems, [])
        self.assertEqual(parsed["mode"], "catatan")
        self.assertEqual(parsed["steps"], ["Bullet langkah"])
        self.assertEqual(parsed["commands"], ["jalankan ini"])
        self.assertEqual(parsed["failures"], [("hanya gejala", "-", "-")])

    def test_parse_notes_rejects_empty_marker_and_extra_columns(self):
        _, problems = distill.parse_notes("langkah:\n")
        self.assertTrue(any("tanpa isi" in p for p in problems))
        _, problems = distill.parse_notes("gagal: a | b | c | d\n")
        self.assertTrue(any("paling banyak tiga kolom" in p for p in problems))
        _, problems = distill.parse_notes("gagal:  | b | c\n")
        self.assertTrue(any("tanpa gejala" in p for p in problems))

    def test_bad_notes_exit_two_and_create_nothing(self):
        self.write_notes("langkah:\n")
        code, _ = self.run_distill()
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.root, "ekspor-data")))

        self.write_notes("# hanya komentar\n\n")
        code, _ = self.run_distill()
        self.assertEqual(code, 2)

        os.remove(self.notes)
        code, _ = self.run_distill()
        self.assertEqual(code, 2)

    def test_dry_run_writes_nothing_and_prints_draft(self):
        self.write_notes("langkah: Pasang paket\nperintah: python -m pytest -q\n")
        code, out = self.run_distill("--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("belum ditulis", out)
        self.assertIn("1. Pasang paket", out)
        self.assertIn("python -m pytest -q", out)
        self.assertFalse(os.path.exists(os.path.join(self.root, "ekspor-data")))

    def test_refuses_overwrite_without_force(self):
        self.write_notes("langkah: Pasang paket\n")
        code, _ = self.run_distill()
        self.assertEqual(code, 0)
        first = self.read_skill()
        code, _ = self.run_distill()
        self.assertEqual(code, 2)
        self.assertEqual(self.read_skill(), first)

        self.write_notes("langkah: Langkah baru\n")
        code, _ = self.run_distill("--force")
        self.assertEqual(code, 0)
        self.assertIn("1. Langkah baru", self.read_skill())

    def test_rejects_bad_skill_name_like_scaffold(self):
        self.write_notes("langkah: Pasang paket\n")
        code, _ = self.run_distill(name="claude-helper")
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.root, "claude-helper")))

    def test_failure_row_keeps_three_columns(self):
        self.write_notes("gagal: error 403 | token kedaluwarsa | muat ulang token\n")
        code, _ = self.run_distill()
        self.assertEqual(code, 0)
        self.assertIn("| error 403 | token kedaluwarsa | muat ulang token |", self.read_skill())


class SkillIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.library = os.path.join(self.tmp.name, "skills")
        os.makedirs(self.library)

    def write_skill(self, folder, name=None, description=""):
        path = os.path.join(self.library, folder, "SKILL.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        text = "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
            name or folder,
            description,
            folder.title(),
        )
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_index(self, *extra):
        return run_quiet(skill_index.main, [self.library] + list(extra))

    def write_sample_library(self):
        self.write_skill(
            "memproses-pdf",
            description=(
                "Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabungkan dokumen. "
                "Gunakan saat menangani berkas PDF atau saat user menyebut PDF, formulir, "
                "atau ekstraksi dokumen."
            ),
        )
        self.write_skill(
            "mengolah-pdf",
            description=(
                "Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabungkan halaman. "
                "Gunakan saat menangani berkas PDF atau saat user menyebut PDF, formulir, "
                "atau ekstraksi dokumen."
            ),
        )
        self.write_skill(
            "membaca-email",
            description=(
                "Membaca kotak masuk Gmail, menyaring pesan, dan menandai email penting. "
                "Gunakan saat user menyebut email, kotak masuk, atau Gmail."
            ),
        )
        self.write_skill(
            "mengirim-email",
            description=(
                "Mengirim email lewat Gmail dengan lampiran dan jadwal kirim. "
                "Gunakan saat user menyebut pesan, email, kotak masuk, atau Gmail."
            ),
        )
        self.write_skill(
            "kompres-pdf",
            description=(
                "Mengompres PDF ke ukuran kecil. Gunakan saat berkas terlalu besar."
            ),
        )

    # --- tabel dan pembacaan ---

    def test_table_lists_names_and_descriptions(self):
        self.write_sample_library()
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("NAMA", out)
        self.assertIn("DESKRIPSI", out)
        self.assertIn("memproses-pdf", out)
        self.assertIn("Mengekstrak teks dan tabel dari PDF", out)
        self.assertIn("kompres-pdf", out)
        self.assertIn("Skill: 5", out)

    def test_reads_only_directories_with_skill_md(self):
        self.write_sample_library()
        os.makedirs(os.path.join(self.library, "kosong"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")
        skills = skill_index.read_skills(self.library)
        self.assertEqual(
            sorted(skill["name"] for skill in skills),
            ["kompres-pdf", "membaca-email", "memproses-pdf", "mengirim-email", "mengolah-pdf"],
        )

    def test_skill_without_frontmatter_uses_folder_name(self):
        os.makedirs(os.path.join(self.library, "polos"))
        with open(os.path.join(self.library, "polos", "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("# Tanpa frontmatter\n")
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("polos", out)
        self.assertIn("(deskripsi kosong)", out)

    def test_long_description_is_trimmed_in_table(self):
        long_text = "Mengolah arsip " + "x" * 200
        self.write_skill("arsip", description=long_text)
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("...", out)
        self.assertNotIn(long_text, out)
        self.assertIn("Mengolah arsip", out)

    def test_missing_library_and_empty_library(self):
        code, _ = run_quiet(skill_index.main, [os.path.join(self.tmp.name, "tidak-ada")])
        self.assertEqual(code, 2)
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

    # --- deteksi pasangan ---

    def test_keywords_drop_common_description_words(self):
        self.assertEqual(
            skill_index.keywords("Gunakan saat user menyebut PDF dan tabel"), {"pdf", "tabel"}
        )
        self.assertEqual(skill_index.keywords(""), set())

    def test_similar_pairs_labels_and_suggestions(self):
        self.write_sample_library()
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("[GABUNG] memproses-pdf <-> mengolah-pdf", out)
        self.assertIn("[SEMPIT] membaca-email <-> mengirim-email", out)
        self.assertNotIn("kompres-pdf <->", out)
        self.assertIn("kata kunci sama:", out)
        self.assertIn('memproses-pdf: "Gunakan saat menangani memproses."', out)
        self.assertIn('mengolah-pdf: "Gunakan saat menangani halaman, mengolah."', out)
        self.assertIn(
            "Skill: 5 | pasangan mirip: 2 | kandidat gabung: 1 | kandidat sempit: 1", out
        )

    def test_pair_without_unique_keywords_gets_fallback_sentence(self):
        self.write_skill(
            "bersih-cache",
            description="Membersihkan cache build dan temp. Gunakan saat build lambat.",
        )
        self.write_skill("cache-build", description="Membersihkan cache build.")
        pairs = skill_index.similar_pairs(skill_index.read_skills(self.library))
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]["label"], "SEMPIT")
        self.assertEqual(pairs[0]["unique_b"], [])
        sentence = skill_index.distinguishing_sentence(
            pairs[0]["a"], pairs[0]["unique_b"]
        )
        self.assertIn('tidak disebut "bersih-cache"', sentence)

        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("cache-build: sebut pemicu khas yang tidak disebut", out)

    def test_unrelated_skills_report_no_pairs(self):
        self.write_skill(
            "ejaan-email",
            description="Memeriksa ejaan email keluar. Gunakan saat email dikirim.",
        )
        self.write_skill(
            "hitung-invoice",
            description="Menjumlah invoice vendor ke rupiah. Gunakan saat invoice masuk.",
        )
        code, out = self.run_index()
        self.assertEqual(code, 0)
        self.assertIn("== Pasangan mirip (0)", out)
        self.assertIn("tidak ada", out)
        self.assertIn("pasangan mirip: 0", out)


class ExamplesTests(unittest.TestCase):
    def example_dirs(self):
        return sorted(
            path for path in EXAMPLES_DIR.iterdir()
            if path.is_dir() and (path / "SKILL.md").is_file()
        )

    def test_example_skills_are_valid(self):
        dirs = self.example_dirs()
        self.assertGreaterEqual(len(dirs), 1, "examples/ harus berisi minimal satu Skill")
        for path in dirs:
            _, meta, errors, warnings = validate_skill.validate(str(path))
            self.assertEqual(errors, [], "%s: %s" % (path.name, errors))
            self.assertEqual(warnings, [], "%s: %s" % (path.name, warnings))
            self.assertEqual(meta["name"], path.name)

    def test_example_skills_have_reference_evals_and_sources(self):
        for path in self.example_dirs():
            self.assertTrue(
                (path / "reference").is_dir(), "%s harus punya reference/" % path.name
            )
            self.assertTrue(
                os.path.isfile(os.path.join(str(path), "evals", "evals.json")),
                "%s harus punya evals/evals.json" % path.name,
            )
            text = (path / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("## Sumber", text)
            self.assertNotIn("<klaim>", text, "tabel Sumber harus terisi")
            self.assertNotIn("<URL/sumber primer>", text)

    def test_example_evals_use_known_checks(self):
        for path in self.example_dirs():
            cases, error = run_evals.load_cases(
                os.path.join(str(path), "evals", "evals.json")
            )
            self.assertIsNone(error)
            self.assertTrue(cases)
            for case in cases:
                self.assertIn(path.name, case["skills"])
                self.assertIn("query", case)
                self.assertIn("expected_behavior", case)
                for check in case.get("checks", []):
                    self.assertIn(check["type"], run_evals.CHECK_TYPES)


class PromoteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "skills")
        self.ledger = os.path.join(self.tmp.name, "ledger.jsonl")
        self.skill_dir = os.path.join(self.root, "contoh-skill")
        os.makedirs(os.path.join(self.skill_dir, "evals"))

    def write_skill(self, status="draft", sumber_row=None, evals=None, extra=""):
        if sumber_row is None:
            sumber_row = "| Klaim X terbukti | https://docs.example/x | 2026-12-18 | 1.0 | B |"
        text = (
            "---\nname: contoh-skill\ndescription: Mengolah X. Gunakan saat X.\n---\n\n"
            "# Contoh Skill\n\n## Langkah\n\n1. Lakukan X.\n\n## Sumber\n\n"
            "| Klaim | Sumber | Tanggal | Versi | Keyakinan |\n|---|---|---|---|---|\n"
            "%s\n\nStatus: %s\n%s" % (sumber_row, status, extra)
        )
        self.write_skill_text(text)
        if evals is None:
            evals = [{
                "skills": ["contoh-skill"],
                "query": "x",
                "expected_behavior": ["y"],
                "checks": [{"type": "structure"}],
            }]
        with open(os.path.join(self.skill_dir, "evals", "evals.json"), "w", encoding="utf-8") as fh:
            json.dump(evals, fh)

    def write_skill_text(self, text):
        with open(os.path.join(self.skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(text)

    def read_skill(self):
        with open(os.path.join(self.skill_dir, "SKILL.md"), encoding="utf-8") as fh:
            return fh.read()

    def run_promote(self, *extra):
        argv = [
            self.skill_dir, "--file", self.ledger, "--cwd", self.root, "--date", "2026-12-18",
        ]
        return run_quiet(promote.main, argv + list(extra))

    def ledger_entries(self):
        if not os.path.isfile(self.ledger):
            return []
        return ledger.read_entries(self.ledger)

    # --- promosi yang lolos ---

    def test_draft_becomes_trial_and_ledger_gets_entry(self):
        self.write_skill(status="draft")
        code, out = self.run_promote()
        self.assertEqual(code, 0)
        self.assertIn("status: draft -> trial", out)
        self.assertIn("Dipromosikan: contoh-skill draft -> trial", out)
        text = self.read_skill()
        self.assertIn("Status: trial", text)
        self.assertNotIn("Status: draft", text)

        entries = self.ledger_entries()
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry["id"], 1)
        self.assertEqual(entry["v"], 1)
        self.assertEqual(entry["target"], "contoh-skill")
        self.assertEqual(entry["decision"], "skill")
        self.assertEqual(entry["confidence"], "A")
        self.assertEqual(entry["verified"], "2026-12-18")
        self.assertEqual(entry["date"], "2026-12-18")
        self.assertTrue(entry["sources"])
        self.assertIn("draft -> trial", entry["note"])

    def test_trial_becomes_stable_and_ids_increment(self):
        self.write_skill(status="draft")
        self.run_promote()
        code, out = self.run_promote()
        self.assertEqual(code, 0)
        self.assertIn("status: trial -> stable", out)
        self.assertIn("Status: stable", self.read_skill())
        entries = self.ledger_entries()
        self.assertEqual([entry["id"] for entry in entries], [1, 2])
        self.assertEqual(entries[1]["decision"], "patch")
        self.assertEqual(entries[0]["decision"], "skill")

    def test_manual_only_evals_use_lower_confidence(self):
        self.write_skill(
            status="draft",
            evals=[{"skills": ["contoh-skill"], "query": "x", "expected_behavior": ["y"]}],
        )
        code, out = self.run_promote()
        self.assertEqual(code, 0)
        self.assertIn("0 check dijalankan | 0 gagal", out)
        self.assertEqual(self.ledger_entries()[0]["confidence"], "B")

    def test_stable_is_not_bumped(self):
        self.write_skill(status="stable")
        code, out = self.run_promote()
        self.assertEqual(code, 0)
        self.assertIn("sudah stable", out)
        self.assertIn("Status: stable", self.read_skill())
        self.assertEqual(self.ledger_entries(), [])

    # --- penghalang ---

    def test_placeholder_sumber_and_missing_evals_json_block(self):
        self.write_skill(
            status="draft",
            sumber_row="| <klaim> | <URL/sumber primer> | <YYYY-MM-DD> | <versi> | <A/B/C/U> |",
        )
        os.remove(os.path.join(self.skill_dir, "evals", "evals.json"))
        before = self.read_skill()
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("[GAGAL] evals/evals.json tidak ada", out)
        self.assertIn("[GAGAL] tabel '## Sumber' belum terisi", out)
        self.assertIn("Tidak ada yang diubah.", out)
        self.assertEqual(self.read_skill(), before)
        self.assertEqual(self.ledger_entries(), [])

    def test_missing_evals_dir_blocks(self):
        self.write_skill(status="draft")
        os.remove(os.path.join(self.skill_dir, "evals", "evals.json"))
        os.rmdir(os.path.join(self.skill_dir, "evals"))
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("[GAGAL] evals/ tidak ada", out)
        self.assertIn("WARNING", out)
        self.assertEqual(self.ledger_entries(), [])

    def test_failed_check_blocks_promotion(self):
        self.write_skill(
            status="draft",
            evals=[{
                "skills": ["contoh-skill"],
                "query": "x",
                "expected_behavior": ["y"],
                "checks": [{"type": "file_exists", "path": "tidak-ada.txt"}],
            }],
        )
        before = self.read_skill()
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("[GAGAL] check gagal di kasus 1", out)
        self.assertIn("file_exists", out)
        self.assertEqual(self.read_skill(), before)
        self.assertEqual(self.ledger_entries(), [])

    def test_validation_warning_blocks(self):
        self.write_skill(status="draft")
        text = self.read_skill().replace(
            "## Langkah", "Lihat [detail](reference/hilang.md).\n\n## Langkah"
        )
        self.write_skill_text(text)
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("validasi: WARNING tautan rusak", out)
        self.assertIn("Status: draft", self.read_skill())

    def test_missing_sumber_section_blocks(self):
        self.write_skill(status="draft")
        text = self.read_skill()
        start = text.index("## Sumber")
        self.write_skill_text(text[:start] + "\nStatus: draft\n")
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("validasi: WARNING tidak ada bagian '## Sumber'", out)
        self.assertIn("[GAGAL] bagian '## Sumber' tidak ada", out)
        self.assertIn("Status: draft", self.read_skill())

    def test_missing_status_line_blocks(self):
        self.write_skill(status="draft")
        self.write_skill_text(self.read_skill().replace("Status: draft\n", ""))
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("baris 'Status:' tidak ditemukan", out)

    def test_unknown_status_blocks(self):
        self.write_skill(status="beta")
        code, out = self.run_promote()
        self.assertEqual(code, 1)
        self.assertIn("status tidak dikenal: 'beta'", out)
        self.assertIn("Status: beta", self.read_skill())

    def test_invalid_directory(self):
        code, _ = run_quiet(promote.main, [os.path.join(self.tmp.name, "tidak-ada")])
        self.assertEqual(code, 2)

    # --- parsing sumber ---

    def test_filled_sumber_rows_parsing(self):
        text = (
            "## Sumber\n\n"
            "| Klaim | Sumber | Tanggal | Versi | Keyakinan |\n"
            "|---|---|---|---|---|\n"
            "| Klaim X | https://docs.example/x | 2026-12-18 | 1.0 | B |\n"
            "| <klaim> | <URL/sumber primer> | <YYYY-MM-DD> | <versi> | <A/B/C/U> |\n"
        )
        rows, filled = promote.filled_sumber_rows(text)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(filled), 1)
        self.assertIn("https://docs.example/x", filled[0][1])
        self.assertIsNone(promote.sumber_rows("# Tanpa bagian sumber\n"))
        _, none_filled = promote.filled_sumber_rows("# Tanpa bagian sumber\n")
        self.assertEqual(none_filled, [])


class SkillHistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.snapshots = os.path.join(self.root, "snapshots")
        self.skill_dir = os.path.join(self.root, "skills", "contoh-skill")
        os.makedirs(os.path.join(self.skill_dir, "reference"))
        os.makedirs(os.path.join(self.skill_dir, "evals"))
        self.write("SKILL.md", "---\nname: contoh-skill\n---\n\n# Versi satu\n")
        self.write("reference/kuirk.md", "isi referensi satu\n")
        self.write("evals/evals.json", "[]\n")
        self.write("catatan.txt", "bukan bagian Skill\n")

    def write(self, rel, text):
        path = os.path.join(self.skill_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, rel):
        with open(os.path.join(self.skill_dir, rel), encoding="utf-8") as fh:
            return fh.read()

    def run_history(self, *argv):
        return run_quiet(skill_history.main, ["--snapshots", self.snapshots] + list(argv))

    def snapshot(self, note=None):
        argv = ["snapshot", self.skill_dir]
        if note:
            argv += ["--note", note]
        return self.run_history(*argv)

    def metas(self):
        return skill_history.list_snapshots(self.snapshots, "contoh-skill")

    def meta_id(self, note):
        for meta in self.metas():
            if meta["note"] == note:
                return meta["id"]
        self.fail("potret dengan catatan %r tidak ditemukan" % note)

    # --- potret ---

    def test_snapshot_copies_skill_reference_and_evals(self):
        code, out = self.snapshot("sebelum patch timeout")
        self.assertEqual(code, 0)
        self.assertIn("Potret dibuat: contoh-skill", out)
        self.assertIn("sebelum patch timeout", out)

        metas = self.metas()
        self.assertEqual(len(metas), 1)
        meta = metas[0]
        self.assertEqual(meta["skill"], "contoh-skill")
        self.assertEqual(meta["note"], "sebelum patch timeout")
        self.assertEqual(sorted(meta["items"]), ["SKILL.md", "evals", "reference"])
        self.assertEqual(
            sorted(meta["files"]),
            ["SKILL.md", "evals/evals.json", "reference/kuirk.md"],
        )

        snap_dir = os.path.join(self.snapshots, "contoh-skill", meta["id"])
        self.assertTrue(os.path.isfile(os.path.join(snap_dir, "SKILL.md")))
        self.assertTrue(os.path.isfile(os.path.join(snap_dir, "reference", "kuirk.md")))
        self.assertTrue(os.path.isfile(os.path.join(snap_dir, "evals", "evals.json")))
        self.assertFalse(
            os.path.exists(os.path.join(snap_dir, "catatan.txt")),
            "berkas di luar SKILL.md/reference/evals/ tidak ikut dipotret",
        )
        self.assertTrue(os.path.isfile(os.path.join(snap_dir, "meta.json")))

    def test_snapshot_without_note_has_empty_note(self):
        code, out = self.snapshot()
        self.assertEqual(code, 0)
        meta = self.metas()[0]
        self.assertEqual(meta["note"], "")
        self.assertNotIn("catatan:", out)

    def test_two_snapshots_get_distinct_ids(self):
        self.assertEqual(self.snapshot("pertama")[0], 0)
        self.assertEqual(self.snapshot("kedua")[0], 0)
        metas = self.metas()
        self.assertEqual(len(metas), 2)
        self.assertEqual(len({meta["id"] for meta in metas}), 2)

    def test_snapshot_rejects_missing_skill(self):
        code, _ = self.run_history("snapshot", os.path.join(self.root, "tidak-ada"))
        self.assertEqual(code, 2)
        kosong = os.path.join(self.root, "kotak")
        os.makedirs(kosong)
        code, _ = self.run_history("snapshot", kosong)
        self.assertEqual(code, 2)

    # --- daftar ---

    def test_list_shows_time_and_note(self):
        self.snapshot("sebelum patch")
        code, out = self.run_history("list", self.skill_dir)
        self.assertEqual(code, 0)
        self.assertIn("== Potret contoh-skill (1)", out)
        self.assertIn("sebelum patch", out)
        meta = self.metas()[0]
        self.assertIn(meta["id"], out)
        self.assertIn(meta["created"], out)
        self.assertIn("berkas: SKILL.md, reference/kuirk.md, evals/evals.json", out)

    def test_list_without_snapshots(self):
        code, out = self.run_history("list", self.skill_dir)
        self.assertEqual(code, 0)
        self.assertIn("Belum ada potret", out)

    # --- pemulihan ---

    def test_restore_rolls_back_patch_and_keeps_other_snapshots(self):
        self.assertEqual(self.snapshot("versi satu")[0], 0)
        self.write("SKILL.md", "---\nname: contoh-skill\n---\n\n# Versi dua\n")
        self.write("evals/baru.json", "[]\n")
        self.assertEqual(self.snapshot("versi dua")[0], 0)

        first_id = self.meta_id("versi satu")
        second_id = self.meta_id("versi dua")

        code, out = self.run_history("restore", self.skill_dir, first_id)
        self.assertEqual(code, 0)
        self.assertIn("Dipulihkan: contoh-skill dari potret [%s]" % first_id, out)
        self.assertIn("# Versi satu", self.read("SKILL.md"))
        self.assertEqual(self.read("evals/evals.json"), "[]\n")
        self.assertFalse(os.path.exists(os.path.join(self.skill_dir, "evals", "baru.json")))
        self.assertTrue(os.path.isfile(os.path.join(self.skill_dir, "catatan.txt")))

        second_dir = os.path.join(self.snapshots, "contoh-skill", second_id)
        with open(os.path.join(second_dir, "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("# Versi dua", fh.read())
        self.assertTrue(os.path.isfile(os.path.join(second_dir, "evals", "baru.json")))
        self.assertFalse(os.path.exists(os.path.join(second_dir, "evals", "hilang.json")))

    def test_restore_removes_items_absent_from_snapshot(self):
        os.remove(os.path.join(self.skill_dir, "reference", "kuirk.md"))
        os.rmdir(os.path.join(self.skill_dir, "reference"))
        self.assertEqual(self.snapshot("tanpa referensi")[0], 0)
        self.write("reference/baru.md", "ditambah setelah potret\n")

        code, out = self.run_history("restore", self.skill_dir, self.meta_id("tanpa referensi"))
        self.assertEqual(code, 0)
        self.assertIn("item: SKILL.md, evals", out)
        self.assertFalse(os.path.exists(os.path.join(self.skill_dir, "reference")))
        self.assertTrue(os.path.isfile(os.path.join(self.skill_dir, "evals", "evals.json")))

    def test_restore_unknown_id(self):
        self.assertEqual(self.snapshot("versi satu")[0], 0)
        code, _ = self.run_history("restore", self.skill_dir, "tidak-ada")
        self.assertEqual(code, 2)

        code, _ = self.run_history("restore", os.path.join(self.root, "tidak-ada"), "x")
        self.assertEqual(code, 2)


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def add(self, gap, decision, date, target=None, confidence="C", source=None):
        argv = [
            "--file", self.path, "add", "--gap", gap, "--decision", decision,
            "--date", date, "--confidence", confidence,
        ]
        if target:
            argv += ["--target", target]
        if source:
            argv += ["--source", source]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0, "gagal menambah catatan uji: %s" % gap)

    def run_progress(self, *extra):
        return run_quiet(progress.main, ["--file", self.path] + list(extra))

    # --- rekap per bulan ---

    def test_monthly_recap_shows_gaps_counts_and_changed(self):
        self.add("nama parameter timeout SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("versi Python proyek", "memory", "2026-11-20",
                 target="env:python", confidence="C")
        self.add("endpoint ekspor berubah", "patch", "2026-12-02",
                 target="pakai-sdk-x", confidence="A", source="probe")
        self.add("membaca PDF hasil scan", "skill", "2026-12-10",
                 target="baca-pdf-scan", confidence="B", source="docs")
        self.add("sesuatu sekali pakai", "none", "2026-12-11", confidence="U")

        code, out = self.run_progress()
        self.assertEqual(code, 0)
        self.assertIn("== 2026-11 (2 catatan)", out)
        self.assertIn("== 2026-12 (3 catatan)", out)
        self.assertIn("- nama parameter timeout SDK X  [skill -> pakai-sdk-x]", out)
        self.assertIn("- endpoint ekspor berubah  [patch -> pakai-sdk-x]", out)
        self.assertIn("- sesuatu sekali pakai  [none -> -]", out)
        self.assertIn("Ringkasan: 5 catatan di 2 bulan", out)

        november = out.split("== 2026-11")[1].split("== 2026-12")[0]
        december = out.split("== 2026-12")[1]
        self.assertIn("keputusan: skill=1 | patch=0 | memory=1 | none=0", november)
        self.assertIn("keyakinan: A=0 | B=1 | C=1 | U=0", november)
        self.assertIn("Skill yang targetnya berubah: -", november)
        self.assertIn("keputusan: skill=1 | patch=1 | memory=0 | none=1", december)
        self.assertIn("keyakinan: A=1 | B=1 | C=0 | U=1", december)
        self.assertIn("Skill yang targetnya berubah: pakai-sdk-x", december)

    def test_target_seen_in_earlier_month_counts_as_changed(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("pakai SDK X lagi", "skill", "2026-12-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        code, out = self.run_progress("--month", "2026-12")
        self.assertEqual(code, 0)
        self.assertIn("Skill yang targetnya berubah: pakai-sdk-x", out)

    def test_memory_targets_are_not_changed_skills(self):
        self.add("versi Python proyek", "memory", "2026-11-01",
                 target="env:python", confidence="C")
        self.add("versi Python proyek lagi", "memory", "2026-12-01",
                 target="env:python", confidence="C")
        code, out = self.run_progress()
        self.assertEqual(code, 0)
        self.assertIn("Skill yang targetnya berubah: -", out)

    # --- filter dan ketahanan ---

    def test_month_filter_prints_only_that_month(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("baca PDF", "skill", "2026-12-05",
                 target="baca-pdf", confidence="B", source="docs")

        code, out = self.run_progress("--month", "2026-12")
        self.assertEqual(code, 0)
        self.assertIn("== 2026-12 (1 catatan)", out)
        self.assertNotIn("2026-11", out)
        self.assertIn("Ringkasan: 1 catatan di 1 bulan", out)

        code, out = self.run_progress("--month", "2026-10")
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan untuk bulan 2026-10", out)

        code, _ = self.run_progress("--month", "2026-12-01")
        self.assertEqual(code, 2)

    def test_empty_ledger(self):
        code, out = self.run_progress()
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

    def test_entries_without_date_are_grouped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "gap": "tanpa tanggal", "decision": "skill", '
                '"target": "x", "confidence": "C"}\n'
            )
        code, out = self.run_progress()
        self.assertEqual(code, 0)
        self.assertIn("== %s (1 catatan)" % progress.NO_DATE, out)
        self.assertIn("- tanpa tanggal  [skill -> x]", out)

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "date": "2026-12-01", "gap": "bisa dibaca", '
                '"decision": "none", "confidence": "C"}\n'
                "bukan json\n"
            )
        code, out = self.run_progress()
        self.assertEqual(code, 0)
        self.assertIn("bisa dibaca", out)
        self.assertIn("Ringkasan: 1 catatan di 1 bulan", out)

    # --- --out menulis rekap Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("versi Python proyek", "memory", "2026-11-20",
                 target="env:python", confidence="C")
        self.add("endpoint ekspor berubah", "patch", "2026-12-02",
                 target="pakai-sdk-x", confidence="A", source="probe")
        self.add("membaca PDF hasil scan", "skill", "2026-12-10",
                 target="baca-pdf-scan", confidence="B", source="docs")

        code, plain = self.run_progress()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "kemajuan.md")
        code, out = self.run_progress("--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Laporan Kemajuan Belajar\n"))
        self.assertIn("Ledger: %s" % self.path, text)
        self.assertLess(text.index("## 2026-11 (2 catatan)"), text.index("## 2026-12 (2 catatan)"))

        november = text.split("## 2026-11")[1].split("## 2026-12")[0]
        self.assertIn("- celah yang dipelajari:", november)
        self.assertIn("  - pakai SDK X  [skill -> pakai-sdk-x]", november)
        self.assertIn("- keputusan: skill=1 | patch=0 | memory=1 | none=0", november)
        self.assertIn("- keyakinan: A=0 | B=1 | C=1 | U=0", november)
        self.assertIn("- Skill yang targetnya berubah: -", november)

        december = text.split("## 2026-12")[1].split("## Ringkasan")[0]
        self.assertIn("  - endpoint ekspor berubah  [patch -> pakai-sdk-x]", december)
        self.assertIn("- keputusan: skill=1 | patch=1 | memory=0 | none=0", december)
        self.assertIn("- keyakinan: A=1 | B=1 | C=0 | U=0", december)
        self.assertIn("- Skill yang targetnya berubah: pakai-sdk-x", december)

        self.assertIn("## Ringkasan", text)
        self.assertIn("catatan: 4 | bulan: 2", text)

    def test_out_with_month_filter(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("membaca PDF", "skill", "2026-12-05",
                 target="baca-pdf", confidence="B", source="docs")

        target = os.path.join(self.tmp.name, "satu-bulan.md")
        code, out = self.run_progress("--month", "2026-12", "--out", target)
        self.assertEqual(code, 0)
        self.assertIn("== 2026-12 (1 catatan)", out)
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("## 2026-12 (1 catatan)", text)
        self.assertNotIn("2026-11", text)
        self.assertIn("catatan: 1 | bulan: 1", text)

    def test_out_write_failure_returns_1(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = progress.main(["--file", self.path, "--out", directory])
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== 2026-11", out.getvalue())


class SourceAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.library = os.path.join(self.tmp.name, "skills")
        os.makedirs(self.library)

    def today(self):
        return date.today().isoformat()

    def days_ago(self, days):
        return (date.today() - timedelta(days=days)).isoformat()

    def write_skill(self, name, rows, header="| Klaim | Sumber | Tanggal | Versi | Keyakinan |"):
        path = os.path.join(self.library, name, "SKILL.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        lines = [
            "---", "name: %s" % name,
            "description: Mengolah X. Gunakan saat X.", "---", "",
            "# %s" % name.title(), "",
        ]
        if rows is not None:
            lines += ["## Sumber", "", header, "|---|---|---|---|---|"]
            lines += list(rows)
            lines += [""]
        lines += ["Status: trial", ""]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))

    def run_audit(self, *extra):
        return run_quiet(source_audit.main, [self.library] + list(extra))

    def test_flags_u_missing_and_stale_rows(self):
        self.write_skill(
            "contoh-skill",
            [
                "| Klaim U | https://docs.example/u | %s | 1.0 | U |" % self.today(),
                "| Klaim tanpa sumber | - | %s | 1.0 | B |" % self.today(),
                "| Klaim tanpa tanggal | https://docs.example/t | - | 1.0 | B |",
                "| Klaim lama | https://docs.example/lama | %s | 1.0 | B |" % self.days_ago(200),
                "| Klaim segar | https://docs.example/segar | %s | 1.0 | A |" % self.days_ago(10),
                "| Klaim probe lama | python -c 'print(1)' | %s | - | A |" % self.days_ago(200),
            ],
        )
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("[U] Klaim U", out)
        self.assertIn("[tanpa sumber] Klaim tanpa sumber", out)
        self.assertIn("[tanpa tanggal] Klaim tanpa tanggal", out)
        self.assertIn("[kedaluwarsa (200 hari)] Klaim lama", out)
        self.assertIn("[kedaluwarsa (200 hari)] Klaim probe lama", out)
        self.assertNotIn("Klaim segar", out)
        self.assertIn(
            "usulan: buka ulang https://docs.example/lama lalu perbarui tanggal dan versi", out
        )
        self.assertIn("usulan: jalankan ulang probe: python -c 'print(1)'", out)
        self.assertIn("sumber: - | tanggal: %s | keyakinan: B" % self.today(), out)
        self.assertIn(
            "Skill: 1 | baris: 6 | ditandai: 5 | U: 1 | tanpa sumber: 1 | "
            "tanpa tanggal: 1 | kedaluwarsa: 2",
            out,
        )

    def test_u_row_suggests_finding_a_source(self):
        self.write_skill(
            "contoh-skill",
            ["| Klaim belum terbukti | - | %s | 1.0 | U |" % self.today()],
        )
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("[U, tanpa sumber] Klaim belum terbukti", out)
        self.assertIn('belum ada sumber: cari URL sumber primer untuk klaim "Klaim belum terbukti"', out)

    def test_placeholder_row_counts_as_missing(self):
        self.write_skill(
            "contoh-skill",
            ["| <klaim> | <URL/sumber primer> | <YYYY-MM-DD> | <versi> | <A/B/C/U> |"],
        )
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("[tanpa sumber, tanpa tanggal]", out)
        self.assertIn(
            "Skill: 1 | baris: 1 | ditandai: 1 | U: 0 | tanpa sumber: 1 | "
            "tanpa tanggal: 1 | kedaluwarsa: 0",
            out,
        )

    def test_max_age_threshold(self):
        self.write_skill(
            "contoh-skill",
            ["| Klaim sedang | https://docs.example/s | %s | 1.0 | B |" % self.days_ago(100)],
        )
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("kedaluwarsa (100 hari)", out)
        self.assertIn("ditandai: 1", out)

        code, out = self.run_audit("--max-age", "200")
        self.assertEqual(code, 0)
        self.assertNotIn("kedaluwarsa (100 hari)", out)
        self.assertIn("baris: 1 | ditandai: 0", out)

    def test_skill_without_sumber_section_is_noted(self):
        self.write_skill("polos", None)
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("== polos", out)
        self.assertIn("(bagian '## Sumber' tidak ada)", out)
        self.assertIn("Skill: 1 | baris: 0 | ditandai: 0", out)

    def test_empty_sumber_table_is_noted(self):
        self.write_skill("kosong", [])
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("(tabel '## Sumber' kosong)", out)
        self.assertIn("Skill: 1 | baris: 0 | ditandai: 0", out)

    def test_library_scan_skips_non_skill_entries(self):
        self.write_skill(
            "contoh-skill",
            ["| Klaim segar | https://docs.example/x | %s | 1.0 | B |" % self.today()],
        )
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("== contoh-skill", out)
        self.assertNotIn("tanpa-skill-md", out)
        self.assertIn("Skill: 1 | baris: 1 | ditandai: 0", out)

    def test_empty_library_and_invalid_directory(self):
        code, out = self.run_audit()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

        code, _ = run_quiet(source_audit.main, [os.path.join(self.tmp.name, "tidak-ada")])
        self.assertEqual(code, 2)

        code, _ = self.run_audit("--max-age", "-1")
        self.assertEqual(code, 2)


class SkillMergeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.out = os.path.join(self.root, "out")
        os.makedirs(self.out)

    def write_skill(self, folder, name=None, description="", steps=None, gagal=None,
                    sumber=None, reference=None):
        skill_dir = os.path.join(self.root, "skills", folder)
        os.makedirs(skill_dir, exist_ok=True)
        lines = [
            "---",
            "name: %s" % (name or folder),
            "description: %s" % description,
            "---",
            "",
            "# %s" % folder.title(),
            "",
            "## Ringkas",
            "",
            "Ringkasan %s." % folder,
            "",
            "## Langkah",
            "",
        ]
        for number, step in enumerate(steps or [], 1):
            lines.append("%d. %s" % (number, step))
        lines += ["", "## Verifikasi", "", "Jalankan check.", "", "## Gagal dan penanganannya", ""]
        lines += ["| Gejala | Penyebab | Tindakan |", "|---|---|---|"]
        lines += list(gagal or [])
        lines += ["", "## Sumber", "", "| Klaim | Sumber | Tanggal | Versi | Keyakinan |", "|---|---|---|---|---|"]
        lines += list(sumber or [])
        lines += ["", "Status: draft", ""]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        if reference:
            os.makedirs(os.path.join(skill_dir, "reference"), exist_ok=True)
            for rel, content in reference.items():
                path = os.path.join(skill_dir, "reference", rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(content)
        return skill_dir

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- penggabungan ---

    def test_merges_description_steps_tables_and_reference(self):
        desc_a = "Mengekstrak teks dan tabel dari PDF. Gunakan saat user menyebut PDF."
        desc_b = "Menggabungkan halaman dan mengisi formulir PDF. Gunakan saat user menyebut PDF."
        a = self.write_skill(
            "memproses-pdf",
            description=desc_a,
            steps=["Buka PDF dengan pdfplumber.", "Ekstrak teks per halaman."],
            gagal=[
                "| field terlalu besar | batas default | naikkan field_size_limit |",
                "| berkas scan kosong | tanpa lapisan teks | pakai OCR |",
            ],
            sumber=[
                "| pdfplumber untuk teks | https://docs.example/pdfplumber | 2026-12-18 | 1.0 | B |",
            ],
            reference={"kuirk.md": "kuirk pdf\n", "gambar.txt": "biner\n"},
        )
        b = self.write_skill(
            "mengolah-pdf",
            description=desc_b,
            steps=["Gabungkan halaman.", "Isi formulir lalu simpan."],
            gagal=[
                "| berkas scan kosong | tanpa lapisan teks | pakai OCR |",
                "| formulir rusak | field tidak cocok | periksa ulang |",
            ],
            sumber=[
                "| pdfplumber untuk teks | https://docs.example/pdfplumber | 2026-12-18 | 1.0 | B |",
                "| pypdf menggabungkan halaman | https://docs.example/pypdf | 2026-12-18 | 2.0 | B |",
            ],
            reference={"kuirk.md": "kuirk pdf\n", "halaman.md": "halaman\n"},
        )
        before_a = self.read(os.path.join(a, "SKILL.md"))
        before_b = self.read(os.path.join(b, "SKILL.md"))

        code, out = run_quiet(
            skill_merge.main, [a, b, "--name", "pdf-terpadu", "--dir", self.out]
        )
        self.assertEqual(code, 0)
        self.assertIn("[OK]", out)
        self.assertIn("langkah: 4 (2 + 2)", out)
        self.assertIn("gagal: 3 baris | sumber: 2 baris", out)
        self.assertIn("reference: 3 berkas disalin", out)

        merged = os.path.join(self.out, "pdf-terpadu")
        text = self.read(os.path.join(merged, "SKILL.md"))
        self.assertIn("name: pdf-terpadu", text)
        self.assertIn(desc_a + " " + desc_b, text)
        self.assertIn(
            "Gunakan saat menangani formulir, halaman, memproses, mengekstrak, menggabungkan, mengisi.",
            text,
        )
        self.assertIn("1. Buka PDF dengan pdfplumber.", text)
        self.assertIn("2. Ekstrak teks per halaman.", text)
        self.assertIn("3. Gabungkan halaman.", text)
        self.assertIn("4. Isi formulir lalu simpan.", text)
        self.assertNotIn("<Langkah pertama", text)
        self.assertEqual(text.count("berkas scan kosong"), 1)
        self.assertIn("| formulir rusak | field tidak cocok | periksa ulang |", text)
        self.assertEqual(text.count("pdfplumber untuk teks"), 1)
        self.assertIn("pypdf menggabungkan halaman", text)
        self.assertIn("Status: draft", text)

        reference_dir = os.path.join(merged, "reference")
        self.assertTrue(os.path.isfile(os.path.join(reference_dir, "kuirk.md")))
        self.assertTrue(os.path.isfile(os.path.join(reference_dir, "halaman.md")))
        self.assertTrue(os.path.isfile(os.path.join(reference_dir, "gambar.txt")))
        self.assertTrue(os.path.isfile(os.path.join(merged, "evals", "evals.json")))

        _, meta, errors, warnings = validate_skill.validate(merged)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(meta["name"], "pdf-terpadu")

        # kedua Skill asal tidak berubah
        self.assertEqual(self.read(os.path.join(a, "SKILL.md")), before_a)
        self.assertEqual(self.read(os.path.join(b, "SKILL.md")), before_b)
        self.assertFalse(os.path.exists(os.path.join(a, "reference", "halaman.md")))
        self.assertFalse(os.path.exists(os.path.join(b, "reference", "gambar.txt")))

    def test_same_description_is_kept_once_with_fallback_clause(self):
        a = self.write_skill("skill-a", description="Mengolah X.", steps=["Langkah A."])
        b = self.write_skill("skill-b", description="Mengolah X.", steps=["Langkah B."])
        code, _ = run_quiet(
            skill_merge.main, [a, b, "--name", "skill-gabung", "--dir", self.out]
        )
        self.assertEqual(code, 0)
        text = self.read(os.path.join(self.out, "skill-gabung", "SKILL.md"))
        description_line = [
            line for line in text.splitlines() if line.startswith("description:")
        ][0]
        self.assertEqual(description_line.count("Mengolah X."), 1)
        self.assertIn(
            "kasus yang sebelumnya ditangani skill-a dan skill-b", description_line
        )
        self.assertIn("1. Langkah A.", text)
        self.assertIn("2. Langkah B.", text)

    def test_reference_collision_with_different_content_is_suffixed(self):
        a = self.write_skill(
            "skill-a", description="Mengolah X.", reference={"kuirk.md": "versi a\n"}
        )
        b = self.write_skill(
            "skill-b", description="Mengolah Y.", reference={"kuirk.md": "versi b\n"}
        )
        code, out = run_quiet(
            skill_merge.main, [a, b, "--name", "skill-gabung", "--dir", self.out]
        )
        self.assertEqual(code, 0)
        self.assertIn("bentrok", out)
        self.assertIn("reference/kuirk-skill-b.md", out)
        merged_ref = os.path.join(self.out, "skill-gabung", "reference")
        self.assertEqual(self.read(os.path.join(merged_ref, "kuirk.md")), "versi a\n")
        self.assertEqual(self.read(os.path.join(merged_ref, "kuirk-skill-b.md")), "versi b\n")

    def test_skills_without_sections_leave_placeholders_and_validate(self):
        a = self.write_skill("skill-a", description="Mengolah X.")
        b = self.write_skill("skill-b", description="Mengolah Y.")
        code, _ = run_quiet(
            skill_merge.main, [a, b, "--name", "skill-gabung", "--dir", self.out]
        )
        self.assertEqual(code, 0)
        merged = os.path.join(self.out, "skill-gabung")
        text = self.read(os.path.join(merged, "SKILL.md"))
        self.assertIn("<Langkah pertama", text)
        self.assertIn("| <pesan error> | <penyebab> | <perbaikan> |", text)
        self.assertIn("| <klaim> | <URL/sumber primer> | <YYYY-MM-DD> | <versi> | <A/B/C/U> |", text)
        _, _, errors, warnings = validate_skill.validate(merged)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    # --- penolakan ---

    def test_new_name_must_not_overwrite_source_skill(self):
        a = self.write_skill("skill-a", description="Mengolah X.")
        b = self.write_skill("skill-b", description="Mengolah Y.")
        before = self.read(os.path.join(a, "SKILL.md"))
        code, _ = run_quiet(
            skill_merge.main,
            [a, b, "--name", "skill-a", "--dir", os.path.join(self.root, "skills")],
        )
        self.assertEqual(code, 2)
        self.assertEqual(self.read(os.path.join(a, "SKILL.md")), before)

    def test_same_directory_twice_and_missing_skill_md(self):
        a = self.write_skill("skill-a", description="Mengolah X.")
        code, _ = run_quiet(skill_merge.main, [a, a, "--name", "gabung", "--dir", self.out])
        self.assertEqual(code, 2)

        kosong = os.path.join(self.root, "skills", "kosong")
        os.makedirs(kosong)
        code, _ = run_quiet(skill_merge.main, [a, kosong, "--name", "gabung", "--dir", self.out])
        self.assertEqual(code, 2)

        code, _ = run_quiet(
            skill_merge.main,
            [os.path.join(self.root, "tidak-ada"), a, "--name", "gabung", "--dir", self.out],
        )
        self.assertEqual(code, 2)

    def test_too_long_description_and_empty_descriptions(self):
        a = self.write_skill("skill-a", description="A" * 600)
        b = self.write_skill("skill-b", description="B" * 600)
        code, _ = run_quiet(
            skill_merge.main, [a, b, "--name", "skill-gabung", "--dir", self.out]
        )
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.out, "skill-gabung")))

        empty_a = self.write_skill("empty-a", name="empty-a", description="")
        empty_b = self.write_skill("empty-b", name="empty-b", description="")
        code, _ = run_quiet(
            skill_merge.main, [empty_a, empty_b, "--name", "skill-kosong", "--dir", self.out]
        )
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.out, "skill-kosong")))


class SelectionEvalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.library = os.path.join(self.tmp.name, "skills")
        os.makedirs(self.library)

    def write_skill(self, name, description, evals=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                json.dump(evals, fh)
        return skill_dir

    def run_eval(self, *extra):
        return run_quiet(selection_eval.main, [self.library] + list(extra))

    def test_expected_skill_with_highest_score_is_reported_correct(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF. Gunakan saat menangani berkas PDF.",
            evals=[{
                "skills": ["baca-pdf"],
                "query": "Tolong ekstrak teks dari PDF ini.",
                "should_trigger": True,
            }],
        )
        self.write_skill(
            "kompres-gambar",
            "Mengompres gambar PNG dan JPEG. Gunakan saat gambar terlalu besar.",
        )
        code, out = self.run_eval()
        self.assertEqual(code, 0)
        self.assertIn("[BENAR]", out)
        self.assertIn("should_trigger=true -> baca-pdf (", out)
        self.assertIn(
            "kasus ber- should_trigger: 1 | benar: 1 | salah pilih: 0 | "
            "ikut terpicu: 0 | tidak terpicu: 0",
            out,
        )

    def test_other_skill_with_higher_score_is_flagged(self):
        self.write_skill(
            "baca-pdf",
            "Mengolah arsip.",
            evals=[{
                "skills": ["baca-pdf"],
                "query": "Tolong kompres gambar PNG ini agar kecil.",
                "should_trigger": True,
            }],
        )
        self.write_skill(
            "kompres-gambar",
            "Mengompres gambar PNG dan JPEG besar.",
        )
        code, out = self.run_eval()
        self.assertEqual(code, 1)
        self.assertIn("[SALAH PILIH]", out)
        self.assertIn("kompres-gambar (0.38) lebih tinggi dari baca-pdf (0.00)", out)
        self.assertIn("salah pilih: 1", out)

    def test_negative_case_flags_any_skill_that_matches(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            evals=[{
                "skills": ["baca-pdf"],
                "query": "Gabungkan dua tabel Excel ini jadi satu.",
                "should_trigger": False,
            }],
        )
        code, out = self.run_eval()
        self.assertEqual(code, 1)
        self.assertIn("[IKUT TERPICU]", out)
        self.assertIn("should_trigger=false -> baca-pdf (0.11)", out)
        self.assertIn("ikut terpicu: 1", out)

    def test_negative_case_with_no_matching_keywords_is_correct(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            evals=[{
                "skills": ["baca-pdf"],
                "query": "Berapa harga tiket kereta besok?",
                "should_trigger": False,
            }],
        )
        code, out = self.run_eval()
        self.assertEqual(code, 0)
        self.assertIn("[BENAR]", out)
        self.assertIn("should_trigger=false -> tidak ada Skill yang cocok", out)

    def test_positive_case_without_keyword_match_is_flagged(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            evals=[{
                "skills": ["baca-pdf"],
                "query": "Tolong jelaskan metamorfosis katak.",
                "should_trigger": True,
            }],
        )
        code, out = self.run_eval()
        self.assertEqual(code, 1)
        self.assertIn("[TIDAK TERPICU]", out)
        self.assertIn("tidak ada kata kunci yang cocok dengan baca-pdf", out)
        self.assertIn("tidak terpicu: 1", out)

    def test_cases_without_should_trigger_and_missing_evals(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            evals=[{"skills": ["baca-pdf"], "query": "Ambil teksnya."}],
        )
        code, out = self.run_eval()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada kasus ber- should_trigger", out)

        kosong = tempfile.TemporaryDirectory()
        self.addCleanup(kosong.cleanup)
        dir_polos = os.path.join(kosong.name, "polos")
        os.makedirs(dir_polos)
        with open(os.path.join(dir_polos, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("---\nname: polos\ndescription: Mengolah X.\n---\n")
        code, out = run_quiet(selection_eval.main, [kosong.name])
        self.assertEqual(code, 0)
        self.assertIn("tidak ada kasus ber- should_trigger", out)

    def test_unreadable_evals_and_invalid_library(self):
        skill_dir = self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        os.makedirs(os.path.join(skill_dir, "evals"))
        with open(os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8") as fh:
            fh.write("{rusak")
        code, out = self.run_eval()
        self.assertEqual(code, 1)
        self.assertIn("[GAGAL] tidak bisa membaca", out)

        code, _ = run_quiet(selection_eval.main, [os.path.join(self.tmp.name, "tidak-ada")])
        self.assertEqual(code, 2)

    def test_ranking_scores_query_against_skill_keywords(self):
        skills = [
            {"name": "baca-pdf", "keywords": {"baca", "pdf", "teks", "tabel"}},
            {"name": "kompres-gambar", "keywords": {"kompres", "gambar", "png"}},
        ]
        ranked = selection_eval.rank("Ekstrak teks tabel PDF", skills)
        self.assertEqual(ranked[0][1], "baca-pdf")
        self.assertEqual(ranked[1], (0.0, "kompres-gambar"))
        self.assertEqual(selection_eval.score(set(), set()), 0.0)


class StaleSkillsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.ledger_path = os.path.join(self.root, "ledger.jsonl")

    def today(self):
        return date.today().isoformat()

    def days_ago(self, days):
        return (date.today() - timedelta(days=days)).isoformat()

    def write_skill(self, name, status="trial", sumber_rows=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        lines = [
            "---", "name: %s" % name,
            "description: Mengolah X. Gunakan saat X.", "---", "",
            "# %s" % name.title(), "",
        ]
        if sumber_rows is not None:
            lines += ["## Sumber", "", "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                      "|---|---|---|---|---|"]
            lines += list(sumber_rows)
            lines += [""]
        if status:
            lines += ["Status: %s" % status, ""]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return skill_dir

    def add_ledger(self, target, when, decision="skill"):
        argv = [
            "--file", self.ledger_path, "add",
            "--gap", "gap untuk %s" % target,
            "--decision", decision,
            "--target", target,
            "--confidence", "C",
            "--date", when,
        ]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0)

    def run_stale(self, *extra):
        return run_quiet(
            stale_skills.main, [self.library, "--file", self.ledger_path] + list(extra)
        )

    def fresh_row(self, text="Klaim segar"):
        return "| %s | https://docs.example/x | %s | 1.0 | B |" % (text, self.today())

    # --- tiga tanda ---

    def test_flags_draft_stale_sources_and_old_ledger(self):
        self.write_skill(
            "skill-lama",
            status="draft",
            sumber_rows=[
                "| Klaim satu | https://docs.example/a | %s | 1.0 | U |" % self.today(),
                "| Klaim dua | https://docs.example/b | %s | 1.0 | B |" % self.days_ago(200),
            ],
        )
        self.add_ledger("skill-lama", "2020-01-01")

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertIn("== skill-lama", out)
        self.assertIn("[draft] belum pernah dipromosikan", out)
        self.assertIn("[sumber usang] semua 2 klaim berlabel U atau lewat 90 hari", out)
        self.assertIn(
            "[catatan lama] tidak ada catatan baru sejak 6 bulan (terakhir 2020-01-01)", out
        )
        self.assertIn("usulan: arsipkan", out)
        self.assertIn("belum ada berkas yang dipindahkan", out)
        self.assertIn(
            "Skill: 1 | ditandai: 1 | draft: 1 | sumber usang: 1 | catatan lama: 1", out
        )

    def test_fresh_skill_is_not_flagged(self):
        self.write_skill(
            "skill-segar",
            status="trial",
            sumber_rows=[
                "| Klaim satu | https://docs.example/a | %s | 1.0 | U |" % self.today(),
                self.fresh_row(),
            ],
        )
        self.add_ledger("skill-segar", self.days_ago(5))

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertNotIn("== skill-segar", out)
        self.assertIn(
            "Skill: 1 | ditandai: 0 | draft: 0 | sumber usang: 0 | catatan lama: 0", out
        )

    def test_missing_ledger_entry_counts_as_no_recent_note(self):
        self.write_skill("skill-baru", status="trial", sumber_rows=[self.fresh_row()])
        self.write_skill("skill-aktif", status="trial", sumber_rows=[self.fresh_row()])
        self.add_ledger("skill-aktif", self.today())

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertIn("== skill-baru", out)
        self.assertIn("[catatan lama] tidak ada catatan di ledger untuk target ini", out)
        self.assertNotIn("== skill-aktif", out)
        self.assertIn("Skill: 2 | ditandai: 1 | draft: 0 | sumber usang: 0 | catatan lama: 1", out)

    # --- ambang ---

    def test_months_threshold(self):
        self.write_skill("skill-lambat", status="trial", sumber_rows=[self.fresh_row()])
        self.add_ledger("skill-lambat", self.days_ago(120))

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertNotIn("== skill-lambat", out)

        code, out = self.run_stale("--months", "2")
        self.assertEqual(code, 0)
        self.assertIn("[catatan lama] tidak ada catatan baru sejak 2 bulan", out)
        self.assertIn("catatan lama: 1", out)

    def test_max_age_threshold(self):
        self.write_skill(
            "skill-sumber",
            status="trial",
            sumber_rows=[
                "| Klaim sedang | https://docs.example/s | %s | 1.0 | B |" % self.days_ago(120)
            ],
        )
        self.add_ledger("skill-sumber", self.today())

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertIn("[sumber usang] semua 1 klaim berlabel U atau lewat 90 hari", out)

        code, out = self.run_stale("--max-age", "200")
        self.assertEqual(code, 0)
        self.assertNotIn("== skill-sumber", out)
        self.assertIn("ditandai: 0", out)

    def test_skill_without_status_or_sumber_is_not_flagged(self):
        self.write_skill("skill-polos", status="", sumber_rows=None)
        self.add_ledger("skill-polos", self.today())
        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertNotIn("== skill-polos", out)
        self.assertIn("Skill: 1 | ditandai: 0", out)

    # --- tidak memindahkan berkas, dan ketahanan ---

    def test_script_only_reads_files(self):
        skill_dir = self.write_skill(
            "skill-lama", status="draft", sumber_rows=[self.fresh_row()]
        )
        self.add_ledger("skill-lama", self.today())
        skill_md = os.path.join(skill_dir, "SKILL.md")
        with open(skill_md, encoding="utf-8") as fh:
            before = fh.read()
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertIn("== skill-lama", out)
        with open(skill_md, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        self.assertEqual(sorted(os.listdir(skill_dir)), ["SKILL.md"])

    def test_empty_library_and_invalid_arguments(self):
        code, out = self.run_stale()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

        code, _ = run_quiet(stale_skills.main, [os.path.join(self.root, "tidak-ada")])
        self.assertEqual(code, 2)

        code, _ = self.run_stale("--months", "-1")
        self.assertEqual(code, 2)
        code, _ = self.run_stale("--max-age", "-1")
        self.assertEqual(code, 2)

    def test_months_before_clamps_day(self):
        self.assertEqual(stale_skills.months_before(date(2026, 3, 31), 1), date(2026, 2, 28))
        self.assertEqual(stale_skills.months_before(date(2026, 1, 15), 2), date(2025, 11, 15))


class LibraryHealthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.ledger_path = os.path.join(self.root, "ledger.jsonl")

    def today(self):
        return date.today().isoformat()

    def write_skill(self, name, description="Mengolah X. Gunakan saat X.", status="trial",
                    sumber_rows=None, with_evals=True):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        lines = [
            "---", "name: %s" % name,
            "description: %s" % description, "---", "",
            "# %s" % name.title(), "",
        ]
        if sumber_rows is not None:
            lines += ["## Sumber", "", "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                      "|---|---|---|---|---|"]
            lines += list(sumber_rows)
            lines += [""]
        if status:
            lines += ["Status: %s" % status, ""]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        if with_evals:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
        return skill_dir

    def fresh_row(self, text="Klaim segar"):
        return "| %s | https://docs.example/x | %s | 1.0 | B |" % (text, self.today())

    def add_ledger(self, target):
        argv = [
            "--file", self.ledger_path, "add",
            "--gap", "gap untuk %s" % target,
            "--decision", "skill",
            "--target", target,
            "--confidence", "C",
            "--date", self.today(),
        ]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0)

    def run_health(self, *extra):
        return run_quiet(
            library_health.main, [self.library, "--file", self.ledger_path] + list(extra)
        )

    # --- papan dan urutan temuan ---

    def test_board_orders_findings_and_names_next_action(self):
        self.write_skill(
            "skill-rusak",
            description="Mengolah <X> saat X.",
            status="draft",
            sumber_rows=[
                "| Klaim U | https://docs.example/u | %s | 1.0 | U |" % self.today(),
                "| Klaim kosong | - | %s | 1.0 | B |" % self.today(),
            ],
            with_evals=False,
        )
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("== skill-rusak", out)
        self.assertIn("[validasi] ERROR frontmatter.description mengandung tag mirip XML", out)
        self.assertIn("aksi: python scripts/validate_skill.py", out)
        self.assertIn("aksi: python scripts/source_audit.py", out)
        self.assertIn("aksi: python scripts/promote.py", out)
        self.assertIn("bila siap, atau arsipkan", out)
        self.assertIn("aksi: python scripts/stale_skills.py", out)
        self.assertIn("Klaim kosong [tanpa sumber] — belum ada sumber", out)
        self.assertIn(
            "Klaim U [U] — buka ulang https://docs.example/u lalu perbarui tanggal dan versi",
            out,
        )

        error_pos = out.index("[validasi] ERROR")
        warning_pos = out.index("[validasi] WARNING")
        missing_pos = out.index("[sumber] Klaim kosong")
        u_pos = out.index("[sumber] Klaim U")
        draft_pos = out.index("[arsip] draft: belum pernah dipromosikan")
        old_pos = out.index("[arsip] catatan lama: tidak ada catatan di ledger")
        self.assertTrue(error_pos < warning_pos < missing_pos < u_pos < draft_pos < old_pos)
        self.assertIn("Skill: 1 | dengan temuan: 1 | temuan: 6", out)

    def test_healthy_skill_gets_clean_board(self):
        self.write_skill("skill-sehat", sumber_rows=[self.fresh_row()])
        self.add_ledger("skill-sehat")
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("== skill-sehat", out)
        self.assertIn("[OK] tidak ada temuan", out)
        self.assertIn("Skill: 1 | dengan temuan: 0 | temuan: 0", out)

    # --- pasangan mirip ---

    def test_similar_gabung_pair_points_to_merge_action(self):
        desc_a = (
            "Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabungkan dokumen. "
            "Gunakan saat menangani berkas PDF atau saat user menyebut PDF, formulir, "
            "atau ekstraksi dokumen."
        )
        desc_b = (
            "Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabungkan halaman. "
            "Gunakan saat menangani berkas PDF atau saat user menyebut PDF, formulir, "
            "atau ekstraksi dokumen."
        )
        self.write_skill("memproses-pdf", description=desc_a, sumber_rows=[self.fresh_row()])
        self.write_skill("mengolah-pdf", description=desc_b, sumber_rows=[self.fresh_row()])
        self.add_ledger("memproses-pdf")
        self.add_ledger("mengolah-pdf")

        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("[mirip] pasangan GABUNG dengan mengolah-pdf (kemiripan 0.75)", out)
        self.assertIn("[mirip] pasangan GABUNG dengan memproses-pdf (kemiripan 0.75)", out)
        self.assertIn("aksi: python scripts/skill_merge.py", out)
        self.assertIn("--name <nama-baru>", out)
        self.assertIn("Skill: 2 | dengan temuan: 2 | temuan: 2", out)

    def test_similar_sempit_pair_points_to_description_narrowing(self):
        desc_a = (
            "Membaca kotak masuk Gmail, menyaring pesan, dan menandai email penting. "
            "Gunakan saat user menyebut email, kotak masuk, atau Gmail."
        )
        desc_b = (
            "Mengirim email lewat Gmail dengan lampiran dan jadwal kirim. "
            "Gunakan saat user menyebut pesan, email, kotak masuk, atau Gmail."
        )
        self.write_skill("membaca-email", description=desc_a, sumber_rows=[self.fresh_row()])
        self.write_skill("mengirim-email", description=desc_b, sumber_rows=[self.fresh_row()])
        self.add_ledger("membaca-email")
        self.add_ledger("mengirim-email")

        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn(
            "[mirip] pasangan SEMPIT dengan mengirim-email (kemiripan 0.38)", out
        )
        self.assertIn("persempit salah satu deskripsi", out)
        self.assertIn("aksi: python scripts/skill_index.py", out)

    # --- hanya membaca, dan ketahanan ---

    def test_script_only_reads_files(self):
        skill_dir = self.write_skill(
            "skill-rusak",
            description="Mengolah <X> saat X.",
            sumber_rows=[self.fresh_row()],
        )
        skill_md = os.path.join(skill_dir, "SKILL.md")
        before_text = self.read(skill_md)
        before_listing = sorted(os.listdir(self.library))

        code, _ = self.run_health()
        self.assertEqual(code, 0)
        self.assertEqual(self.read(skill_md), before_text)
        self.assertEqual(sorted(os.listdir(self.library)), before_listing)
        self.assertEqual(sorted(os.listdir(skill_dir)), ["SKILL.md", "evals"])

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_empty_library_invalid_directory_and_negative_args(self):
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

        code, _ = run_quiet(library_health.main, [os.path.join(self.root, "tidak-ada")])
        self.assertEqual(code, 2)

        self.write_skill("skill-sehat", sumber_rows=[self.fresh_row()])
        code, _ = self.run_health("--months", "-1")
        self.assertEqual(code, 2)
        code, _ = self.run_health("--max-age", "-1")
        self.assertEqual(code, 2)

    def test_non_skill_entries_are_skipped(self):
        self.write_skill("skill-sehat", sumber_rows=[self.fresh_row()])
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("== skill-sehat", out)
        self.assertNotIn("tanpa-skill-md", out)
        self.assertIn("Skill: 1 |", out)


class SkillFindTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.library = os.path.join(self.tmp.name, "skills")
        os.makedirs(self.library)

    def write_skill(self, name, description):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return os.path.join(skill_dir, "SKILL.md")

    def run_find(self, query, *extra):
        return run_quiet(skill_find.main, [self.library, query] + list(extra))

    def test_single_best_match_shows_name_score_and_location(self):
        path = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF. Gunakan saat menangani berkas PDF.",
        )
        self.write_skill(
            "kompres-gambar",
            "Mengompres gambar PNG dan JPEG. Gunakan saat gambar terlalu besar.",
        )
        code, out = self.run_find("Tolong ekstrak teks dari PDF ini.")
        self.assertEqual(code, 0)
        self.assertIn("1. [0.29] baca-pdf", out)
        self.assertIn("lokasi: %s" % path, out)
        self.assertNotIn("kompres-gambar", out)
        self.assertIn("Skill: 2 | cocok: 1 | ditampilkan: 1", out)

    def test_matches_are_ranked_and_limit_applies(self):
        first = self.write_skill("baca-pdf", "Mengekstrak teks dan tabel dari PDF.")
        second = self.write_skill("olah-pdf", "Menggabungkan halaman dan mengisi formulir PDF.")
        self.write_skill("kompres-gambar", "Mengompres gambar PNG.")

        code, out = self.run_find("ekstrak teks tabel PDF")
        self.assertEqual(code, 0)
        self.assertIn("1. [0.50] baca-pdf", out)
        self.assertIn("2. [0.11] olah-pdf", out)
        self.assertLess(out.index("baca-pdf"), out.index("olah-pdf"))
        self.assertIn("lokasi: %s" % first, out)
        self.assertIn("lokasi: %s" % second, out)
        self.assertIn("Skill: 3 | cocok: 2 | ditampilkan: 2", out)

        code, out = self.run_find("ekstrak teks tabel PDF", "--limit", "1")
        self.assertEqual(code, 0)
        self.assertIn("1. [0.50] baca-pdf", out)
        self.assertNotIn("olah-pdf", out)
        self.assertIn("Skill: 3 | cocok: 2 | ditampilkan: 1", out)

    def test_query_without_keyword_match(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        code, out = self.run_find("Berapa harga tiket kereta besok?")
        self.assertEqual(code, 0)
        self.assertIn("tidak ada Skill yang cocok dengan kata kunci query", out)
        self.assertIn("Skill: 1 | cocok: 0 | ditampilkan: 0", out)

    def test_script_only_reads_files(self):
        path = self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        with open(path, encoding="utf-8") as fh:
            before = fh.read()
        listing = sorted(os.listdir(self.library))
        code, _ = self.run_find("ekstrak teks PDF")
        self.assertEqual(code, 0)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        self.assertEqual(sorted(os.listdir(self.library)), listing)

    def test_empty_library_and_invalid_arguments(self):
        code, out = self.run_find("ekstrak teks PDF")
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        code, _ = run_quiet(skill_find.main, [os.path.join(self.tmp.name, "tidak-ada"), "x"])
        self.assertEqual(code, 2)
        code, _ = self.run_find("   ")
        self.assertEqual(code, 2)
        code, _ = self.run_find("ekstrak teks PDF", "--limit", "0")
        self.assertEqual(code, 2)


class LibraryPackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.out = os.path.join(self.root, "pack", "pustaka.zip")

    def write_skill(self, name, description, reference=None, evals=None, extra=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        if extra is not None:
            with open(os.path.join(skill_dir, extra[0]), "w", encoding="utf-8") as fh:
                fh.write(extra[1])
        return skill_dir

    def run_pack(self, *extra):
        return run_quiet(
            library_pack.main, [self.library, "--out", self.out] + list(extra)
        )

    def manifest(self):
        with zipfile.ZipFile(self.out) as archive:
            return json.loads(archive.read("manifest.json").decode("utf-8"))

    # --- isi arsip ---

    def test_pack_contains_skill_items_and_manifest(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
            evals="[{\"skills\": [\"baca-pdf\"], \"query\": \"x\"}]\n",
            extra=("catatan.txt", "bukan bagian Skill\n"),
        )
        self.write_skill("kompres-pdf", "Mengompres PDF ke ukuran kecil.")
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")

        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            before_skill = fh.read()
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_pack()
        self.assertEqual(code, 0)
        self.assertIn("arsip: %s" % self.out, out)
        self.assertIn("- baca-pdf (3 berkas)", out)
        self.assertIn("- kompres-pdf (1 berkas)", out)
        self.assertIn("Skill: 2 | berkas: 4 | manifest: manifest.json", out)

        self.assertTrue(os.path.isfile(self.out))
        self.assertFalse(os.path.exists(self.out + ".tmp"))
        with zipfile.ZipFile(self.out) as archive:
            names = sorted(archive.namelist())
            self.assertEqual(
                names,
                [
                    "baca-pdf/SKILL.md",
                    "baca-pdf/evals/evals.json",
                    "baca-pdf/reference/kuirk.md",
                    "kompres-pdf/SKILL.md",
                    "manifest.json",
                ],
            )
            self.assertFalse(any(name.endswith("catatan.txt") for name in names))
            self.assertEqual(
                archive.read("baca-pdf/SKILL.md").decode("utf-8"), before_skill
            )

        manifest = self.manifest()
        self.assertEqual(manifest["v"], 1)
        self.assertEqual(manifest["date"], date.today().isoformat())
        self.assertEqual(
            manifest["skills"],
            [
                {
                    "name": "baca-pdf",
                    "description": "Mengekstrak teks dan tabel dari PDF.",
                    "files": 3,
                },
                {
                    "name": "kompres-pdf",
                    "description": "Mengompres PDF ke ukuran kecil.",
                    "files": 1,
                },
            ],
        )

        # pustaka asal tidak berubah
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_skill)

    def test_skill_without_frontmatter_uses_folder_name(self):
        os.makedirs(os.path.join(self.library, "polos"))
        with open(os.path.join(self.library, "polos", "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("# Tanpa frontmatter\n")
        self.write_skill("rapi", "Mengolah    X.   Gunakan saat X.")
        code, _ = self.run_pack()
        self.assertEqual(code, 0)
        skills = {item["name"]: item for item in self.manifest()["skills"]}
        self.assertEqual(skills["polos"], {"name": "polos", "description": "", "files": 1})
        self.assertEqual(skills["rapi"]["description"], "Mengolah X. Gunakan saat X.")

    # --- arsip yang sudah ada ---

    def test_existing_archive_needs_force(self):
        self.write_skill("baca-pdf", "Versi satu.")
        self.assertEqual(self.run_pack()[0], 0)
        with open(self.out, "rb") as fh:
            first_bytes = fh.read()

        self.write_skill("baca-pdf", "Versi dua.")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_pack.main([self.library, "--out", self.out])
        self.assertEqual(code, 2)
        self.assertIn("arsip sudah ada", err.getvalue())
        with open(self.out, "rb") as fh:
            self.assertEqual(fh.read(), first_bytes)
        self.assertEqual(self.manifest()["skills"][0]["description"], "Versi satu.")

        code, _ = self.run_pack("--force")
        self.assertEqual(code, 0)
        self.assertEqual(self.manifest()["skills"][0]["description"], "Versi dua.")

    # --- penolakan dan ketahanan ---

    def test_empty_library_creates_nothing(self):
        code, out = self.run_pack()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)
        self.assertFalse(os.path.exists(self.out))

    def test_invalid_arguments(self):
        code, _ = run_quiet(
            library_pack.main,
            [os.path.join(self.root, "tidak-ada"), "--out", self.out],
        )
        self.assertEqual(code, 2)

        os.makedirs(os.path.join(self.root, "folder"))
        code, _ = run_quiet(
            library_pack.main,
            [self.library, "--out", os.path.join(self.root, "folder")],
        )
        self.assertEqual(code, 2)


class LibraryUnpackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.archive = os.path.join(self.root, "pustaka.zip")
        self.target = os.path.join(self.root, "restored")

    def write_skill(self, name, description, reference=None, evals=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        return skill_dir

    def pack(self):
        if os.path.exists(self.archive):
            os.remove(self.archive)
        code, _ = run_quiet(library_pack.main, [self.library, "--out", self.archive])
        self.assertEqual(code, 0)
        return self.archive

    def run_unpack(self, *extra):
        return run_quiet(
            library_unpack.main, [self.archive, self.target] + list(extra)
        )

    def run_unpack_err(self, archive=None, target=None):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_unpack.main(
                [archive or self.archive, target or self.target]
            )
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def make_zip(self, files):
        with zipfile.ZipFile(self.archive, "w") as archive:
            for name, content in files.items():
                archive.writestr(name, content)
        return self.archive

    # --- pemulihan ---

    def test_unpack_restores_skills_and_reports(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
            evals="[]\n",
        )
        self.write_skill("kompres-pdf", "Mengompres PDF ke ukuran kecil.")
        self.pack()
        with open(self.archive, "rb") as fh:
            archive_before = fh.read()
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            skill_before = fh.read()

        code, out = self.run_unpack()
        self.assertEqual(code, 0)
        self.assertIn("== Buka arsip %s" % self.archive, out)
        self.assertIn("manifest: 2 Skill | dikemas %s" % date.today().isoformat(), out)
        self.assertIn("tujuan: %s" % self.target, out)
        self.assertIn("- baca-pdf (3 berkas)", out)
        self.assertIn("- kompres-pdf (1 berkas)", out)
        self.assertIn("Skill: 2 | berkas: 4", out)

        self.assertEqual(
            self.read(os.path.join(self.target, "baca-pdf", "SKILL.md")), skill_before
        )
        self.assertEqual(
            self.read(os.path.join(self.target, "baca-pdf", "reference", "kuirk.md")),
            "kuirk pdf\n",
        )
        self.assertEqual(
            self.read(os.path.join(self.target, "baca-pdf", "evals", "evals.json")), "[]\n"
        )
        self.assertIn(
            "Mengompres PDF ke ukuran kecil.",
            self.read(os.path.join(self.target, "kompres-pdf", "SKILL.md")),
        )
        self.assertFalse(os.path.exists(os.path.join(self.target, "manifest.json")))

        with open(self.archive, "rb") as fh:
            self.assertEqual(fh.read(), archive_before)

    def test_existing_skill_dir_blocks_without_force_then_force_replaces(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("kompres-pdf", "Mengompres PDF.")
        self.pack()
        os.makedirs(os.path.join(self.target, "kompres-pdf"))
        with open(
            os.path.join(self.target, "kompres-pdf", "SKILL.md"), "w", encoding="utf-8"
        ) as fh:
            fh.write("lama\n")
        with open(
            os.path.join(self.target, "kompres-pdf", "lama.txt"), "w", encoding="utf-8"
        ) as fh:
            fh.write("berkas lama\n")

        code, out = self.run_unpack()
        self.assertEqual(code, 2)
        self.assertIn("[GAGAL] direktori Skill sudah ada: kompres-pdf", out)
        self.assertIn("Tidak ada yang diubah.", out)
        self.assertEqual(
            self.read(os.path.join(self.target, "kompres-pdf", "SKILL.md")), "lama\n"
        )
        self.assertFalse(os.path.exists(os.path.join(self.target, "baca-pdf")))

        code, out = self.run_unpack("--force")
        self.assertEqual(code, 0)
        self.assertIn("Mengompres PDF.", self.read(
            os.path.join(self.target, "kompres-pdf", "SKILL.md")
        ))
        self.assertFalse(
            os.path.exists(os.path.join(self.target, "kompres-pdf", "lama.txt"))
        )
        self.assertTrue(
            os.path.isfile(os.path.join(self.target, "baca-pdf", "SKILL.md"))
        )

    # --- manifest dan isi arsip ---

    def test_missing_and_bad_manifest(self):
        self.make_zip({"baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n"})
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("manifest.json tidak ada di arsip", err)
        self.assertFalse(os.path.exists(self.target))

        self.make_zip({
            "manifest.json": "{rusak",
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("bukan JSON yang sah", err)

        self.make_zip({
            "manifest.json": "[]",
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("daftar 'skills'", err)

        self.make_zip({
            "manifest.json": json.dumps({"v": 1, "skills": [{"files": 1}]}),
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("tanpa 'name'", err)

    def test_archive_must_match_manifest(self):
        self.make_zip({
            "manifest.json": json.dumps({
                "v": 1,
                "skills": [{"name": "baca-pdf", "description": "x", "files": 2}],
            }),
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("tidak cocok dengan manifest", err)

        self.make_zip({
            "manifest.json": json.dumps({
                "v": 1,
                "skills": [{"name": "baca-pdf", "description": "x", "files": 1}],
            }),
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
            "kompres-pdf/SKILL.md": "---\nname: kompres-pdf\n---\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("jumlah Skill di manifest", err)

        self.make_zip({
            "manifest.json": json.dumps({
                "v": 1,
                "skills": [{"name": "kosong", "description": "x", "files": 1}],
            }),
            "kosong/catatan.txt": "tanpa SKILL.md\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("direktori tanpa SKILL.md", err)

        self.make_zip({
            "manifest.json": json.dumps({
                "v": 1,
                "skills": [{"name": "baca-pdf", "description": "x", "files": 1}],
            }),
            "baca-pdf/SKILL.md": "---\nname: baca-pdf\n---\n",
            "baca-pdf/../evil.txt": "keluar\n",
        })
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("entri arsip tidak aman", err)

    def test_invalid_arguments(self):
        code, err = self.run_unpack_err(archive=os.path.join(self.root, "tidak-ada.zip"))
        self.assertEqual(code, 2)
        self.assertIn("arsip tidak ditemukan", err)

        with open(self.archive, "w", encoding="utf-8") as fh:
            fh.write("bukan zip\n")
        code, err = self.run_unpack_err()
        self.assertEqual(code, 2)
        self.assertIn("tidak bisa membuka arsip", err)

        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.pack()
        file_target = os.path.join(self.root, "bukan-direktori")
        with open(file_target, "w", encoding="utf-8") as fh:
            fh.write("x\n")
        code, err = self.run_unpack_err(target=file_target)
        self.assertEqual(code, 2)
        self.assertIn("tujuan bukan direktori", err)


class LibraryDiffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.left = os.path.join(self.root, "kiri")
        self.right = os.path.join(self.root, "kanan")
        os.makedirs(self.left)
        os.makedirs(self.right)

    def write_skill(self, library, name, description, reference=None, evals=None):
        skill_dir = os.path.join(library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        return skill_dir

    def pack(self, library, archive):
        code, _ = run_quiet(library_pack.main, [library, "--out", archive])
        self.assertEqual(code, 0)
        return archive

    def run_diff(self, left, right):
        return run_quiet(library_diff.main, [left, right])

    def run_diff_err(self, left, right):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_diff.main([left, right])
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- tidak ada selisih ---

    def test_identical_archive_and_library_has_no_difference(self):
        self.write_skill(
            self.left, "baca-pdf", "Mengekstrak teks dari PDF.",
            reference={"kuirk.md": "isi\n"}, evals="[]\n",
        )
        archive = self.pack(self.left, os.path.join(self.root, "pustaka.zip"))
        code, out = self.run_diff(archive, self.left)
        self.assertEqual(code, 0)
        self.assertIn("Skill: 1 <-> 1", out)
        self.assertEqual(out.count("tidak ada"), 4)
        self.assertIn(
            "hanya kiri: 0 | hanya kanan: 0 | deskripsi beda: 0 | berkas beda: 0", out
        )

    # --- selisih ---

    def test_detects_skill_description_and_file_differences(self):
        self.write_skill(self.left, "skill-lama", "Lama.")
        self.write_skill(
            self.left, "skill-ubah", "Versi satu.",
            reference={"lama.md": "isi lama\n", "ubah.md": "satu\n"},
            evals="[]\n",
        )
        archive = self.pack(self.left, os.path.join(self.root, "kiri.zip"))

        self.write_skill(self.right, "skill-baru", "Baru.")
        self.write_skill(
            self.right, "skill-ubah", "Versi dua.",
            reference={"ubah.md": "dua\n", "tambahan.md": "isi baru\n"},
            evals="[]\n",
        )

        code, out = self.run_diff(archive, self.right)
        self.assertEqual(code, 1)
        self.assertIn("== Hanya di %s (1)" % archive, out)
        self.assertIn("   - skill-lama", out)
        self.assertIn("== Hanya di %s (1)" % self.right, out)
        self.assertIn("   - skill-baru", out)
        self.assertIn("== Deskripsi berbeda (1)", out)
        self.assertIn("   - skill-ubah", out)
        self.assertIn("kiri : Versi satu.", out)
        self.assertIn("kanan: Versi dua.", out)
        self.assertIn("== Berkas berbeda (1)", out)
        self.assertIn("+ reference/tambahan.md", out)
        self.assertIn("- reference/lama.md", out)
        self.assertIn("~ reference/ubah.md", out)
        self.assertIn("~ SKILL.md", out)
        self.assertNotIn("evals/evals.json", out)
        self.assertIn(
            "hanya kiri: 1 | hanya kanan: 1 | deskripsi beda: 1 | berkas beda: 4", out
        )

    def test_two_archives_compare(self):
        self.write_skill(self.left, "contoh", "Satu.")
        self.write_skill(self.right, "contoh", "Dua.")
        first = self.pack(self.left, os.path.join(self.root, "satu.zip"))
        second = self.pack(self.right, os.path.join(self.root, "dua.zip"))

        code, out = self.run_diff(first, second)
        self.assertEqual(code, 1)
        self.assertIn("== Deskripsi berbeda (1)", out)
        self.assertIn("kiri : Satu.", out)
        self.assertIn("kanan: Dua.", out)
        self.assertIn("~ SKILL.md", out)
        self.assertIn("hanya kiri: 0 | hanya kanan: 0 | deskripsi beda: 1 | berkas beda: 1", out)

        code, out = self.run_diff(first, first)
        self.assertEqual(code, 0)
        self.assertIn(
            "hanya kiri: 0 | hanya kanan: 0 | deskripsi beda: 0 | berkas beda: 0", out
        )

    # --- hanya membaca dan masukan salah ---

    def test_script_only_reads(self):
        self.write_skill(self.left, "contoh", "Satu.")
        archive = self.pack(self.left, os.path.join(self.root, "satu.zip"))
        self.write_skill(self.right, "contoh", "Dua.")

        with open(archive, "rb") as fh:
            archive_before = fh.read()
        listing_before = sorted(os.listdir(self.root))
        right_listing = sorted(os.listdir(self.right))
        right_text = self.read(os.path.join(self.right, "contoh", "SKILL.md"))

        code, _ = self.run_diff(archive, self.right)
        self.assertEqual(code, 1)
        with open(archive, "rb") as fh:
            self.assertEqual(fh.read(), archive_before)
        self.assertEqual(sorted(os.listdir(self.root)), listing_before)
        self.assertEqual(sorted(os.listdir(self.right)), right_listing)
        self.assertEqual(self.read(os.path.join(self.right, "contoh", "SKILL.md")), right_text)

    def test_invalid_inputs(self):
        code, err = self.run_diff_err(os.path.join(self.root, "tidak-ada"), self.right)
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err)

        not_zip = os.path.join(self.root, "catatan.txt")
        with open(not_zip, "w", encoding="utf-8") as fh:
            fh.write("bukan arsip\n")
        code, err = self.run_diff_err(self.left, not_zip)
        self.assertEqual(code, 2)
        self.assertIn("bukan arsip zip", err)


class LinkCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)

    def write_skill(self, name, skill_md, reference=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(skill_md)
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        return skill_dir

    def run_check(self, *extra):
        return run_quiet(link_check.main, [self.library] + list(extra))

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- tautan yang benar ---

    def test_valid_links_in_skill_and_reference_pass(self):
        self.write_skill(
            "sehat",
            "# Sehat\n\n"
            "Lihat [detail](reference/ada.md) dan [isi](#bagian).\n"
            "Eksternal [docs](https://example.com/x).\n\n"
            "```\n[contoh](reference/tidak-ada.md)\n```\n",
            reference={"ada.md": "Balik ke [SKILL](../SKILL.md).\n"},
        )
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada tautan bermasalah", out)
        self.assertIn(
            "Skill: 1 | berkas: 2 | tautan: 2 | bermasalah: 0 | hilang: 0 | keluar: 0", out
        )

    # --- tautan bermasalah ---

    def test_missing_links_are_reported_with_suggestion(self):
        self.write_skill(
            "rusak",
            "# Rusak\n\nLihat [detail](reference/kuirk.md).\n",
            reference={"kuirk-csv.md": "isi\n"},
        )
        self.write_skill(
            "rusak-ref",
            "# Rusak Ref\n",
            reference={
                "ada.md": "Lihat [x](kurang.md).\n",
                "kurang-satu.md": "isi\n",
            },
        )
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("[tidak ada] SKILL.md:3 -> reference/kuirk.md", out)
        self.assertIn("usulan: reference/kuirk-csv.md", out)
        self.assertIn("[tidak ada] reference/ada.md:1 -> kurang.md", out)
        self.assertIn("usulan: kurang-satu.md", out)
        self.assertIn("bermasalah: 2 | hilang: 2 | keluar: 0", out)

    def test_links_leaving_the_skill_directory_are_flagged(self):
        self.write_skill(
            "keluar",
            "[a](../skill-lain/rahasia.md)\n[b](../rahasia.md)\n",
            reference={"rahasia.md": "isi\n"},
        )
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("[keluar] SKILL.md:1 -> ../skill-lain/rahasia.md", out)
        self.assertIn("[keluar] SKILL.md:2 -> ../rahasia.md", out)
        self.assertIn("usulan: reference/rahasia.md", out)
        self.assertIn("bermasalah: 2 | hilang: 0 | keluar: 2", out)

    # --- hanya membaca dan masukan ---

    def test_script_only_reads(self):
        skill_dir = self.write_skill(
            "rusak",
            "[detail](reference/hilang.md)\n",
            reference={"ada.md": "isi\n"},
        )
        before = self.read(os.path.join(skill_dir, "SKILL.md"))
        listing = sorted(os.listdir(skill_dir))

        code, _ = self.run_check()
        self.assertEqual(code, 1)
        self.assertEqual(self.read(os.path.join(skill_dir, "SKILL.md")), before)
        self.assertEqual(sorted(os.listdir(skill_dir)), listing)

    def test_empty_library_invalid_directory_and_non_skill_entries(self):
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md", out)

        code, _ = run_quiet(link_check.main, [os.path.join(self.root, "tidak-ada")])
        self.assertEqual(code, 2)

        self.write_skill("sehat", "Lihat [isi](#bagian).\n")
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("Skill: 1 |", out)
        self.assertNotIn("tanpa-skill-md", out)


class LibrarySliceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.out = os.path.join(self.root, "sebagian.zip")
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
            evals="[]\n",
        )
        self.write_skill("olah-pdf", "Menggabungkan halaman PDF.")
        self.write_skill("kompres-gambar", "Mengompres gambar PNG.")

    def write_skill(self, name, description, reference=None, evals=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        return skill_dir

    def run_slice(self, *extra):
        return run_quiet(
            library_slice.main, [self.library, "--out", self.out] + list(extra)
        )

    def run_slice_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_slice.main([self.library, "--out", self.out] + list(extra))
        return code, err.getvalue()

    def manifest(self):
        with zipfile.ZipFile(self.out) as archive:
            return json.loads(archive.read("manifest.json").decode("utf-8"))

    def names(self):
        with zipfile.ZipFile(self.out) as archive:
            return sorted(archive.namelist())

    # --- pemilihan dan arsip ---

    def test_slice_by_names_packs_only_selected(self):
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            before = fh.read()
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_slice("--name", "baca-pdf")
        self.assertEqual(code, 0)
        self.assertIn("terpilih: 1 Skill", out)
        self.assertNotIn("tidak ditemukan", out)
        self.assertIn("Skill: 1 | berkas: 3 | manifest: manifest.json", out)
        self.assertEqual(
            self.names(),
            [
                "baca-pdf/SKILL.md",
                "baca-pdf/evals/evals.json",
                "baca-pdf/reference/kuirk.md",
                "manifest.json",
            ],
        )
        manifest = self.manifest()
        self.assertEqual(
            manifest["skills"],
            [{
                "name": "baca-pdf",
                "description": "Mengekstrak teks dan tabel dari PDF.",
                "files": 3,
            }],
        )

        # pustaka asal tidak berubah
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

        # arsip hasil irisan bisa dibuka library_unpack dan hanya berisi Skill terpilih
        target = os.path.join(self.root, "restored")
        code, _ = run_quiet(library_unpack.main, [self.out, target])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(os.path.join(target, "baca-pdf", "SKILL.md")))
        self.assertFalse(os.path.exists(os.path.join(target, "olah-pdf")))
        self.assertFalse(os.path.exists(os.path.join(target, "kompres-gambar")))

    def test_slice_by_pattern_is_case_insensitive(self):
        code, out = self.run_slice("--pattern", "*PDF")
        self.assertEqual(code, 0)
        self.assertIn("terpilih: 2 Skill", out)
        skills = self.manifest()["skills"]
        self.assertEqual(sorted(item["name"] for item in skills), ["baca-pdf", "olah-pdf"])
        names = self.names()
        self.assertIn("olah-pdf/SKILL.md", names)
        self.assertFalse(any(name.startswith("kompres-gambar/") for name in names))

        code, out = run_quiet(
            library_slice.main,
            [self.library, "--out", self.out, "--name", "baca-pdf", "--pattern", "baca*", "--force"],
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(self.manifest()["skills"]), 1, "pilihan ganda tidak menggandakan Skill")

    def test_missing_name_is_reported_without_failing_the_archive(self):
        code, out = self.run_slice(
            "--name", "baca-pdf", "--name", "tidak-ada", "--name", "tidak-ada"
        )
        self.assertEqual(code, 0)
        self.assertEqual(out.count("tidak ditemukan: tidak-ada"), 1)
        self.assertIn("terpilih: 1 Skill", out)
        self.assertEqual(
            [item["name"] for item in self.manifest()["skills"]], ["baca-pdf"]
        )

    def test_no_match_creates_no_archive(self):
        code, out = self.run_slice("--name", "tidak-ada")
        self.assertEqual(code, 0)
        self.assertIn("tidak ditemukan: tidak-ada", out)
        self.assertIn("tidak ada Skill yang cocok; arsip tidak dibuat", out)
        self.assertFalse(os.path.exists(self.out))

    # --- penolakan ---

    def test_requires_selection_valid_library_and_force(self):
        code, err = self.run_slice_err()
        self.assertEqual(code, 2)
        self.assertIn("tidak ada Skill yang dipilih", err)

        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_slice.main(
                [os.path.join(self.root, "tidak-ada"), "--out", self.out, "--name", "x"]
            )
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        self.assertEqual(self.run_slice("--name", "baca-pdf")[0], 0)
        with open(self.out, "rb") as fh:
            before = fh.read()
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_slice.main(
                [self.library, "--out", self.out, "--name", "olah-pdf"]
            )
        self.assertEqual(code, 2)
        self.assertIn("arsip sudah ada", err.getvalue())
        with open(self.out, "rb") as fh:
            self.assertEqual(fh.read(), before)

        code, _ = self.run_slice("--name", "olah-pdf", "--force")
        self.assertEqual(code, 0)
        self.assertEqual(
            [item["name"] for item in self.manifest()["skills"]], ["olah-pdf"]
        )


class LibraryCatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)

    def write_skill(self, name, description, status="trial", sumber_rows=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        lines = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
            "",
        ]
        if sumber_rows is not None:
            lines += ["## Sumber", "", "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                      "|---|---|---|---|---|"]
            lines += list(sumber_rows)
            lines += [""]
        if status is not None:
            lines += ["Status: %s" % status, ""]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return skill_dir

    def run_catalog(self, *extra):
        return run_quiet(library_catalog.main, [self.library] + list(extra))

    def run_catalog_err(self, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = library_catalog.main([self.library] + list(extra))
        return code, out.getvalue(), err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- isi katalog ---

    def test_catalog_table_has_name_description_status_and_source_count(self):
        self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dan tabel dari PDF.",
            status="trial",
            sumber_rows=[
                "| K1 | https://docs.example/1 | 2026-12-18 | 1.0 | A |",
                "| K2 | https://docs.example/2 | 2026-12-18 | 1.0 | B |",
                "| K3 | https://docs.example/3 | 2026-12-18 | 1.0 | B |",
            ],
        )
        self.write_skill(
            "kompres-pdf", "Mengompres PDF dan PNG.", status="draft", sumber_rows=None
        )
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            before = fh.read()
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_catalog()
        self.assertEqual(code, 0)
        self.assertIn("# Katalog Skill", out)
        self.assertIn("| Nama | Deskripsi | Status | Klaim Sumber |", out)
        self.assertIn("|---|---|---|---|", out)
        self.assertIn("| baca-pdf | Mengekstrak teks dan tabel dari PDF. | trial | 3 |", out)
        self.assertIn("| kompres-pdf | Mengompres PDF dan PNG. | draft | 0 |", out)
        self.assertLess(out.index("baca-pdf"), out.index("kompres-pdf"))

        out_file = os.path.join(self.root, "katalog.md")
        code, messages = self.run_catalog_out(out_file)
        self.assertEqual(code, 0)
        self.assertIn("Katalog: %s (2 Skill)" % out_file, messages)
        self.assertEqual(self.read(out_file), out)

        # berkas Skill asal tidak berubah
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        with open(os.path.join(self.library, "baca-pdf", "SKILL.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def run_catalog_out(self, path):
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = library_catalog.main([self.library, "--out", path])
        return code, out.getvalue()

    def test_pipe_in_description_is_escaped_and_missing_status_is_dash(self):
        self.write_skill("pipa", "Mengolah A | B.", status=None, sumber_rows=None)
        code, out = self.run_catalog()
        self.assertEqual(code, 0)
        self.assertIn("| pipa | Mengolah A \\| B. | - | 0 |", out)

    # --- pustaka kosong, entri non-Skill, dan penolakan ---

    def test_empty_library_and_non_skill_entries(self):
        code, out, err = self.run_catalog_err()
        self.assertEqual(code, 0)
        self.assertIn("| Nama | Deskripsi | Status | Klaim Sumber |", out)
        table_lines = [line for line in out.splitlines() if line.startswith("|")]
        self.assertEqual(len(table_lines), 2, "hanya header dan pemisah tabel")
        self.assertIn("tidak ada direktori berisi SKILL.md", err)

        self.write_skill("sehat", "Mengolah X.", status="trial")
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(os.path.join(self.library, "catatan.txt"), "w", encoding="utf-8") as fh:
            fh.write("bukan skill\n")
        out_file = os.path.join(self.root, "katalog.md")
        code, messages = self.run_catalog_out(out_file)
        self.assertEqual(code, 0)
        self.assertIn("(1 Skill)", messages)
        text = self.read(out_file)
        self.assertIn("| sehat | Mengolah X. | trial | 0 |", text)
        self.assertNotIn("tanpa-skill-md", text)

    def test_invalid_library_and_write_failure(self):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_catalog.main([os.path.join(self.root, "tidak-ada")])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        folder = os.path.join(self.root, "folder")
        os.makedirs(folder)
        code, _, err_text = self.run_catalog_err("--out", folder)
        self.assertEqual(code, 1)
        self.assertIn("gagal menulis", err_text)


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.left = os.path.join(self.root, "lama")
        self.right = os.path.join(self.root, "baru")
        os.makedirs(self.left)
        os.makedirs(self.right)

    def write_skill(self, library, name, description, reference=None):
        skill_dir = os.path.join(library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        return skill_dir

    def pack(self, library, archive):
        code, _ = run_quiet(library_pack.main, [library, "--out", archive])
        self.assertEqual(code, 0)
        return archive

    def run_notes(self, left, right, *extra):
        return run_quiet(release_notes.main, [left, right] + list(extra))

    def run_notes_err(self, left, right, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_notes.main([left, right] + list(extra))
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def build_diff_pair(self):
        self.write_skill(self.left, "skill-lama", "Lama.")
        self.write_skill(
            self.left, "skill-ubah", "Versi satu.",
            reference={"lama.md": "isi lama\n", "sama.md": "sama\n"},
        )
        archive = self.pack(self.left, os.path.join(self.root, "kiri.zip"))
        self.write_skill(self.right, "skill-baru", "Baru.")
        self.write_skill(
            self.right, "skill-ubah", "Versi dua.",
            reference={"sama.md": "sama\n", "baru.md": "isi baru\n"},
        )
        return archive

    # --- isi catatan rilis ---

    def test_notes_group_changes_per_skill(self):
        archive = self.build_diff_pair()
        code, out = self.run_notes(archive, self.right)
        self.assertEqual(code, 0)
        self.assertIn("# Catatan Rilis", out)
        self.assertIn("Perbandingan: %s -> %s" % (archive, self.right), out)
        self.assertIn("## Skill baru", out)
        self.assertIn("- `skill-baru` — Baru.", out)
        self.assertIn("## Skill dihapus", out)
        self.assertIn("- `skill-lama`", out)
        self.assertIn("## Deskripsi berubah", out)
        self.assertIn("### `skill-ubah`", out)
        self.assertIn("- Sebelum: Versi satu.", out)
        self.assertIn("- Sesudah: Versi dua.", out)
        self.assertIn("## Berkas berubah", out)
        self.assertIn("- ditambah: `reference/baru.md`", out)
        self.assertIn("- dihapus: `reference/lama.md`", out)
        self.assertIn("- berubah: `SKILL.md`", out)
        self.assertNotIn("sama.md", out)
        self.assertTrue(
            out.index("## Skill baru")
            < out.index("## Skill dihapus")
            < out.index("## Deskripsi berubah")
            < out.index("## Berkas berubah")
        )

    def test_two_archives_and_no_differences(self):
        self.write_skill(self.left, "contoh", "Satu.")
        first = self.pack(self.left, os.path.join(self.root, "satu.zip"))
        self.write_skill(self.right, "contoh", "Dua.")
        second = self.pack(self.right, os.path.join(self.root, "dua.zip"))

        code, out = self.run_notes(first, second)
        self.assertEqual(code, 0)
        self.assertIn("### `contoh`", out)
        self.assertIn("- Sebelum: Satu.", out)
        self.assertIn("- Sesudah: Dua.", out)
        self.assertIn("- berubah: `SKILL.md`", out)

        code, out = self.run_notes(first, first)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("- tidak ada"), 4)
        self.assertNotIn("### ", out)

    # --- berkas --out, hanya membaca, dan masukan salah ---

    def test_out_writes_file_with_confirmation(self):
        archive = self.build_diff_pair()
        _, expected = self.run_notes(archive, self.right)
        out_file = os.path.join(self.root, "rilis", "catatan.md")
        code, messages = self.run_notes(archive, self.right, "--out", out_file)
        self.assertEqual(code, 0)
        self.assertIn(
            "Catatan rilis: %s (1 Skill baru | 1 dihapus | 1 deskripsi | 1 berkas)"
            % out_file,
            messages,
        )
        self.assertEqual(self.read(out_file), expected)

    def test_script_only_reads_and_rejects_bad_input(self):
        archive = self.build_diff_pair()
        with open(archive, "rb") as fh:
            archive_before = fh.read()
        listing_before = sorted(os.listdir(self.right))
        skill_before = self.read(os.path.join(self.right, "skill-ubah", "SKILL.md"))

        code, _ = self.run_notes(archive, self.right)
        self.assertEqual(code, 0)
        with open(archive, "rb") as fh:
            self.assertEqual(fh.read(), archive_before)
        self.assertEqual(sorted(os.listdir(self.right)), listing_before)
        self.assertEqual(
            self.read(os.path.join(self.right, "skill-ubah", "SKILL.md")), skill_before
        )

        code, err = self.run_notes_err(os.path.join(self.root, "tidak-ada"), self.right)
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err)

        not_zip = os.path.join(self.root, "catatan.txt")
        with open(not_zip, "w", encoding="utf-8") as fh:
            fh.write("bukan arsip\n")
        code, err = self.run_notes_err(self.left, not_zip)
        self.assertEqual(code, 2)
        self.assertIn("bukan arsip zip", err)


class ReleaseCutTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        self.releases = os.path.join(self.root, "rilis")
        os.makedirs(self.library)
        self.today = date.today().isoformat()
        self.archive = os.path.join(self.releases, "release-%s.zip" % self.today)
        self.notes = os.path.join(self.releases, "release-%s.md" % self.today)

    def write_skill(self, name, description, reference=None, library=None):
        skill_dir = os.path.join(library or self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        return skill_dir

    def cut(self, *extra):
        return run_quiet(
            release_cut.main, [self.library, "--out-dir", self.releases] + list(extra)
        )

    def cut_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_cut.main(
                [self.library, "--out-dir", self.releases] + list(extra)
            )
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def pack_previous(self, day):
        archive = os.path.join(self.releases, "release-%s.zip" % day)
        code, _ = run_quiet(
            library_pack.main, [self.library, "--out", archive]
        )
        self.assertEqual(code, 0)
        return archive

    # --- rilis pertama dan rilis berikutnya ---

    def test_first_release_writes_dated_archive_and_notes(self):
        self.write_skill(
            "baca-pdf", "Mengekstrak teks dan tabel dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
        )
        self.write_skill("kompres-pdf", "Mengompres PDF ke ukuran kecil.")

        code, out = self.cut()
        self.assertEqual(code, 0)
        self.assertIn("sebelumnya: tidak ada", out)
        self.assertIn("arsip: %s" % self.archive, out)
        self.assertIn("catatan: %s" % self.notes, out)
        self.assertIn("Skill: 2 | baru: 2 | dihapus: 0 | deskripsi: 0 | berkas: 0", out)

        self.assertTrue(os.path.isfile(self.archive))
        self.assertFalse(os.path.exists(self.archive + ".tmp"))
        with zipfile.ZipFile(self.archive) as archive:
            names = sorted(archive.namelist())
            self.assertEqual(
                names,
                [
                    "baca-pdf/SKILL.md",
                    "baca-pdf/reference/kuirk.md",
                    "kompres-pdf/SKILL.md",
                    "manifest.json",
                ],
            )
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        self.assertEqual(manifest["date"], self.today)
        self.assertEqual(
            [item["name"] for item in manifest["skills"]], ["baca-pdf", "kompres-pdf"]
        )

        text = self.read(self.notes)
        self.assertIn("# Catatan Rilis", text)
        self.assertIn(
            "Perbandingan: (rilis pertama) -> %s" % self.archive, text
        )
        self.assertIn("- `baca-pdf` — Mengekstrak teks dan tabel dari PDF.", text)
        self.assertIn("- `kompres-pdf` — Mengompres PDF ke ukuran kecil.", text)
        self.assertEqual(text.count("- tidak ada"), 3)

    def test_next_release_compares_with_previous_archive(self):
        self.write_skill("skill-lama", "Lama.")
        self.write_skill(
            "skill-ubah", "Versi satu.", reference={"lama.md": "isi lama\n"}
        )
        previous = self.pack_previous("2020-01-01")
        with open(previous, "rb") as fh:
            previous_bytes = fh.read()

        shutil.rmtree(self.library)
        os.makedirs(self.library)
        self.write_skill("skill-baru", "Baru.")
        self.write_skill(
            "skill-ubah", "Versi dua.", reference={"baru.md": "isi baru\n"}
        )

        code, out = self.cut()
        self.assertEqual(code, 0)
        self.assertIn("sebelumnya: %s" % previous, out)
        self.assertIn("Skill: 2 | baru: 1 | dihapus: 1 | deskripsi: 1 | berkas: 1", out)

        text = self.read(self.notes)
        self.assertIn("Perbandingan: %s -> %s" % (previous, self.archive), text)
        self.assertIn("## Skill baru", text)
        self.assertIn("- `skill-baru` — Baru.", text)
        self.assertIn("- `skill-lama`", text)
        self.assertIn("### `skill-ubah`", text)
        self.assertIn("- Sebelum: Versi satu.", text)
        self.assertIn("- Sesudah: Versi dua.", text)
        self.assertIn("- ditambah: `reference/baru.md`", text)
        self.assertIn("- dihapus: `reference/lama.md`", text)
        self.assertIn("- berubah: `SKILL.md`", text)

        with open(previous, "rb") as fh:
            self.assertEqual(fh.read(), previous_bytes)

    # --- arsip yang sudah ada ---

    def test_existing_release_needs_force(self):
        self.write_skill("baca-pdf", "Versi satu.")
        self.assertEqual(self.cut()[0], 0)
        with open(self.archive, "rb") as fh:
            first_bytes = fh.read()
        first_notes = self.read(self.notes)

        self.write_skill("baca-pdf", "Versi dua.")
        code, err = self.cut_err()
        self.assertEqual(code, 2)
        self.assertIn("arsip rilis sudah ada", err)
        self.assertIn("--force", err)
        with open(self.archive, "rb") as fh:
            self.assertEqual(fh.read(), first_bytes)
        self.assertEqual(self.read(self.notes), first_notes)

        code, out = self.cut("--force")
        self.assertEqual(code, 0)
        self.assertIn("arsip: %s" % self.archive, out)
        with open(self.archive, "rb") as fh:
            self.assertNotEqual(fh.read(), first_bytes)
        with zipfile.ZipFile(self.archive) as archive:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        self.assertEqual(
            manifest["skills"][0]["description"], "Versi dua."
        )

    # --- masukan salah ---

    def test_rejects_missing_library_and_bad_previous_archive(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_cut.main(
                [missing, "--out-dir", self.releases]
            )
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())
        self.assertFalse(os.path.exists(self.archive))

        os.makedirs(self.releases, exist_ok=True)
        with open(
            os.path.join(self.releases, "release-2020-01-01.zip"), "w",
            encoding="utf-8",
        ) as fh:
            fh.write("bukan arsip\n")
        code, err = self.cut_err()
        self.assertEqual(code, 2)
        self.assertIn("arsip sebelumnya", err)
        self.assertIn("bukan arsip zip", err)
        self.assertFalse(os.path.exists(self.archive))
        self.assertFalse(os.path.exists(self.notes))

    # --- berkas Skill asal tidak diubah ---

    def test_library_is_only_read(self):
        skill_dir = self.write_skill(
            "baca-pdf", "Mengekstrak teks dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
        )
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        reference_before = self.read(os.path.join(skill_dir, "reference", "kuirk.md"))
        listing_before = sorted(os.listdir(self.library))

        self.assertEqual(self.cut()[0], 0)

        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        self.assertEqual(sorted(os.listdir(skill_dir)), ["SKILL.md", "reference"])
        self.assertEqual(self.read(os.path.join(skill_dir, "SKILL.md")), skill_before)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "reference", "kuirk.md")),
            reference_before,
        )
        self.assertEqual(sorted(os.listdir(self.releases)), [
            "release-%s.md" % self.today, "release-%s.zip" % self.today,
        ])


class CatalogInsertTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def write_target(self, text):
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_insert(self, *extra):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target] + list(extra)
        )

    def run_insert_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_insert.main(
                [self.library, "--file", self.target] + list(extra)
            )
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def target_with_markers(self):
        return (
            "# Proyek\n"
            "\n"
            "Teks atas.\n"
            "%s\n"
            "%s\n"
            "## Bagian lain\n"
            "\n"
            "Teks bawah.\n"
            % (catalog_insert.START_MARKER, catalog_insert.END_MARKER)
        )

    # --- menyisipkan dan mengganti blok ---

    def test_inserts_catalog_between_markers(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dan tabel dari PDF.")
        self.write_skill("kompres-pdf", "Mengompres PDF ke ukuran kecil.")
        skill_md = os.path.join(self.library, "baca-pdf", "SKILL.md")
        skill_before = self.read(skill_md)
        listing_before = sorted(os.listdir(self.library))
        self.write_target(self.target_with_markers())

        code, out = self.run_insert()
        self.assertEqual(code, 0)
        self.assertIn("Katalog disisipkan: %s (2 Skill)" % self.target, out)

        text = self.read(self.target)
        lines = text.split("\n")
        start = lines.index(catalog_insert.START_MARKER)
        end = lines.index(catalog_insert.END_MARKER)
        self.assertEqual(lines[:start + 1], [
            "# Proyek", "", "Teks atas.", catalog_insert.START_MARKER,
        ])
        self.assertEqual(lines[end:], [
            catalog_insert.END_MARKER, "## Bagian lain", "", "Teks bawah.", "",
        ])
        block = lines[start + 1:end]
        self.assertEqual(block[0], "# Katalog Skill")
        self.assertEqual(block[2], "| Nama | Deskripsi | Status | Klaim Sumber |")
        self.assertEqual(block[3], "|---|---|---|---|")
        self.assertEqual(
            block[4], "| baca-pdf | Mengekstrak teks dan tabel dari PDF. | - | 0 |"
        )
        self.assertEqual(
            block[5], "| kompres-pdf | Mengompres PDF ke ukuran kecil. | - | 0 |"
        )
        self.assertEqual(text.count(catalog_insert.START_MARKER), 1)
        self.assertEqual(text.count(catalog_insert.END_MARKER), 1)

        # pustaka Skill tidak berubah
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        self.assertEqual(self.read(skill_md), skill_before)

    def test_replaces_existing_block(self):
        self.write_skill("baca-pdf", "Versi satu.")
        before = self.target_with_markers()
        self.write_target(before)
        self.assertEqual(self.run_insert()[0], 0)

        self.write_skill("baca-pdf", "Versi dua.")
        self.write_skill("skill-baru", "Skill tambahan.")
        code, out = self.run_insert()
        self.assertEqual(code, 0)
        self.assertIn("Katalog diganti: %s (2 Skill)" % self.target, out)

        text = self.read(self.target)
        self.assertNotIn("Versi satu.", text)
        self.assertIn("| baca-pdf | Versi dua. | - | 0 |", text)
        self.assertIn("| skill-baru | Skill tambahan. | - | 0 |", text)
        self.assertEqual(text.count(catalog_insert.START_MARKER), 1)
        self.assertEqual(text.count(catalog_insert.END_MARKER), 1)
        self.assertTrue(text.startswith("# Proyek\n\nTeks atas.\n"))
        self.assertTrue(text.endswith("## Bagian lain\n\nTeks bawah.\n"))

    # --- katalog sama persis ---

    def test_same_catalog_leaves_file_untouched(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.run_insert()[0], 0)
        first = self.read(self.target)
        os.utime(self.target, (1000000000, 1000000000))

        code, out = self.run_insert()
        self.assertEqual(code, 0)
        self.assertIn("Katalog sudah sama: %s" % self.target, out)
        self.assertIn("berkas tidak diubah", out)
        self.assertEqual(self.read(self.target), first)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)

    # --- penanda tidak sah ---

    def test_marker_problems_leave_file_unchanged(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")

        cases = [
            (
                "# Proyek\n\nTanpa penanda.\n",
                "penanda mulai tidak ditemukan",
            ),
            (
                "# Proyek\n%s\nIsi lama.\n" % catalog_insert.START_MARKER,
                "penanda selesai tidak ditemukan",
            ),
            (
                "# Proyek\n%s\n%s\n" % (
                    catalog_insert.END_MARKER, catalog_insert.START_MARKER,
                ),
                "penanda selesai muncul sebelum penanda mulai",
            ),
            (
                "# Proyek\n%s\n%s\n%s\n" % (
                    catalog_insert.START_MARKER, catalog_insert.END_MARKER,
                    catalog_insert.START_MARKER,
                ),
                "penanda mulai lebih dari satu",
            ),
        ]
        for text, message in cases:
            self.write_target(text)
            code, err = self.run_insert_err()
            self.assertEqual(code, 2, message)
            self.assertIn(message, err)
            self.assertEqual(self.read(self.target), text)

    # --- berkas tujuan dan pustaka salah ---

    def test_rejects_bad_library_and_target(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_insert.main([missing, "--file", self.target])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        missing_target = os.path.join(self.root, "tidak-ada.md")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_insert.main([self.library, "--file", missing_target])
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err.getvalue())

        directory_target = os.path.join(self.root, "folder")
        os.makedirs(directory_target)
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_insert.main([self.library, "--file", directory_target])
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err.getvalue())


class SkillGrepTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)

    def write_skill(self, name, description, reference=None, evals=None, extra=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        if extra is not None:
            with open(os.path.join(skill_dir, extra[0]), "w", encoding="utf-8") as fh:
                fh.write(extra[1])
        return skill_dir

    def run_grep(self, pattern, library=None):
        return run_quiet(
            skill_grep.main, [library or self.library, pattern]
        )

    def run_grep_err(self, pattern, library=None):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_grep.main([library or self.library, pattern])
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- laporan berkas:baris ---

    def test_reports_file_and_line_matches(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            reference={"kuirk.md": "baris satu\ncari target di sini\n"},
            evals='[{"skills": ["baca-pdf"], "query": "cari target"}]\n',
        )
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        reference_before = self.read(os.path.join(skill_dir, "reference", "kuirk.md"))
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_grep("cari target")
        self.assertEqual(code, 0)
        self.assertIn(
            '== Cari pola "cari target" di %s (1 Skill)' % self.library, out
        )
        self.assertIn(
            'baca-pdf/evals/evals.json:1: [{"skills": ["baca-pdf"], '
            '"query": "cari target"}]',
            out,
        )
        self.assertIn(
            "baca-pdf/reference/kuirk.md:2: cari target di sini", out
        )
        self.assertIn("   cocok: 2 | berkas: 2 | Skill: 1", out)
        self.assertLess(
            out.index("baca-pdf/evals/evals.json:1:"),
            out.index("baca-pdf/reference/kuirk.md:2:"),
        )

        # skrip hanya membaca
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        self.assertEqual(self.read(os.path.join(skill_dir, "SKILL.md")), skill_before)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "reference", "kuirk.md")),
            reference_before,
        )

    # --- pola regex dan peka huruf ---

    def test_regex_pattern_and_case_sensitivity(self):
        self.write_skill(
            "angka",
            "Menghitung VERSI.",
            reference={"versi.md": "v1\nv20\nvX\n"},
        )

        code, out = self.run_grep(r"v[0-9]+")
        self.assertEqual(code, 0)
        self.assertIn("angka/reference/versi.md:1: v1", out)
        self.assertIn("angka/reference/versi.md:2: v20", out)
        self.assertNotIn("vX", out)
        self.assertIn("   cocok: 2 | berkas: 1 | Skill: 1", out)

        code, out = self.run_grep(r"^name: \w+$")
        self.assertEqual(code, 0)
        self.assertIn("angka/SKILL.md:2: name: angka", out)
        self.assertIn("   cocok: 1 | berkas: 1 | Skill: 1", out)

        code, out = self.run_grep("versi")
        self.assertEqual(code, 1)
        self.assertIn("   tidak ada yang cocok", out)
        self.assertIn("   cocok: 0 | berkas: 0 | Skill: 0", out)

        code, out = self.run_grep("Menghitung")
        self.assertEqual(code, 0)
        self.assertIn("angka/SKILL.md:3: description: Menghitung VERSI.", out)

    # --- tidak ada yang cocok ---

    def test_no_match_returns_one(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        code, out = self.run_grep("kuirk")
        self.assertEqual(code, 1)
        self.assertIn("   tidak ada yang cocok", out)
        self.assertIn("   cocok: 0 | berkas: 0 | Skill: 0", out)

    # --- hanya SKILL.md, reference/, dan evals/ ---

    def test_only_skill_files_are_searched(self):
        self.write_skill(
            "baca-pdf",
            "Menemukan target.",
            extra=("catatan.txt", "target di luar bagian Skill\n"),
        )
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(
            os.path.join(self.library, "tanpa-skill-md", "x.md"), "w",
            encoding="utf-8",
        ) as fh:
            fh.write("target di direktori tanpa SKILL.md\n")
        with open(
            os.path.join(self.library, "luar.md"), "w", encoding="utf-8"
        ) as fh:
            fh.write("target di akar pustaka\n")

        code, out = self.run_grep("target")
        self.assertEqual(code, 0)
        self.assertIn("baca-pdf/SKILL.md:3: description: Menemukan target.", out)
        self.assertIn("   cocok: 1 | berkas: 1 | Skill: 1", out)
        self.assertNotIn("catatan.txt", out)
        self.assertNotIn("tanpa-skill-md", out)
        self.assertNotIn("luar.md", out)

    # --- masukan salah ---

    def test_rejects_bad_library_and_bad_pattern(self):
        missing = os.path.join(self.root, "tidak-ada")
        code, err = self.run_grep_err("x", library=missing)
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err)

        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        code, err = self.run_grep_err("(")
        self.assertEqual(code, 2)
        self.assertIn("pola tidak sah", err)


class LinkFixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)

    def write_skill(self, name, description, links=None, reference=None, extra=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
            name, description, name.title(),
        )
        for link in links or []:
            body += link + "\n"
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(body)
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if extra is not None:
            with open(os.path.join(skill_dir, extra[0]), "w", encoding="utf-8") as fh:
                fh.write(extra[1])
        return skill_dir

    def run_fix(self, *extra):
        return run_quiet(link_fix.main, [self.library] + list(extra))

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- mengganti tautan menurut usulan ---

    def test_fixes_missing_link_from_suggestion(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            links=["Lihat [kuirk](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        reference_before = self.read(
            os.path.join(skill_dir, "reference", "kuirk-csv.md")
        )
        other_dir = self.write_skill("kompres-pdf", "Mengompres PDF.")

        code, out = self.run_fix()
        self.assertEqual(code, 0)
        self.assertIn(
            "   diganti: SKILL.md:7 -> reference/kuirk-csv.md "
            "(dulu reference/kuirk.md)",
            out,
        )
        self.assertIn("   Skill: 2 | diganti: 1 | dibiarkan: 0 | berkas: 1", out)

        text = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.assertIn("Lihat [kuirk](reference/kuirk-csv.md).", text)
        self.assertNotIn("reference/kuirk.md)", text)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "reference", "kuirk-csv.md")),
            reference_before,
        )
        self.assertEqual(
            self.read(os.path.join(other_dir, "SKILL.md")),
            "---\nname: kompres-pdf\ndescription: Mengompres PDF.\n---\n\n"
            "# Kompres-Pdf\n",
        )

    # --- tautan tanpa usulan dibiarkan ---

    def test_link_without_suggestion_is_left_alone(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            links=[
                "Lihat [kuirk](reference/kuirk.md).",
                "Lihat [hilang](docs/xyz.md).",
            ],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )

        code, out = self.run_fix()
        self.assertEqual(code, 1)
        self.assertIn(
            "   diganti: SKILL.md:7 -> reference/kuirk-csv.md "
            "(dulu reference/kuirk.md)",
            out,
        )
        self.assertIn(
            "   dibiarkan: SKILL.md:8 -> docs/xyz.md (tanpa usulan)", out
        )
        self.assertIn("   Skill: 1 | diganti: 1 | dibiarkan: 1 | berkas: 1", out)

        text = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.assertIn("[kuirk](reference/kuirk-csv.md)", text)
        self.assertIn("[hilang](docs/xyz.md)", text)

        # hanya tautan tanpa usulan yang tersisa: berkas tidak ditulis
        other_dir = self.write_skill(
            "kompres-pdf",
            "Mengompres PDF.",
            links=["Lihat [hilang](docs/xyz.md)."],
            reference={"kuirk-csv.md": "lain\n"},
        )
        before = self.read(os.path.join(other_dir, "SKILL.md"))
        code, out = self.run_fix()
        self.assertEqual(code, 1)
        self.assertIn(
            "   dibiarkan: SKILL.md:7 -> docs/xyz.md (tanpa usulan)", out
        )
        self.assertIn("   Skill: 2 | diganti: 0 | dibiarkan: 2 | berkas: 0", out)
        self.assertEqual(self.read(os.path.join(other_dir, "SKILL.md")), before)

    # --- --check tidak menulis ---

    def test_check_reports_plan_without_writing(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            links=["Lihat [kuirk](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        skill_md = os.path.join(skill_dir, "SKILL.md")
        before = self.read(skill_md)

        code, out = self.run_fix("--check")
        self.assertEqual(code, 1)
        self.assertIn(
            "   akan diganti: SKILL.md:7 -> reference/kuirk-csv.md "
            "(dulu reference/kuirk.md)",
            out,
        )
        self.assertIn(
            "   Skill: 1 | akan diganti: 1 | dibiarkan: 0 | berkas: 1", out
        )
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertEqual(self.read(skill_md), before)

        code, out = self.run_fix()
        self.assertEqual(code, 0)
        self.assertNotIn("akan diganti", out)
        self.assertNotIn("--check", out)
        self.assertIn("[kuirk](reference/kuirk-csv.md)", self.read(skill_md))

    # --- berkas reference/, blok kode, dan berkas lain ---

    def test_reference_links_only_outside_fences(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            reference={
                "ada.md": "Teks.\n[k](kuirk.md)\n```\n[blok](kuirk.md)\n```\n",
                "kuirk-csv.md": "kuirk csv\n",
            },
            extra=("catatan.txt", "[luar](reference/kuirk.md)\n"),
        )
        reference_file = os.path.join(skill_dir, "reference", "ada.md")
        other_skill = self.write_skill(
            "kompres-pdf",
            "Mengompres PDF.",
            links=["Lihat [x](reference/hilang.md)."],
            reference={"hilang.md": "ada\n"},
        )

        code, out = self.run_fix()
        self.assertEqual(code, 0)
        self.assertIn(
            "   diganti: reference/ada.md:2 -> kuirk-csv.md (dulu kuirk.md)", out
        )
        self.assertNotIn("ada.md:4", out)
        self.assertIn("   Skill: 2 | diganti: 1 | dibiarkan: 0 | berkas: 1", out)

        text = self.read(reference_file)
        self.assertIn("[k](kuirk-csv.md)", text)
        self.assertIn("[blok](kuirk.md)", text)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "catatan.txt")),
            "[luar](reference/kuirk.md)\n",
        )
        self.assertTrue(
            self.read(os.path.join(other_skill, "SKILL.md")).endswith(
                "Lihat [x](reference/hilang.md).\n"
            )
        )

    # --- direktori salah ---

    def test_rejects_bad_library(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = link_fix.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())


class LibraryStatsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)

    def write_skill(self, name, description, status=None, sumber=None,
                    reference=None, evals=None, extra=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
        ]
        if status is not None:
            body += ["", "Status: %s" % status]
        if sumber is not None:
            body += [
                "",
                "## Sumber",
                "",
                "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                "|---|---|---|---|---|",
            ]
            for claim, label in sumber:
                body.append(
                    "| %s | probe: %s | 2026-12-18 | 1 | %s |"
                    % (claim, claim, label)
                )
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
            ) as fh:
                fh.write(evals)
        if extra is not None:
            with open(os.path.join(skill_dir, extra[0]), "w", encoding="utf-8") as fh:
                fh.write(extra[1])
        return skill_dir

    def run_stats(self):
        return run_quiet(library_stats.main, [self.library])

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def line_count(self, path):
        return len(self.read(path).splitlines())

    # --- jumlah Skill, berkas, dan baris per bagian ---

    def test_counts_files_lines_status_and_confidence(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            "Mengekstrak teks dari PDF.",
            status="trial",
            sumber=[("Teks", "A"), ("Tabel", "B")],
            reference={"kuirk.md": "baris satu\nbaris dua\nbaris tiga\n"},
            evals="[{}]\n",
        )
        other_dir = self.write_skill("kompres-pdf", "Mengompres berkas PDF.")
        skill_md = os.path.join(skill_dir, "SKILL.md")
        skill_before = self.read(skill_md)
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_stats()
        self.assertEqual(code, 0)
        self.assertIn("== Statistik pustaka %s" % self.library, out)
        self.assertIn("   Skill: 2", out)
        skill_lines = (
            self.line_count(skill_md)
            + self.line_count(os.path.join(other_dir, "SKILL.md"))
        )
        self.assertIn(
            "   SKILL.md: 2 berkas | %d baris" % skill_lines, out
        )
        self.assertIn("   reference/: 1 berkas | 3 baris", out)
        self.assertIn("   evals/: 1 berkas | 1 baris", out)
        self.assertIn(
            "   berkas: 4 | baris: %d" % (skill_lines + 3 + 1), out
        )
        self.assertIn("   status: (tanpa status) 1 | trial 1", out)
        self.assertIn("   deskripsi: rata-rata 24 karakter", out)
        self.assertIn(
            "   keyakinan: A 1 | B 1 | C 0 | U 0 | tanpa label 0", out
        )

        # skrip hanya membaca
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)
        self.assertEqual(self.read(skill_md), skill_before)

    # --- label keyakinan dan bagian Sumber yang tidak ada ---

    def test_confidence_labels_and_missing_sumber_table(self):
        self.write_skill(
            "satu",
            "Satu.",
            status="stable",
            sumber=[("A", "A"), ("C", "C"), ("U", "U"), ("Kosong", "-")],
        )
        self.write_skill("dua", "Dua kata.")

        code, out = self.run_stats()
        self.assertEqual(code, 0)
        self.assertIn(
            "   keyakinan: A 1 | B 0 | C 1 | U 1 | tanpa label 1", out
        )
        self.assertIn("   status: (tanpa status) 1 | stable 1", out)
        self.assertIn("   deskripsi: rata-rata 7 karakter", out)

    # --- berkas di luar bagian dan tanpa frontmatter ---

    def test_only_skill_sections_are_counted(self):
        skill_dir = self.write_skill(
            "polos",
            "",
            extra=("catatan.txt", "a\nb\nc\nd\ne\n"),
        )
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("# Tanpa frontmatter\n")
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        with open(
            os.path.join(self.library, "tanpa-skill-md", "x.md"), "w",
            encoding="utf-8",
        ) as fh:
            fh.write("satu\ndua\n")

        code, out = self.run_stats()
        self.assertEqual(code, 0)
        self.assertIn("   Skill: 1", out)
        self.assertIn("   berkas: 1 | baris: 1", out)
        self.assertIn("   SKILL.md: 1 berkas | 1 baris", out)
        self.assertIn("   reference/: 0 berkas | 0 baris", out)
        self.assertIn("   evals/: 0 berkas | 0 baris", out)
        self.assertIn("   deskripsi: rata-rata 0 karakter", out)
        self.assertIn("   status: (tanpa status) 1", out)

    # --- direktori salah dan pustaka kosong ---

    def test_rejects_bad_library_and_empty_library(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_stats.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        code, out = self.run_stats()
        self.assertEqual(code, 0)
        self.assertIn("tidak ada direktori berisi SKILL.md di sini", out)


class CatalogCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def write_target(self, text):
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def target_with_block(self, block_lines):
        content = ["# Proyek", "", "Teks atas."]
        content.append(catalog_check.catalog_insert.START_MARKER)
        content.extend(block_lines)
        content.append(catalog_check.catalog_insert.END_MARKER)
        content.append("## Bagian lain")
        self.write_target("\n".join(content) + "\n")

    def insert_catalog(self):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target]
        )

    def run_check(self, *extra):
        return run_quiet(
            catalog_check.main, [self.library, "--file", self.target] + list(extra)
        )

    def run_check_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_check.main(
                [self.library, "--file", self.target] + list(extra)
            )
        return code, err.getvalue()

    # --- katalog mutakhir ---

    def test_up_to_date_catalog_returns_zero(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("kompres-pdf", "Mengompres PDF.")
        self.write_target("# Proyek\n")
        self.write_target(
            "# Proyek\n%s\n%s\n" % (
                catalog_check.catalog_insert.START_MARKER,
                catalog_check.catalog_insert.END_MARKER,
            )
        )
        code, out = self.insert_catalog()
        self.assertEqual(code, 0)
        before = self.read(self.target)

        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("== Periksa katalog %s" % self.target, out)
        self.assertIn("   pustaka: %s (2 Skill)" % self.library, out)
        self.assertIn("   katalog sudah mutakhir", out)
        self.assertIn(
            "   Skill: 2 | hilang: 0 | kelebihan: 0 | berbeda: 0", out
        )
        self.assertEqual(self.read(self.target), before)

    # --- Skill hilang, kelebihan, dan baris berbeda ---

    def test_reports_missing_extra_and_changed_rows(self):
        self.write_skill("baca-pdf", "Versi baru.")
        self.write_skill("skill-baru", "Skill baru.")
        listing_before = sorted(os.listdir(self.library))
        self.target_with_block([
            "| Nama | Deskripsi | Status | Klaim Sumber |",
            "|---|---|---|---|",
            "| baca-pdf | Versi lama. | - | 0 |",
            "| skill-lama | Skill lama. | - | 0 |",
        ])
        before = self.read(self.target)

        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertNotIn("katalog sudah mutakhir", out)
        self.assertIn("   hilang: 1", out)
        self.assertIn("      - skill-baru", out)
        self.assertIn("   kelebihan: 1", out)
        self.assertIn("      - skill-lama", out)
        self.assertIn("   berbeda: 1", out)
        self.assertIn("      - baca-pdf", out)
        self.assertIn("         katalog: | baca-pdf | Versi lama. | - | 0 |", out)
        self.assertIn("         pustaka: | baca-pdf | Versi baru. | - | 0 |", out)
        self.assertIn(
            "   Skill: 2 | hilang: 1 | kelebihan: 1 | berbeda: 1", out
        )

        # skrip hanya membaca
        self.assertEqual(self.read(self.target), before)
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)

    # --- blok kosong: semua Skill hilang ---

    def test_empty_block_lists_every_skill_as_missing(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("kompres-pdf", "Mengompres PDF.")
        self.target_with_block([])

        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("   hilang: 2", out)
        self.assertIn("      - baca-pdf", out)
        self.assertIn("      - kompres-pdf", out)
        self.assertNotIn("   kelebihan: ", out)
        self.assertNotIn("   berbeda: ", out)
        self.assertIn(
            "   Skill: 2 | hilang: 2 | kelebihan: 0 | berbeda: 0", out
        )

    # --- penanda tidak sah ---

    def test_marker_problems_fail_with_clear_message(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        start = catalog_check.catalog_insert.START_MARKER
        end = catalog_check.catalog_insert.END_MARKER
        cases = [
            ("# Proyek\n\nTanpa penanda.\n", "penanda mulai tidak ditemukan"),
            ("# Proyek\n%s\nIsi lama.\n" % start, "penanda selesai tidak ditemukan"),
            ("# Proyek\n%s\n%s\n" % (end, start), "penanda selesai muncul sebelum penanda mulai"),
            ("# Proyek\n%s\n%s\n%s\n" % (start, end, start), "penanda mulai lebih dari satu"),
        ]
        for text, message in cases:
            self.write_target(text)
            code, err = self.run_check_err()
            self.assertEqual(code, 2, message)
            self.assertIn(message, err)
            self.assertEqual(self.read(self.target), text)

    # --- direktori dan berkas tujuan salah ---

    def test_rejects_bad_library_and_target(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_check.main([missing, "--file", self.target])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        missing_target = os.path.join(self.root, "tidak-ada.md")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_check.main([self.library, "--file", missing_target])
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err.getvalue())

        directory_target = os.path.join(self.root, "folder")
        os.makedirs(directory_target)
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_check.main([self.library, "--file", directory_target])
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err.getvalue())


class CatalogUpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def write_target(self, text):
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def target_with_markers(self):
        return (
            "# Proyek\n"
            "\n"
            "Teks atas.\n"
            "%s\n"
            "%s\n"
            "## Bagian lain\n"
            % (
                catalog_update.catalog_insert.START_MARKER,
                catalog_update.catalog_insert.END_MARKER,
            )
        )

    def insert_catalog(self):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target]
        )

    def run_update(self, *extra):
        return run_quiet(
            catalog_update.main, [self.library, "--file", self.target] + list(extra)
        )

    def run_update_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_update.main(
                [self.library, "--file", self.target] + list(extra)
            )
        return code, err.getvalue()

    def build_stale_release(self):
        self.write_skill("baca-pdf", "Versi satu.")
        self.write_skill("skill-lama", "Skill lama.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        self.write_skill("baca-pdf", "Versi dua.")
        shutil.rmtree(os.path.join(self.library, "skill-lama"))
        self.write_skill("skill-baru", "Skill baru.")

    # --- menulis ulang blok yang tidak mutakhir ---

    def test_updates_stale_catalog_and_leaves_current_alone(self):
        self.build_stale_release()
        target_before = self.read(self.target)
        self.assertIn("Versi satu.", target_before)

        code, out = self.run_update()
        self.assertEqual(code, 0)
        self.assertIn("== Perbarui katalog %s" % self.target, out)
        self.assertIn("   pustaka: %s (2 Skill)" % self.library, out)
        self.assertIn("   hilang: 1 | kelebihan: 1 | berbeda: 1", out)
        self.assertIn("   ditulis: %s" % self.target, out)

        text = self.read(self.target)
        self.assertIn("| baca-pdf | Versi dua. | - | 0 |", text)
        self.assertIn("| skill-baru | Skill baru. | - | 0 |", text)
        self.assertNotIn("skill-lama", text)
        self.assertNotIn("Versi satu.", text)
        self.assertEqual(
            text.count(catalog_update.catalog_insert.START_MARKER), 1
        )
        self.assertEqual(
            text.count(catalog_update.catalog_insert.END_MARKER), 1
        )
        self.assertTrue(text.startswith("# Proyek\n\nTeks atas.\n"))
        self.assertTrue(text.endswith("## Bagian lain\n"))

        # dijalankan lagi: katalog sudah mutakhir, berkas tidak disentuh
        before = self.read(self.target)
        os.utime(self.target, (1000000000, 1000000000))
        code, out = self.run_update()
        self.assertEqual(code, 0)
        self.assertIn("   katalog sudah mutakhir; berkas tidak disentuh", out)
        self.assertNotIn("ditulis:", out)
        self.assertEqual(self.read(self.target), before)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)

    # --- --check hanya melaporkan ---

    def test_check_reports_plan_without_writing(self):
        self.build_stale_release()
        before = self.read(self.target)
        os.utime(self.target, (1000000000, 1000000000))

        code, out = self.run_update("--check")
        self.assertEqual(code, 1)
        self.assertIn("   hilang: 1 | kelebihan: 1 | berbeda: 1", out)
        self.assertIn("   akan ditulis: %s" % self.target, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertEqual(self.read(self.target), before)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)

        code, out = self.run_update()
        self.assertEqual(code, 0)
        code, out = self.run_update("--check")
        self.assertEqual(code, 0)
        self.assertIn("   katalog sudah mutakhir; berkas tidak disentuh", out)

    # --- tanpa perubahan, berkas tidak disentuh ---

    def test_current_catalog_is_not_rewritten(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        before = self.read(self.target)
        os.utime(self.target, (1000000000, 1000000000))

        code, out = self.run_update()
        self.assertEqual(code, 0)
        self.assertIn("   katalog sudah mutakhir; berkas tidak disentuh", out)
        self.assertEqual(self.read(self.target), before)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)

    # --- penanda tidak sah ---

    def test_marker_problems_fail_with_clear_message(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        start = catalog_update.catalog_insert.START_MARKER
        end = catalog_update.catalog_insert.END_MARKER
        cases = [
            ("# Proyek\n\nTanpa penanda.\n", "penanda mulai tidak ditemukan"),
            ("# Proyek\n%s\nIsi lama.\n" % start, "penanda selesai tidak ditemukan"),
            ("# Proyek\n%s\n%s\n" % (end, start), "penanda selesai muncul sebelum penanda mulai"),
            ("# Proyek\n%s\n%s\n%s\n" % (start, end, end), "penanda selesai lebih dari satu"),
        ]
        for text, message in cases:
            self.write_target(text)
            code, err = self.run_update_err()
            self.assertEqual(code, 2, message)
            self.assertIn(message, err)
            self.assertEqual(self.read(self.target), text)

    # --- direktori dan berkas tujuan salah ---

    def test_rejects_bad_library_and_target(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_update.main([missing, "--file", self.target])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        missing_target = os.path.join(self.root, "tidak-ada.md")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_update.main([self.library, "--file", missing_target])
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err.getvalue())

        directory_target = os.path.join(self.root, "folder")
        os.makedirs(directory_target)
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = catalog_update.main([self.library, "--file", directory_target])
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err.getvalue())


class CiCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description, links=None, sumber=True,
                    evals="[]\n"):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
            "",
        ]
        for link in links or []:
            body.append(link)
        if sumber:
            body += [
                "",
                "## Sumber",
                "",
                "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                "|---|---|---|---|---|",
                "| Teks | probe: baca | 2026-12-18 | 1 | A |",
            ]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
        with open(
            os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write(evals)
        return skill_dir

    def write_target(self, text):
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def target_with_markers(self):
        return (
            "# Proyek\n"
            "\n"
            "Teks atas.\n"
            "%s\n"
            "%s\n"
            "## Bagian lain\n"
            % (
                catalog_insert.START_MARKER,
                catalog_insert.END_MARKER,
            )
        )

    def insert_catalog(self):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target]
        )

    def run_check(self, *extra):
        return run_quiet(ci_check.main, [self.library] + list(extra))

    def run_check_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_check.main([self.library] + list(extra))
        return code, err.getvalue()

    # --- semua pemeriksaan lulus ---

    def test_all_checks_pass_with_and_without_file(self):
        skill_dir = self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        target_before = self.read(self.target)
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_check("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("== Periksa CI %s (1 Skill)" % self.library, out)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertIn("   lulus: katalog %s" % self.target, out)
        self.assertIn("   pemeriksaan: 4 | lulus: 4 | gagal: 0", out)

        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertNotIn("katalog", out)
        self.assertIn("   pemeriksaan: 3 | lulus: 3 | gagal: 0", out)

        # skrip hanya membaca
        self.assertEqual(self.read(self.target), target_before)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "SKILL.md")), skill_before
        )
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)

    # --- baris gagal per pemeriksaan ---

    def test_reports_each_failing_check(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("rusak-validasi", "Tanpa bagian Sumber.", sumber=False)
        self.write_skill(
            "rusak-tautan", "Tautan rusak.",
            links=["Lihat [x](reference/hilang.md)."],
        )
        self.write_skill(
            "rusak-eval", "Eval gagal.",
            evals='[{"skills": ["rusak-eval"], "query": "x", '
                  '"checks": [{"type": "file_exists", "path": "tidak-ada.md"}]}]\n',
        )
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        self.write_skill("skill-baru", "Skill baru.")
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_check("--file", self.target)
        self.assertEqual(code, 1)
        self.assertIn(
            "   gagal: validasi ketat (rusak-tautan, rusak-validasi)", out
        )
        self.assertIn("   gagal: eval", out)
        self.assertIn("   gagal: tautan (rusak-tautan)", out)
        self.assertIn("   gagal: katalog %s" % self.target, out)
        self.assertIn("   pemeriksaan: 4 | lulus: 0 | gagal: 4", out)
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)

    # --- hanya pemeriksaan katalog yang gagal ---

    def test_stale_catalog_fails_only_catalog_check(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        self.write_skill("skill-baru", "Skill baru.")
        before = self.read(self.target)

        code, out = self.run_check("--file", self.target)
        self.assertEqual(code, 1)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertIn("   gagal: katalog %s" % self.target, out)
        self.assertIn("   pemeriksaan: 4 | lulus: 3 | gagal: 1", out)
        self.assertEqual(self.read(self.target), before)

    # --- pustaka kosong ---

    def test_empty_library_reports_and_passes(self):
        code, out = self.run_check("--file", self.target)
        self.assertEqual(code, 2)

        self.write_target("# Proyek\n")
        code, out = self.run_check("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada direktori berisi SKILL.md di sini", out)
        self.assertNotIn("Ringkasan", out)

    # --- direktori dan berkas tujuan salah ---

    def test_rejects_bad_library_and_file(self):
        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_check.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        missing_target = os.path.join(self.root, "tidak-ada.md")
        code, err = self.run_check_err("--file", missing_target)
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err)

        directory_target = os.path.join(self.root, "folder")
        os.makedirs(directory_target)
        code, err = self.run_check_err("--file", directory_target)
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err)


class LibraryStatsDiffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.left = os.path.join(self.root, "kiri")
        self.right = os.path.join(self.root, "kanan")
        os.makedirs(self.left)
        os.makedirs(self.right)

    def write_skill(self, library, name, description, status=None, sumber=None,
                    reference=None, evals=None):
        skill_dir = os.path.join(library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
        ]
        if status is not None:
            body += ["", "Status: %s" % status]
        if sumber is not None:
            body += [
                "",
                "## Sumber",
                "",
                "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                "|---|---|---|---|---|",
            ]
            for claim, label in sumber:
                body.append(
                    "| %s | probe: %s | 2026-12-18 | 1 | %s |"
                    % (claim, claim, label)
                )
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w",
                encoding="utf-8",
            ) as fh:
                fh.write(evals)
        return skill_dir

    def run_diff(self, left=None, right=None):
        return run_quiet(
            library_stats_diff.main,
            [left or self.left, right or self.right],
        )

    def run_diff_err(self, left=None, right=None):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = library_stats_diff.main(
                [left or self.left, right or self.right]
            )
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- statistik sama: tanpa tanda beda ---

    def test_identical_libraries_have_no_difference_marks(self):
        for library in (self.left, self.right):
            self.write_skill(
                library, "baca-pdf", "Mengekstrak teks dari PDF.",
                status="trial", sumber=[("Teks", "A")],
            )
        skill_md = os.path.join(self.left, "baca-pdf", "SKILL.md")
        before = self.read(skill_md)
        listing_before = sorted(os.listdir(self.left))

        code, out = self.run_diff()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Bandingkan statistik %s <-> %s" % (self.left, self.right), out
        )
        self.assertIn("   Skill: 1 <-> 1", out)
        self.assertIn("   status: trial 1 <-> trial 1", out)
        self.assertIn(
            "   deskripsi: rata-rata 26 karakter <-> rata-rata 26 karakter", out
        )
        self.assertIn(
            "   keyakinan: A 1 | B 0 | C 0 | U 0 | tanpa label 0 "
            "<-> A 1 | B 0 | C 0 | U 0 | tanpa label 0",
            out,
        )
        self.assertNotIn("[beda]", out)
        self.assertEqual(out.count("<->"), 9)

        # skrip hanya membaca
        self.assertEqual(self.read(skill_md), before)
        self.assertEqual(sorted(os.listdir(self.left)), listing_before)

    # --- angka berbeda ditandai ---

    def test_marks_every_differing_line(self):
        self.write_skill(
            self.left, "baca-pdf", "Satu.", status="trial",
            sumber=[("A", "A")],
        )
        self.write_skill(
            self.right, "baca-pdf", "Dua kata.", status="stable",
            sumber=[("A", "A"), ("B", "B")],
            reference={"tambahan.md": "satu\ndua\n"},
        )
        self.write_skill(
            self.right, "skill-baru", "Tiga.", status="trial", evals="[]\n"
        )

        code, out = self.run_diff()
        self.assertEqual(code, 1)
        self.assertIn("   Skill: 1 <-> 2 [beda]", out)
        self.assertIn("[beda]", out)
        self.assertEqual(out.count("[beda]"), 8)
        self.assertIn(
            "   status: stable 0 | trial 1 <-> stable 1 | trial 1 [beda]", out
        )
        self.assertIn(
            "   deskripsi: rata-rata 5 karakter <-> rata-rata 7 karakter [beda]",
            out,
        )
        self.assertIn(
            "   keyakinan: A 1 | B 0 | C 0 | U 0 | tanpa label 0 "
            "<-> A 1 | B 1 | C 0 | U 0 | tanpa label 0 [beda]",
            out,
        )
        self.assertIn(
            "   reference/: 0 berkas | 0 baris <-> 1 berkas | 2 baris [beda]",
            out,
        )

    # --- hanya sebaran status yang berbeda ---

    def test_only_status_line_is_marked(self):
        self.write_skill(
            self.left, "baca-pdf", "Sama.", status="trial",
            sumber=[("A", "A")],
        )
        self.write_skill(
            self.right, "baca-pdf", "Sama.", status="stable",
            sumber=[("A", "A")],
        )

        code, out = self.run_diff()
        self.assertEqual(code, 1)
        self.assertEqual(out.count("[beda]"), 1)
        self.assertIn(
            "   status: stable 0 | trial 1 <-> stable 1 | trial 0 [beda]", out
        )
        self.assertIn("   Skill: 1 <-> 1\n", out)
        self.assertIn(
            "   deskripsi: rata-rata 5 karakter <-> rata-rata 5 karakter\n", out
        )

    # --- pustaka kosong ---

    def test_empty_libraries_are_equal(self):
        code, out = self.run_diff()
        self.assertEqual(code, 0)
        self.assertIn("   Skill: 0 <-> 0", out)
        self.assertIn("   status: - <-> -", out)
        self.assertIn(
            "   berkas: 0 berkas | 0 baris <-> 0 berkas | 0 baris", out
        )
        self.assertNotIn("[beda]", out)

    # --- direktori tidak ada ---

    def test_rejects_missing_directories(self):
        missing = os.path.join(self.root, "tidak-ada")
        self.write_skill(self.right, "baca-pdf", "Satu.")

        code, err = self.run_diff_err(left=missing)
        self.assertEqual(code, 2)
        self.assertIn("kiri bukan direktori", err)

        code, err = self.run_diff_err(right=missing)
        self.assertEqual(code, 2)
        self.assertIn("kanan bukan direktori", err)

        not_dir = os.path.join(self.root, "berkas.md")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("# bukan direktori\n")
        code, err = self.run_diff_err(left=not_dir)
        self.assertEqual(code, 2)
        self.assertIn("kiri bukan direktori", err)


class ReleaseListTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.releases = os.path.join(self.root, "rilis")
        os.makedirs(self.releases)

    def make_library(self, name):
        library = os.path.join(self.root, name)
        os.makedirs(library, exist_ok=True)
        return library

    def write_skill(self, library, name, description, reference=None):
        skill_dir = os.path.join(library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        return skill_dir

    def pack(self, library, archive):
        code, _ = run_quiet(library_pack.main, [library, "--out", archive])
        self.assertEqual(code, 0)
        return archive

    def write_zip(self, name, entries):
        path = os.path.join(self.releases, name)
        with zipfile.ZipFile(path, "w") as archive:
            for entry, content in entries.items():
                archive.writestr(entry, content)
        return path

    def write_notes(self, date_text, content="catatan\n"):
        path = os.path.join(self.releases, "release-%s.md" % date_text)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def run_list(self, directory=None):
        return run_quiet(
            release_list.main, [directory or self.releases]
        )

    def run_list_err(self, directory):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_list.main([directory])
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- daftar urut tanggal + catatan ---

    def test_lists_archives_in_date_order_with_notes(self):
        library = self.make_library("pustaka")
        self.write_skill(library, "satu", "Skill satu.")
        self.pack(library, os.path.join(self.releases, "release-2026-12-18.zip"))

        library = self.make_library("pustaka-dua")
        self.write_skill(library, "dua", "Skill dua.")
        self.write_skill(library, "tiga", "Skill tiga.")
        self.pack(library, os.path.join(self.releases, "release-2026-12-19.zip"))
        self.write_notes("2026-12-19")

        listing_before = sorted(os.listdir(self.releases))
        archive_path = os.path.join(self.releases, "release-2026-12-18.zip")
        with open(archive_path, "rb") as fh:
            archive_before = fh.read()

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("== Daftar rilis %s (2 arsip)" % self.releases, out)
        self.assertIn(
            "   2026-12-18  release-2026-12-18.zip  1 Skill | 1 berkas | "
            "catatan: tidak ada",
            out,
        )
        self.assertIn(
            "   2026-12-19  release-2026-12-19.zip  2 Skill | 2 berkas | "
            "catatan: ada",
            out,
        )
        self.assertLess(
            out.index("2026-12-18  release-2026-12-18.zip"),
            out.index("2026-12-19  release-2026-12-19.zip"),
        )
        self.assertIn("   arsip: 2 | rusak: 0 | catatan: 1", out)

        # skrip hanya membaca
        self.assertEqual(sorted(os.listdir(self.releases)), listing_before)
        with open(archive_path, "rb") as fh:
            self.assertEqual(fh.read(), archive_before)

    # --- arsip rusak dilaporkan tanpa menggagalkan daftar ---

    def test_broken_archives_reported_without_failing(self):
        library = self.make_library("pustaka")
        self.write_skill(library, "satu", "Skill satu.")
        self.pack(library, os.path.join(self.releases, "release-2026-12-18.zip"))
        self.write_notes("2026-12-19")

        with open(
            os.path.join(self.releases, "release-2026-12-19.zip"), "w",
            encoding="utf-8",
        ) as fh:
            fh.write("bukan arsip\n")
        self.write_zip("release-2026-12-20.zip", {"skill/SKILL.md": "# x\n"})
        self.write_zip(
            "release-2026-12-21.zip", {"manifest.json": "{bukan json\n"}
        )
        self.write_zip(
            "release-2026-12-22.zip", {"manifest.json": '{"v": 1}\n'}
        )

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn(
            "   2026-12-18  release-2026-12-18.zip  1 Skill | 1 berkas | "
            "catatan: tidak ada",
            out,
        )
        self.assertIn(
            "   2026-12-19  release-2026-12-19.zip  [rusak] bukan arsip zip | "
            "catatan: ada",
            out,
        )
        self.assertIn(
            "   2026-12-20  release-2026-12-20.zip  [rusak] manifest.json "
            "tidak ada | catatan: tidak ada",
            out,
        )
        self.assertIn(
            "   2026-12-21  release-2026-12-21.zip  [rusak] manifest.json "
            "tidak sah | catatan: tidak ada",
            out,
        )
        self.assertIn(
            "   2026-12-22  release-2026-12-22.zip  [rusak] manifest.json "
            "tidak memuat daftar skills | catatan: tidak ada",
            out,
        )
        self.assertIn("   arsip: 5 | rusak: 4 | catatan: 1", out)

    # --- jumlah Skill dan berkas dijumlahkan dari manifest ---

    def test_skill_and_file_counts_are_summed(self):
        library = self.make_library("pustaka")
        self.write_skill(
            library, "baca-pdf", "Mengekstrak teks dari PDF.",
            reference={"kuirk.md": "kuirk pdf\n"},
        )
        self.write_skill(library, "kompres-pdf", "Mengompres PDF.")
        self.pack(library, os.path.join(self.releases, "release-2026-12-18.zip"))
        self.write_zip(
            "release-2026-12-19.zip",
            {"manifest.json": '{"v": 1, "skills": [{"name": "x", "files": "2"}]}\n'},
        )

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn(
            "   2026-12-18  release-2026-12-18.zip  2 Skill | 3 berkas | "
            "catatan: tidak ada",
            out,
        )
        self.assertIn(
            "   2026-12-19  release-2026-12-19.zip  [rusak] jumlah berkas "
            "tidak sah | catatan: tidak ada",
            out,
        )
        self.assertIn("   arsip: 2 | rusak: 1 | catatan: 0", out)

    # --- direktori kosong dan berkas lain dilewati ---

    def test_empty_directory_and_unrelated_entries(self):
        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("== Daftar rilis %s (0 arsip)" % self.releases, out)
        self.assertIn("   tidak ada arsip release-<tanggal>.zip di sini", out)
        self.assertNotIn("Ringkasan", out)

        for name in ("release-lain.zip", "README.md", "release-2026-12-18.txt"):
            with open(os.path.join(self.releases, name), "w", encoding="utf-8") as fh:
                fh.write("bukan arsip rilis\n")
        os.makedirs(os.path.join(self.releases, "release-2026-12-18.zip"))

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("== Daftar rilis %s (0 arsip)" % self.releases, out)
        self.assertIn("   tidak ada arsip release-<tanggal>.zip di sini", out)

    # --- direktori salah ---

    def test_rejects_non_directory(self):
        missing = os.path.join(self.root, "tidak-ada")
        code, err = self.run_list_err(missing)
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err)

        not_dir = os.path.join(self.root, "berkas.zip")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        code, err = self.run_list_err(not_dir)
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err)


class HealthReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.ledger_file = os.path.join(self.root, "ledger.jsonl")

    def write_skill(self, name, description, status="trial", sourced=None, label="A"):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
            "",
            "Status: %s" % status,
            "",
            "## Sumber",
            "",
            "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
            "|---|---|---|---|---|",
            "| Teks | probe: baca | %s | 1 | %s |"
            % (sourced or date.today().isoformat(), label),
        ]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
        with open(
            os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write("[]\n")
        return skill_dir

    def write_ledger(self, entries):
        with open(self.ledger_file, "w", encoding="utf-8") as fh:
            for target, day in entries:
                fh.write(
                    json.dumps({"date": day, "target": target}) + "\n"
                )

    def run_report(self, *extra):
        return run_quiet(
            health_report.main, [self.library] + list(extra)
        )

    def run_report_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = health_report.main([self.library] + list(extra))
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- berkas Markdown per Skill + ringkasan ---

    def test_writes_markdown_report_per_skill_with_summary(self):
        skill_dir = self.write_skill(
            "baca-pdf", "Mengekstrak isi dokumen."
        )
        self.write_skill(
            "kompres-pdf", "Menipiskan ukuran arsip.", status="draft"
        )
        self.write_ledger([("baca-pdf", date.today().isoformat())])
        skill_md = os.path.join(skill_dir, "SKILL.md")
        skill_before = self.read(skill_md)
        listing_before = sorted(os.listdir(self.library))

        out_file = os.path.join(self.root, "laporan", "kesehatan.md")
        code, out = self.run_report(
            "--out", out_file, "--file", self.ledger_file
        )
        self.assertEqual(code, 0)
        self.assertIn(
            "Laporan kesehatan: %s (2 Skill | 2 temuan)" % out_file, out
        )

        report = self.read(out_file)
        self.assertTrue(report.startswith("# Laporan Kesehatan Pustaka\n"))
        self.assertIn("Pustaka: %s (2 Skill)" % self.library, report)
        self.assertIn("## baca-pdf\n\n- [OK] tidak ada temuan\n", report)
        self.assertIn(
            "- [arsip] draft: belum pernah dipromosikan", report
        )
        self.assertIn(
            "- [arsip] catatan lama: tidak ada catatan di ledger untuk target ini",
            report,
        )
        self.assertIn("  - aksi: ", report)
        self.assertTrue(
            report.endswith(
                "## Ringkasan\n\nSkill: 2 | dengan temuan: 1 | temuan: 2\n"
            )
        )
        self.assertLess(report.index("## baca-pdf"), report.index("## kompres-pdf"))
        self.assertLess(
            report.index("## kompres-pdf"), report.index("## Ringkasan")
        )

        # berkas Skill asal tidak berubah
        self.assertEqual(self.read(skill_md), skill_before)
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)

    # --- cetak ke stdout tanpa --out ---

    def test_prints_markdown_to_stdout_without_out(self):
        self.write_skill("baca-pdf", "Mengekstrak isi dokumen.")
        self.write_ledger([("baca-pdf", date.today().isoformat())])

        code, out = self.run_report("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("# Laporan Kesehatan Pustaka\n"))
        self.assertIn("Pustaka: %s (1 Skill)" % self.library, out)
        self.assertIn("## baca-pdf\n\n- [OK] tidak ada temuan\n", out)
        self.assertTrue(
            out.endswith(
                "## Ringkasan\n\nSkill: 1 | dengan temuan: 0 | temuan: 0\n"
            )
        )

    # --- --months dan --max-age ---

    def test_months_and_max_age_options(self):
        old_source = (date.today() - timedelta(days=60)).isoformat()
        old_ledger = (date.today() - timedelta(days=30)).isoformat()
        self.write_skill(
            "baca-pdf", "Mengekstrak isi dokumen.", sourced=old_source
        )
        self.write_ledger([("baca-pdf", old_ledger)])

        code, out = self.run_report("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("- [OK] tidak ada temuan", out)
        self.assertIn("Skill: 1 | dengan temuan: 0 | temuan: 0", out)

        code, out = self.run_report(
            "--file", self.ledger_file, "--max-age", "30"
        )
        self.assertEqual(code, 0)
        self.assertIn("kedaluwarsa (60 hari)", out)
        self.assertNotIn("- [OK] tidak ada temuan", out)

        code, out = self.run_report(
            "--file", self.ledger_file, "--months", "0"
        )
        self.assertEqual(code, 0)
        self.assertIn("catatan lama", out)
        self.assertNotIn("kedaluwarsa", out)

        code, err = self.run_report_err("--file", self.ledger_file, "--months", "-1")
        self.assertEqual(code, 2)
        self.assertIn("tidak boleh negatif", err)

        code, err = self.run_report_err("--file", self.ledger_file, "--max-age", "-1")
        self.assertEqual(code, 2)
        self.assertIn("tidak boleh negatif", err)

    # --- direktori tujuan dibuat, masukan salah ---

    def test_creates_output_directory_and_rejects_bad_input(self):
        self.write_skill("baca-pdf", "Mengekstrak isi dokumen.")
        self.write_ledger([("baca-pdf", date.today().isoformat())])

        out_file = os.path.join(self.root, "a", "b", "laporan.md")
        code, out = self.run_report(
            "--out", out_file, "--file", self.ledger_file
        )
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(out_file))
        self.assertIn("# Laporan Kesehatan Pustaka", self.read(out_file))

        directory_target = os.path.join(self.root, "folder.md")
        os.makedirs(directory_target)
        code, err = self.run_report_err(
            "--out", directory_target, "--file", self.ledger_file
        )
        self.assertEqual(code, 1)
        self.assertIn("gagal menulis", err)

        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = health_report.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

    # --- pustaka kosong ---

    def test_empty_library_report(self):
        out_file = os.path.join(self.root, "kosong.md")
        code, out = self.run_report("--out", out_file)
        self.assertEqual(code, 0)
        self.assertIn(
            "Laporan kesehatan: %s (0 Skill | 0 temuan)" % out_file, out
        )

        report = self.read(out_file)
        self.assertIn("Pustaka: %s (0 Skill)" % self.library, report)
        self.assertIn("tidak ada direktori berisi SKILL.md di sini", report)
        self.assertTrue(
            report.endswith(
                "## Ringkasan\n\nSkill: 0 | dengan temuan: 0 | temuan: 0\n"
            )
        )


class SkillArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        self.archive = os.path.join(self.root, "arsip")
        self.ledger_file = os.path.join(self.root, "ledger.jsonl")
        os.makedirs(self.library)

    def write_skill(self, name, description="Skill contoh."):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def run_archive(self, *extra):
        return run_quiet(
            skill_archive.main,
            [self.library] + list(extra),
        )

    def run_archive_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_archive.main([self.library] + list(extra))
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def ledger_entries(self):
        if not os.path.isfile(self.ledger_file):
            return []
        return [
            json.loads(line)
            for line in self.read(self.ledger_file).splitlines()
            if line.strip()
        ]

    # --- memindahkan Skill dan mencatat ledger ---

    def test_moves_skill_and_records_ledger_entry(self):
        skill_dir = self.write_skill("lama")
        other_dir = self.write_skill("lain")
        other_before = self.read(os.path.join(other_dir, "SKILL.md"))

        code, out = self.run_archive(
            "lama", "--reason", "sudah usang", "--archive", self.archive,
            "--file", self.ledger_file, "--yes",
        )
        self.assertEqual(code, 0)
        self.assertIn("== Arsipkan Skill lama", out)
        self.assertIn("   dari: %s" % skill_dir, out)
        self.assertIn("   ke: %s" % os.path.join(self.archive, "lama"), out)
        self.assertIn("   alasan: sudah usang", out)
        self.assertIn("   ledger: %s (entri 1)" % self.ledger_file, out)

        self.assertFalse(os.path.exists(skill_dir))
        self.assertEqual(os.listdir(self.library), ["lain"])
        self.assertTrue(
            os.path.isfile(
                os.path.join(self.archive, "lama", "SKILL.md")
            )
        )
        self.assertEqual(
            self.read(os.path.join(other_dir, "SKILL.md")), other_before
        )

        entries = self.ledger_entries()
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry["id"], 1)
        self.assertEqual(entry["date"], date.today().isoformat())
        self.assertEqual(entry["target"], "lama")
        self.assertEqual(entry["decision"], "none")
        self.assertEqual(entry["note"], "sudah usang")
        self.assertIn("arsip Skill lama: sudah usang", entry["gap"])
        self.assertEqual(entry["confidence"], "A")
        self.assertEqual(entry["sources"], [
            "skill_archive.py: %s -> %s"
            % (skill_dir, os.path.join(self.archive, "lama"))
        ])

    # --- menolak menimpa tanpa --force ---

    def test_refuses_existing_archive_target_without_force(self):
        self.write_skill("lama", description="Versi dua.")
        old_dir = os.path.join(self.archive, "lama")
        os.makedirs(old_dir)
        with open(os.path.join(old_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("# Versi satu\n")

        code, err = self.run_archive_err(
            "lama", "--reason", "sudah usang", "--archive", self.archive,
            "--file", self.ledger_file, "--yes",
        )
        self.assertEqual(code, 2)
        self.assertIn("sudah ada di arsip", err)
        self.assertIn("--force", err)
        self.assertTrue(
            os.path.isfile(os.path.join(self.library, "lama", "SKILL.md"))
        )
        self.assertEqual(
            self.read(os.path.join(old_dir, "SKILL.md")), "# Versi satu\n"
        )
        self.assertEqual(self.ledger_entries(), [])

        code, out = self.run_archive(
            "lama", "--reason", "sudah usang", "--archive", self.archive,
            "--file", self.ledger_file, "--yes", "--force",
        )
        self.assertEqual(code, 0)
        self.assertIn("   ke: %s" % old_dir, out)
        self.assertFalse(os.path.exists(os.path.join(self.library, "lama")))
        self.assertIn("Versi dua.", self.read(os.path.join(old_dir, "SKILL.md")))
        self.assertEqual(len(self.ledger_entries()), 1)

    # --- meminta izin user ---

    def test_requires_permission_without_yes(self):
        self.write_skill("lama")
        original = sys.stdin
        try:
            sys.stdin = io.StringIO("n\n")
            code, out = self.run_archive(
                "lama", "--reason", "sudah usang", "--archive", self.archive,
                "--file", self.ledger_file,
            )
            self.assertEqual(code, 0)
            self.assertIn("Pindahkan Skill 'lama'", out)
            self.assertIn("[y/N]", out)
            self.assertIn("Dibatalkan: tidak ada yang dipindahkan.", out)
            self.assertTrue(
                os.path.isfile(os.path.join(self.library, "lama", "SKILL.md"))
            )
            self.assertFalse(os.path.exists(self.archive))
            self.assertEqual(self.ledger_entries(), [])

            sys.stdin = io.StringIO("ya\n")
            code, out = self.run_archive(
                "lama", "--reason", "sudah usang", "--archive", self.archive,
                "--file", self.ledger_file,
            )
            self.assertEqual(code, 0)
            self.assertIn("== Arsipkan Skill lama", out)
            self.assertNotIn("Dibatalkan", out)
        finally:
            sys.stdin = original

        self.assertFalse(os.path.exists(os.path.join(self.library, "lama")))
        self.assertTrue(
            os.path.isfile(os.path.join(self.archive, "lama", "SKILL.md"))
        )
        self.assertEqual(len(self.ledger_entries()), 1)

    # --- nama Skill tidak ada dan masukan salah ---

    def test_unknown_skill_and_bad_inputs(self):
        self.write_skill("lain")
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))

        code, err = self.run_archive_err(
            "tidak-ada", "--reason", "x", "--archive", self.archive, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan", err)
        self.assertFalse(os.path.exists(self.archive))

        code, err = self.run_archive_err(
            "tanpa-skill-md", "--reason", "x", "--archive", self.archive,
            "--yes",
        )
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan", err)

        not_dir = os.path.join(self.root, "arsip.md")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        code, err = self.run_archive_err(
            "lain", "--reason", "x", "--archive", not_dir, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("arsip bukan direktori", err)
        self.assertTrue(
            os.path.isfile(os.path.join(self.library, "lain", "SKILL.md"))
        )

        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_archive.main([missing, "lain", "--reason", "x"])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        code, out = self.run_archive(
            "lain", "--reason", "x", "--archive", self.archive, "--yes"
        )
        self.assertEqual(code, 0)
        self.assertTrue(
            os.path.isfile(os.path.join(self.archive, "lain", "SKILL.md"))
        )

    # --- berkas Skill lain tidak disentuh, ledger bertambah ---

    def test_other_skills_untouched_and_ledger_appends(self):
        skill_dir = self.write_skill("lama", description="Akan diarsipkan.")
        other_dir = self.write_skill("lain", description="Tetap di pustaka.")
        os.makedirs(os.path.join(self.library, "catatan-lain"))
        with open(
            os.path.join(self.library, "catatan-lain", "x.md"), "w",
            encoding="utf-8",
        ) as fh:
            fh.write("bukan Skill\n")
        other_before = self.read(os.path.join(other_dir, "SKILL.md"))
        original = self.read(os.path.join(skill_dir, "SKILL.md"))

        with open(self.ledger_file, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": 1, "date": "2026-12-18", "target": "lain"}) + "\n")

        code, out = self.run_archive(
            "lama", "--reason", "duplikat", "--archive", self.archive,
            "--file", self.ledger_file, "--yes",
        )
        self.assertEqual(code, 0)
        self.assertIn("(entri 2)", out)

        self.assertEqual(
            sorted(os.listdir(self.library)), ["catatan-lain", "lain"]
        )
        self.assertEqual(
            self.read(os.path.join(other_dir, "SKILL.md")), other_before
        )
        self.assertEqual(
            sorted(os.listdir(self.archive)), ["lama"]
        )
        self.assertEqual(
            self.read(os.path.join(self.archive, "lama", "SKILL.md")), original
        )
        entries = self.ledger_entries()
        self.assertEqual([entry["id"] for entry in entries], [1, 2])
        self.assertEqual(entries[1]["target"], "lama")
        self.assertEqual(entries[1]["note"], "duplikat")


class SkillRestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        self.archive = os.path.join(self.root, "arsip")
        self.ledger_file = os.path.join(self.root, "ledger.jsonl")
        os.makedirs(self.library)
        os.makedirs(self.archive)

    def write_skill(self, base, name, description="Skill contoh."):
        skill_dir = os.path.join(base, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def run_restore(self, *extra):
        return run_quiet(
            skill_restore.main, [self.library] + list(extra)
        )

    def run_restore_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_restore.main([self.library] + list(extra))
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def ledger_entries(self):
        if not os.path.isfile(self.ledger_file):
            return []
        return [
            json.loads(line)
            for line in self.read(self.ledger_file).splitlines()
            if line.strip()
        ]

    # --- memulihkan Skill dan mencatat ledger ---

    def test_restores_skill_and_records_ledger_entry(self):
        archive_path = self.write_skill(self.archive, "lama")
        other_dir = self.write_skill(self.library, "lain")
        other_before = self.read(os.path.join(other_dir, "SKILL.md"))
        original = self.read(os.path.join(archive_path, "SKILL.md"))

        code, out = self.run_restore(
            "lama", "--archive", self.archive, "--file", self.ledger_file,
            "--yes",
        )
        self.assertEqual(code, 0)
        self.assertIn("== Pulihkan Skill lama", out)
        self.assertIn("   dari: %s" % archive_path, out)
        self.assertIn("   ke: %s" % os.path.join(self.library, "lama"), out)
        self.assertIn("   ledger: %s (entri 1)" % self.ledger_file, out)

        self.assertFalse(os.path.exists(archive_path))
        self.assertEqual(os.listdir(self.archive), [])
        restored = os.path.join(self.library, "lama", "SKILL.md")
        self.assertTrue(os.path.isfile(restored))
        self.assertEqual(self.read(restored), original)
        self.assertEqual(
            self.read(os.path.join(other_dir, "SKILL.md")), other_before
        )

        entries = self.ledger_entries()
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry["id"], 1)
        self.assertEqual(entry["date"], date.today().isoformat())
        self.assertEqual(entry["target"], "lama")
        self.assertEqual(entry["decision"], "none")
        self.assertEqual(entry["note"], "dipulihkan dari arsip")
        self.assertIn("pulihkan Skill lama dari arsip", entry["gap"])
        self.assertEqual(entry["confidence"], "A")
        self.assertEqual(entry["sources"], [
            "skill_restore.py: %s -> %s"
            % (archive_path, os.path.join(self.library, "lama"))
        ])

    # --- menolak menimpa tanpa --force ---

    def test_refuses_existing_library_target_without_force(self):
        archive_path = self.write_skill(
            self.archive, "lama", description="Versi satu."
        )
        library_dir = self.write_skill(
            self.library, "lama", description="Versi dua."
        )
        library_before = self.read(os.path.join(library_dir, "SKILL.md"))

        code, err = self.run_restore_err(
            "lama", "--archive", self.archive, "--file", self.ledger_file,
            "--yes",
        )
        self.assertEqual(code, 2)
        self.assertIn("sudah ada di pustaka", err)
        self.assertIn("--force", err)
        self.assertEqual(
            self.read(os.path.join(library_dir, "SKILL.md")), library_before
        )
        self.assertTrue(os.path.isfile(os.path.join(archive_path, "SKILL.md")))
        self.assertEqual(self.ledger_entries(), [])

        code, out = self.run_restore(
            "lama", "--archive", self.archive, "--file", self.ledger_file,
            "--yes", "--force",
        )
        self.assertEqual(code, 0)
        self.assertIn("   ke: %s" % library_dir, out)
        self.assertIn("Versi satu.", self.read(os.path.join(library_dir, "SKILL.md")))
        self.assertFalse(os.path.exists(archive_path))
        self.assertEqual(len(self.ledger_entries()), 1)

    # --- meminta izin user ---

    def test_requires_permission_without_yes(self):
        archive_path = self.write_skill(self.archive, "lama")
        original = sys.stdin
        try:
            sys.stdin = io.StringIO("n\n")
            code, out = self.run_restore(
                "lama", "--archive", self.archive, "--file", self.ledger_file,
            )
            self.assertEqual(code, 0)
            self.assertIn("Pulihkan Skill 'lama'", out)
            self.assertIn("[y/N]", out)
            self.assertIn("Dibatalkan: tidak ada yang dipindahkan.", out)
            self.assertTrue(os.path.isfile(os.path.join(archive_path, "SKILL.md")))
            self.assertFalse(os.path.exists(os.path.join(self.library, "lama")))
            self.assertEqual(self.ledger_entries(), [])

            sys.stdin = io.StringIO("yes\n")
            code, out = self.run_restore(
                "lama", "--archive", self.archive, "--file", self.ledger_file,
            )
            self.assertEqual(code, 0)
            self.assertIn("== Pulihkan Skill lama", out)
            self.assertNotIn("Dibatalkan", out)
        finally:
            sys.stdin = original

        self.assertFalse(os.path.exists(archive_path))
        self.assertTrue(
            os.path.isfile(os.path.join(self.library, "lama", "SKILL.md"))
        )
        self.assertEqual(len(self.ledger_entries()), 1)

    # --- nama Skill tidak ada dan masukan salah ---

    def test_unknown_skill_and_bad_inputs(self):
        self.write_skill(self.archive, "lama")
        os.makedirs(os.path.join(self.archive, "tanpa-skill-md"))

        code, err = self.run_restore_err(
            "tidak-ada", "--archive", self.archive, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan di arsip", err)

        code, err = self.run_restore_err(
            "a/b", "--archive", self.archive, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan di arsip", err)

        code, err = self.run_restore_err(
            "tanpa-skill-md", "--archive", self.archive, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan di arsip", err)

        missing_archive = os.path.join(self.root, "arsip-tidak-ada")
        code, err = self.run_restore_err(
            "lama", "--archive", missing_archive, "--yes"
        )
        self.assertEqual(code, 2)
        self.assertIn("direktori arsip tidak ada", err)

        missing_library = os.path.join(self.root, "pustaka-tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_restore.main(
                [missing_library, "lama", "--archive", self.archive, "--yes"]
            )
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

    # --- berkas Skill lain tidak disentuh, ledger bertambah ---

    def test_other_skills_untouched_and_ledger_appends(self):
        archive_path = self.write_skill(
            self.archive, "lama", description="Akan dipulihkan."
        )
        stay_dir = self.write_skill(self.archive, "tetap")
        other_dir = self.write_skill(
            self.library, "lain", description="Tetap di pustaka."
        )
        other_before = self.read(os.path.join(other_dir, "SKILL.md"))
        stay_before = self.read(os.path.join(stay_dir, "SKILL.md"))
        original = self.read(os.path.join(archive_path, "SKILL.md"))

        with open(self.ledger_file, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": 1, "date": "2026-12-18", "target": "lain"}) + "\n")

        code, out = self.run_restore(
            "lama", "--archive", self.archive, "--file", self.ledger_file,
            "--yes",
        )
        self.assertEqual(code, 0)
        self.assertIn("(entri 2)", out)

        self.assertEqual(os.listdir(self.archive), ["tetap"])
        self.assertEqual(
            self.read(os.path.join(stay_dir, "SKILL.md")), stay_before
        )
        self.assertEqual(
            sorted(os.listdir(self.library)), ["lain", "lama"]
        )
        self.assertEqual(
            self.read(os.path.join(other_dir, "SKILL.md")), other_before
        )
        self.assertEqual(
            self.read(os.path.join(self.library, "lama", "SKILL.md")), original
        )
        entries = self.ledger_entries()
        self.assertEqual([entry["id"] for entry in entries], [1, 2])
        self.assertEqual(entries[1]["target"], "lama")


class ArchiveListTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.archive = os.path.join(self.root, "arsip")
        self.ledger_file = os.path.join(self.root, "ledger.jsonl")
        os.makedirs(self.archive)

    def write_skill(self, name):
        skill_dir = os.path.join(self.archive, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: Skill contoh.\n---\n\n# %s\n" % (
                    name, name.title(),
                )
            )
        return skill_dir

    def write_ledger(self, entries):
        with open(self.ledger_file, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def run_list(self, *extra):
        return run_quiet(archive_list.main, [self.archive] + list(extra))

    def run_list_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = archive_list.main([self.archive] + list(extra))
        return code, err.getvalue()

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    # --- daftar urut nama + alasan dari entri ledger terakhir ---

    def test_lists_archived_skills_with_latest_reason(self):
        skill_dir = self.write_skill("baca-pdf")
        self.write_skill("kompres-pdf")
        os.makedirs(os.path.join(self.archive, "catatan"))
        with open(os.path.join(self.archive, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("bukan Skill\n")
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        listing_before = sorted(os.listdir(self.archive))

        self.write_ledger([
            {"date": "2026-12-18", "target": "baca-pdf",
             "gap": "arsip Skill baca-pdf: alasan lama", "note": "alasan lama"},
            {"date": "2026-12-19", "target": "baca-pdf",
             "gap": "arsip Skill baca-pdf: sudah usang", "note": "sudah usang"},
            {"date": "2026-12-18", "target": "skill-lain", "note": "tidak terkait"},
        ])

        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("== Daftar arsip %s (2 Skill)" % self.archive, out)
        self.assertIn("   baca-pdf  2026-12-19 — sudah usang", out)
        self.assertIn("   kompres-pdf  belum tercatat", out)
        self.assertIn("   Skill: 2 | tercatat: 1 | belum tercatat: 1", out)
        self.assertLess(out.index("baca-pdf"), out.index("kompres-pdf"))
        self.assertNotIn("tidak terkait", out)

        # skrip hanya membaca
        self.assertEqual(sorted(os.listdir(self.archive)), listing_before)
        self.assertEqual(self.read(os.path.join(skill_dir, "SKILL.md")), skill_before)

    # --- entri terbaru yang dipilih ---

    def test_newest_entry_wins(self):
        self.write_skill("lama")
        self.write_ledger([
            {"date": "2026-12-19", "target": "lama", "note": "pertama"},
            {"date": "2026-12-19", "target": "lama", "note": "kedua"},
        ])
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("   lama  2026-12-19 — kedua", out)
        self.assertNotIn("pertama", out)

        self.write_ledger([
            {"date": "2026-12-20", "target": "lama", "note": "lebih baru"},
            {"date": "2026-12-19", "target": "lama", "note": "lebih lama"},
        ])
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("   lama  2026-12-20 — lebih baru", out)
        self.assertNotIn("lebih lama", out)

        self.write_ledger([{"target": "lama", "note": "tanpa tanggal"}])
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("   lama  belum tercatat", out)
        self.assertIn("   Skill: 1 | tercatat: 0 | belum tercatat: 1", out)

    # --- alasan kosong jatuh ke gap ---

    def test_empty_reason_falls_back_to_gap(self):
        self.write_skill("lama")
        self.write_ledger([
            {"date": "2026-12-18", "target": "lama",
             "gap": "arsip Skill lama: duplikat", "note": ""},
        ])
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("   lama  2026-12-18 — arsip Skill lama: duplikat", out)

        self.write_ledger([
            {"date": "2026-12-18", "target": "lama", "gap": "", "note": ""},
        ])
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("   lama  2026-12-18 — (tanpa alasan)", out)

    # --- arsip kosong dan direktori arsip salah ---

    def test_empty_and_bad_archive_directories(self):
        code, out = self.run_list("--file", self.ledger_file)
        self.assertEqual(code, 0)
        self.assertIn("== Daftar arsip %s (0 Skill)" % self.archive, out)
        self.assertIn("   tidak ada direktori Skill di arsip ini", out)
        self.assertNotIn("Ringkasan", out)

        missing = os.path.join(self.root, "arsip-tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = archive_list.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("direktori arsip tidak ada", err.getvalue())

        not_dir = os.path.join(self.root, "arsip.md")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = archive_list.main([not_dir])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

    # --- tanpa ledger: semua belum tercatat, urut nama ---

    def test_without_ledger_entries_all_unrecorded(self):
        self.write_skill("kompres-pdf")
        skill_dir = self.write_skill("baca-pdf")
        self.write_skill("olah-gambar")
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))

        missing_ledger = os.path.join(self.root, "ledger-tidak-ada.jsonl")
        code, out = self.run_list("--file", missing_ledger)
        self.assertEqual(code, 0)
        self.assertIn("== Daftar arsip %s (3 Skill)" % self.archive, out)
        self.assertIn("   baca-pdf  belum tercatat", out)
        self.assertIn("   kompres-pdf  belum tercatat", out)
        self.assertIn("   olah-gambar  belum tercatat", out)
        self.assertLess(out.index("baca-pdf"), out.index("kompres-pdf"))
        self.assertLess(out.index("kompres-pdf"), out.index("olah-gambar"))
        self.assertIn("   Skill: 3 | tercatat: 0 | belum tercatat: 3", out)
        self.assertEqual(self.read(os.path.join(skill_dir, "SKILL.md")), skill_before)


class CiCheckOnlyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description, links=None, sumber=True,
                    evals="[]\n"):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
            "",
        ]
        for link in links or []:
            body.append(link)
        if sumber:
            body += [
                "",
                "## Sumber",
                "",
                "| Klaim | Sumber | Tanggal | Versi | Keyakinan |",
                "|---|---|---|---|---|",
                "| Teks | probe: baca | 2026-12-18 | 1 | A |",
            ]
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
        with open(
            os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write(evals)
        return skill_dir

    def write_target(self, text):
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def target_with_markers(self):
        return (
            "# Proyek\n"
            "\n"
            "Teks atas.\n"
            "%s\n"
            "%s\n"
            "## Bagian lain\n"
            % (
                catalog_insert.START_MARKER,
                catalog_insert.END_MARKER,
            )
        )

    def insert_catalog(self):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target]
        )

    def run_check(self, *extra):
        return run_quiet(ci_check.main, [self.library] + list(extra))

    def run_check_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_check.main([self.library] + list(extra))
        return code, err.getvalue()

    # --- pemeriksaan hanya untuk satu Skill ---

    def test_only_limits_validation_eval_and_links(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("rusak-validasi", "Tanpa bagian Sumber.", sumber=False)
        self.write_skill(
            "rusak-tautan", "Tautan rusak.",
            links=["Lihat [x](reference/hilang.md)."],
        )

        code, out = self.run_check("--only", "baca-pdf")
        self.assertEqual(code, 0)
        self.assertIn("== Periksa CI %s (1 Skill)" % self.library, out)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertNotIn("katalog", out)
        self.assertIn("   pemeriksaan: 3 | lulus: 3 | gagal: 0", out)

        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("   pemeriksaan: 3 | lulus: 1 | gagal: 2", out)

    # --- eval Skill lain tidak ikut dijalankan ---

    def test_only_skips_eval_cases_of_other_skills(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill(
            "rusak-eval", "Eval gagal.",
            evals='[{"skills": ["rusak-eval"], "query": "x", '
                  '"checks": [{"type": "file_exists", "path": "tidak-ada.md"}]}]\n',
        )

        code, out = self.run_check("--only", "baca-pdf")
        self.assertEqual(code, 0)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertIn("   pemeriksaan: 3 | lulus: 3 | gagal: 0", out)

        code, out = self.run_check("--only", "rusak-eval")
        self.assertEqual(code, 1)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   gagal: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertIn("   pemeriksaan: 3 | lulus: 2 | gagal: 1", out)

    # --- pemeriksaan katalog tetap berlaku untuk seluruh pustaka ---

    def test_only_keeps_catalog_check_for_whole_library(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        self.write_skill("skill-baru", "Skill baru.")

        code, out = self.run_check("--only", "baca-pdf", "--file", self.target)
        self.assertEqual(code, 1)
        self.assertIn("   lulus: validasi ketat", out)
        self.assertIn("   lulus: eval", out)
        self.assertIn("   lulus: tautan", out)
        self.assertIn("   gagal: katalog %s" % self.target, out)
        self.assertIn("   pemeriksaan: 4 | lulus: 3 | gagal: 1", out)

    # --- nama Skill tidak ada ---

    def test_only_unknown_skill_fails_with_clear_message(self):
        self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")

        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_check.main([self.library, "--only", "tidak-ada"])
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan", err.getvalue())
        self.assertIn("tidak-ada", err.getvalue())

        code, err = self.run_check_err("--only", "tidak-ada")
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan", err)

        empty = os.path.join(self.root, "pustaka-kosong")
        os.makedirs(empty)
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_check.main([empty, "--only", "baca-pdf"])
        self.assertEqual(code, 2)
        self.assertIn("Skill tidak ditemukan", err.getvalue())

    # --- --only tidak menulis berkas apa pun ---

    def test_only_is_read_only(self):
        skill_dir = self.write_skill("baca-pdf", "Mengekstrak teks dari PDF.")
        self.write_skill("kompres-pdf", "Mengompres PDF.")
        self.write_target(self.target_with_markers())
        self.assertEqual(self.insert_catalog()[0], 0)
        target_before = self.read(self.target)
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        listing_before = sorted(os.listdir(self.library))

        code, out = self.run_check("--only", "baca-pdf", "--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("   lulus: katalog %s" % self.target, out)
        self.assertIn("   pemeriksaan: 4 | lulus: 4 | gagal: 0", out)
        self.assertEqual(self.read(self.target), target_before)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "SKILL.md")), skill_before
        )
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)


class HelpAllTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.scripts = os.path.join(self.root, "scripts")
        os.makedirs(self.scripts)

    def write_script(self, name, content):
        path = os.path.join(self.scripts, name)
        parent = os.path.dirname(path)
        os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def run_list(self, *extra):
        return run_quiet(help_all.main, [self.scripts] + list(extra))

    def run_list_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = help_all.main([self.scripts] + list(extra))
        return code, err.getvalue()

    # --- daftar urut nama + baris pertama docstring ---

    def test_lists_scripts_sorted_with_first_docstring_line(self):
        self.write_script(
            "b.py",
            '"""Baris pertama skrip B.\n\nDetail lain di paragraf kedua.\n"""\n\nprint("b")\n',
        )
        a_path = self.write_script("a.py", "'''Skrip A satu baris.'''\n")
        self.write_script("catatan.txt", "bukan skrip\n")
        self.write_script("lib/x.py", '"""Tersembunyi di subdirektori."""\n')
        listing_before = sorted(os.listdir(self.scripts))
        a_before = self.read(a_path)

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("== Skrip %s (2 skrip)" % self.scripts, out)
        self.assertIn("Skrip A satu baris.", out)
        self.assertIn("Baris pertama skrip B.", out)
        self.assertNotIn("Detail lain", out)
        self.assertNotIn("x.py", out)
        self.assertNotIn("Tersembunyi", out)
        self.assertLess(out.index("a.py"), out.index("b.py"))
        self.assertIn("   skrip: 2 | berdeskripsi: 2 | tanpa deskripsi: 0", out)

        # skrip hanya membaca
        self.assertEqual(sorted(os.listdir(self.scripts)), listing_before)
        self.assertEqual(self.read(a_path), a_before)

    # --- tanpa docstring ditandai ---

    def test_scripts_without_docstring_are_marked(self):
        self.write_script("c.py", 'print("x")\n')
        self.write_script("d.py", '"""   \n\n"""\n')

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertEqual(out.count("(tanpa deskripsi)"), 2)
        self.assertIn("   skrip: 2 | berdeskripsi: 0 | tanpa deskripsi: 2", out)

    # --- baris pertama dirapikan, sintaks rusak dihitung tanpa deskripsi ---

    def test_docstring_first_line_is_normalized(self):
        self.write_script(
            "e.py",
            '"""\n  Skrip   dengan   spasi  .\n\nDetail.\n"""\n\nprint("e")\n',
        )
        self.write_script(
            "f.py", '"""Rusak sintaks.\n"""\n\ndef rusak(:\n    pass\n'
        )

        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("Skrip dengan spasi .", out)
        self.assertIn("(tanpa deskripsi)", out)
        self.assertIn("   skrip: 2 | berdeskripsi: 1 | tanpa deskripsi: 1", out)

    # --- direktori kosong dan direktori salah ---

    def test_empty_and_bad_directories(self):
        code, out = self.run_list()
        self.assertEqual(code, 0)
        self.assertIn("== Skrip %s (0 skrip)" % self.scripts, out)
        self.assertIn("   tidak ada skrip .py di sini", out)
        self.assertNotIn("Ringkasan", out)

        missing = os.path.join(self.root, "scripts-tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = help_all.main([missing])
        self.assertEqual(code, 2)
        self.assertIn("direktori scripts tidak ada", err.getvalue())

        not_dir = os.path.join(self.root, "berkas.md")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = help_all.main([not_dir])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

    # --- tanpa argumen: direktori scripts skrip ini ---

    def test_default_directory_lists_shipped_scripts(self):
        code, out = run_quiet(help_all.main, [])
        self.assertEqual(code, 0)
        self.assertIn("== Skrip ", out)
        self.assertIn("validate_skill.py", out)
        self.assertIn("help_all.py", out)
        self.assertIn("   skrip: ", out)


class SkillReplaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)

    def write_skill(self, name, description="Skill contoh.", text=None,
                    reference=None, evals=None, extra=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        content = "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
            name, description, name.title(),
        )
        if text:
            content += text
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(content)
        for rel, body in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
        if evals is not None:
            os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
            with open(
                os.path.join(skill_dir, "evals", "evals.json"), "w",
                encoding="utf-8",
            ) as fh:
                fh.write(evals)
        if extra is not None:
            with open(
                os.path.join(skill_dir, extra[0]), "w", encoding="utf-8"
            ) as fh:
                fh.write(extra[1])
        return skill_dir

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def run_replace(self, *extra):
        return run_quiet(skill_replace.main, [self.library] + list(extra))

    def run_replace_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_replace.main([self.library] + list(extra))
        return code, err.getvalue()

    # --- mengganti teks dan melaporkan per Skill ---

    def test_replaces_text_in_skill_files_and_reports(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            text="Teks lama sekali, lama.\n",
            reference={"kuirk.md": "isi lama\n"},
            extra=("catatan.txt", "lama di luar\n"),
        )
        other_dir = self.write_skill("kompres-pdf", text="Satu lama.\n")

        code, out = self.run_replace("--from", "lama", "--to", "baru")
        self.assertEqual(code, 0)
        self.assertIn("== Ganti teks %s (2 Skill)" % self.library, out)
        self.assertIn("== baca-pdf", out)
        self.assertIn("   diganti: SKILL.md (2 penggantian)", out)
        self.assertIn("   diganti: reference/kuirk.md (1 penggantian)", out)
        self.assertIn("== kompres-pdf", out)
        self.assertIn("   diganti: SKILL.md (1 penggantian)", out)
        self.assertIn(
            "   Skill: 2 | berkas: 3 | penggantian: 4 | ditulis: 3", out
        )
        self.assertLess(out.index("== baca-pdf"), out.index("== kompres-pdf"))

        skill_text = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.assertIn("Teks baru sekali, baru.", skill_text)
        self.assertNotIn("lama", skill_text)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "reference", "kuirk.md")),
            "isi baru\n",
        )
        self.assertEqual(
            self.read(os.path.join(skill_dir, "catatan.txt")),
            "lama di luar\n",
        )
        self.assertIn(
            "Satu baru.",
            self.read(os.path.join(other_dir, "SKILL.md")),
        )

    # --- --check melaporkan rencana tanpa menulis ---

    def test_check_reports_plan_without_writing(self):
        skill_dir = self.write_skill("baca-pdf", text="Satu lama.\n")
        skill_md = os.path.join(skill_dir, "SKILL.md")
        before = self.read(skill_md)
        os.utime(skill_md, (1000000000, 1000000000))

        code, out = self.run_replace(
            "--from", "lama", "--to", "baru", "--check"
        )
        self.assertEqual(code, 1)
        self.assertIn("   akan diganti: SKILL.md (1 penggantian)", out)
        self.assertIn(
            "   Skill: 1 | berkas: 1 | penggantian: 1 | akan ditulis: 1", out
        )
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertEqual(self.read(skill_md), before)
        self.assertEqual(os.stat(skill_md).st_mtime, 1000000000)

        code, out = self.run_replace("--from", "lama", "--to", "baru")
        self.assertEqual(code, 0)
        self.assertIn("   diganti: SKILL.md (1 penggantian)", out)
        self.assertNotIn("akan diganti", out)
        self.assertNotIn("--check", out)
        self.assertIn("Satu baru.", self.read(skill_md))

    # --- teks yang sama tidak menulis ulang berkas ---

    def test_same_text_does_not_rewrite_files(self):
        skill_dir = self.write_skill("sama", text="Ada lama.\n")
        skill_md = os.path.join(skill_dir, "SKILL.md")
        before = self.read(skill_md)
        os.utime(skill_md, (1000000000, 1000000000))

        code, out = self.run_replace("--from", "lama", "--to", "lama")
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada teks yang diganti", out)
        self.assertIn(
            "   Skill: 1 | berkas: 0 | penggantian: 0 | ditulis: 0", out
        )
        self.assertEqual(self.read(skill_md), before)
        self.assertEqual(os.stat(skill_md).st_mtime, 1000000000)

    # --- Skill tanpa teks yang cocok tidak ditulis ulang ---

    def test_skill_without_match_is_not_listed_or_rewritten(self):
        clean_dir = self.write_skill("bersih", text="Tidak ada apa-apa.\n")
        self.write_skill("kotor", text="Ada lama.\n")
        clean_md = os.path.join(clean_dir, "SKILL.md")
        clean_before = self.read(clean_md)
        os.utime(clean_md, (1000000000, 1000000000))

        code, out = self.run_replace("--from", "lama", "--to", "baru")
        self.assertEqual(code, 0)
        self.assertIn("== kotor", out)
        self.assertNotIn("== bersih", out)
        self.assertIn(
            "   Skill: 2 | berkas: 1 | penggantian: 1 | ditulis: 1", out
        )
        self.assertEqual(self.read(clean_md), clean_before)
        self.assertEqual(os.stat(clean_md).st_mtime, 1000000000)

    # --- pustaka kosong dan masukan salah ---

    def test_empty_library_and_bad_inputs(self):
        code, out = self.run_replace("--from", "lama", "--to", "baru")
        self.assertEqual(code, 0)
        self.assertIn("== Ganti teks %s (0 Skill)" % self.library, out)
        self.assertIn("   tidak ada teks yang diganti", out)
        self.assertIn(
            "   Skill: 0 | berkas: 0 | penggantian: 0 | ditulis: 0", out
        )

        code, err = self.run_replace_err("--from", "", "--to", "baru")
        self.assertEqual(code, 2)
        self.assertIn("tidak boleh kosong", err)

        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_replace.main([missing, "--from", "a", "--to", "b"])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

        not_dir = os.path.join(self.root, "berkas.md")
        with open(not_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_replace.main([not_dir, "--from", "a", "--to", "b"])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())


class ReleasePublishTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.releases = os.path.join(self.root, "rilis")
        self.target = os.path.join(self.root, "README.md")
        self.today = date.today().isoformat()

    def write_skill(self, name, description="Mengekstrak teks dari PDF."):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        return skill_dir

    def write_target(self, markers=True):
        content = ["# Proyek", "", "Teks atas."]
        if markers:
            content += [catalog_insert.START_MARKER, catalog_insert.END_MARKER]
        content.append("## Bagian lain")
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write("\n".join(content) + "\n")

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def archive(self):
        return os.path.join(self.releases, "release-%s.zip" % self.today)

    def notes(self):
        return os.path.join(self.releases, "release-%s.md" % self.today)

    def run_publish(self, *extra):
        return run_quiet(
            release_publish.main,
            [self.library, "--out-dir", self.releases] + list(extra),
        )

    def run_publish_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_publish.main(
                [self.library, "--out-dir", self.releases] + list(extra)
            )
        return code, err.getvalue()

    # --- potong rilis lalu perbarui katalog ---

    def test_cuts_release_and_updates_catalog(self):
        skill_dir = self.write_skill("baca-pdf")
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.write_target()

        code, out = self.run_publish("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn(
            "== Potong rilis %s (%s)" % (self.library, self.today), out
        )
        self.assertIn("   lulus: potong rilis", out)
        self.assertIn("   lulus: perbarui katalog %s" % self.target, out)
        self.assertIn("   langkah: 2 | lulus: 2 | gagal: 0", out)

        self.assertTrue(os.path.isfile(self.archive()))
        self.assertTrue(os.path.isfile(self.notes()))
        self.assertIn("# Katalog Skill", self.read(self.target))
        self.assertIn("| baca-pdf |", self.read(self.target))
        self.assertTrue(
            self.read(self.target).startswith("# Proyek\n\nTeks atas.\n")
        )
        self.assertEqual(
            self.read(os.path.join(skill_dir, "SKILL.md")), skill_before
        )

    # --- tanpa --file hanya memotong rilis ---

    def test_without_file_only_cuts_release(self):
        self.write_skill("baca-pdf")
        self.write_target()

        code, out = self.run_publish()
        self.assertEqual(code, 0)
        self.assertIn("   lulus: potong rilis", out)
        self.assertNotIn("katalog", out)
        self.assertIn("   langkah: 1 | lulus: 1 | gagal: 0", out)
        self.assertTrue(os.path.isfile(self.archive()))
        self.assertNotIn("# Katalog Skill", self.read(self.target))

    # --- menolak arsip rilis yang sudah ada tanpa --force ---

    def test_refuses_existing_archive_without_force(self):
        self.write_skill("baca-pdf", description="Versi satu.")
        self.write_target()
        self.assertEqual(self.run_publish("--file", self.target)[0], 0)
        with open(self.archive(), "rb") as fh:
            first_bytes = fh.read()
        target_before = self.read(self.target)

        self.write_skill("baca-pdf", description="Versi dua.")
        code, err = self.run_publish_err("--file", self.target)
        self.assertEqual(code, 2)
        self.assertIn("arsip rilis sudah ada", err)
        self.assertIn("--force", err)
        with open(self.archive(), "rb") as fh:
            self.assertEqual(fh.read(), first_bytes)
        self.assertEqual(self.read(self.target), target_before)

        code, out = self.run_publish("--file", self.target, "--force")
        self.assertEqual(code, 0)
        self.assertIn("   lulus: potong rilis", out)
        self.assertIn("   lulus: perbarui katalog %s" % self.target, out)
        self.assertIn("   langkah: 2 | lulus: 2 | gagal: 0", out)
        with open(self.archive(), "rb") as fh:
            self.assertNotEqual(fh.read(), first_bytes)
        self.assertIn("| baca-pdf | Versi dua. | - | 0 |", self.read(self.target))

    # --- masukan katalog salah gagal sebelum arsip ditulis ---

    def test_bad_catalog_markers_fail_before_cutting(self):
        self.write_skill("baca-pdf")
        self.write_target(markers=False)

        code, err = self.run_publish_err("--file", self.target)
        self.assertEqual(code, 2)
        self.assertIn("penanda tidak sah", err)
        self.assertFalse(os.path.exists(self.archive()))
        self.assertFalse(os.path.exists(self.notes()))

        missing = os.path.join(self.root, "tidak-ada.md")
        code, err = self.run_publish_err("--file", missing)
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err)

        directory_target = os.path.join(self.root, "folder.md")
        os.makedirs(directory_target)
        code, err = self.run_publish_err("--file", directory_target)
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err)
        self.assertFalse(os.path.exists(self.archive()))

    # --- langkah gagal dan pustaka salah ---

    def test_step_failure_and_bad_library(self):
        self.write_skill("baca-pdf")
        self.write_target()
        target_before = self.read(self.target)
        with open(self.releases, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")

        code, out = self.run_publish("--file", self.target)
        self.assertEqual(code, 1)
        self.assertIn("   gagal: potong rilis", out)
        self.assertNotIn("perbarui katalog", out)
        self.assertIn("   langkah: 1 | lulus: 0 | gagal: 1", out)
        self.assertEqual(self.read(self.target), target_before)

        missing = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = release_publish.main(
                [missing, "--out-dir", self.releases]
            )
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())


class CiFixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "pustaka")
        os.makedirs(self.library)
        self.target = os.path.join(self.root, "README.md")

    def write_skill(self, name, description="Mengekstrak teks dari PDF.",
                    links=None, reference=None):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        body = [
            "---",
            "name: %s" % name,
            "description: %s" % description,
            "---",
            "",
            "# %s" % name.title(),
            "",
        ]
        for link in links or []:
            body.append(link)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        return skill_dir

    def write_target(self, markers=True):
        content = ["# Proyek", "", "Teks atas."]
        if markers:
            content += [catalog_insert.START_MARKER, catalog_insert.END_MARKER]
        content.append("## Bagian lain")
        with open(self.target, "w", encoding="utf-8") as fh:
            fh.write("\n".join(content) + "\n")

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def insert_catalog(self):
        return run_quiet(
            catalog_insert.main, [self.library, "--file", self.target]
        )

    def run_fix(self, *extra):
        return run_quiet(ci_fix.main, [self.library] + list(extra))

    def run_fix_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_fix.main([self.library] + list(extra))
        return code, err.getvalue()

    # --- ganti tautan lalu perbarui katalog ---

    def test_fixes_links_and_updates_catalog(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            links=["Lihat [k](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        self.write_target()
        reference_before = self.read(
            os.path.join(skill_dir, "reference", "kuirk-csv.md")
        )

        code, out = self.run_fix("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("== Perbaiki %s" % self.library, out)
        self.assertIn("   lulus: ganti tautan", out)
        self.assertIn("   lulus: perbarui katalog %s" % self.target, out)
        self.assertIn("   langkah: 2 | lulus: 2 | gagal: 0", out)

        skill_text = self.read(os.path.join(skill_dir, "SKILL.md"))
        self.assertIn("[k](reference/kuirk-csv.md)", skill_text)
        self.assertNotIn("reference/kuirk.md)", skill_text)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "reference", "kuirk-csv.md")),
            reference_before,
        )
        self.assertIn("# Katalog Skill", self.read(self.target))
        self.assertIn("| baca-pdf |", self.read(self.target))

    # --- tanpa --file hanya mengganti tautan ---

    def test_without_file_only_fixes_links(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            links=["Lihat [k](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        self.write_target()

        code, out = self.run_fix()
        self.assertEqual(code, 0)
        self.assertIn("   lulus: ganti tautan", out)
        self.assertNotIn("katalog", out)
        self.assertIn("   langkah: 1 | lulus: 1 | gagal: 0", out)
        self.assertIn(
            "[k](reference/kuirk-csv.md)",
            self.read(os.path.join(skill_dir, "SKILL.md")),
        )
        self.assertNotIn("# Katalog Skill", self.read(self.target))

    # --- --check hanya melaporkan rencana ---

    def test_check_reports_plan_without_writing(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            links=["Lihat [k](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        self.write_target()
        skill_md = os.path.join(skill_dir, "SKILL.md")
        skill_before = self.read(skill_md)
        target_before = self.read(self.target)
        os.utime(skill_md, (1000000000, 1000000000))
        os.utime(self.target, (1000000000, 1000000000))

        code, out = self.run_fix("--file", self.target, "--check")
        self.assertEqual(code, 0)
        self.assertIn("   lulus: ganti tautan", out)
        self.assertIn("   lulus: perbarui katalog %s" % self.target, out)
        self.assertIn("   langkah: 2 | lulus: 2 | gagal: 0", out)
        self.assertEqual(self.read(skill_md), skill_before)
        self.assertEqual(self.read(self.target), target_before)
        self.assertEqual(os.stat(skill_md).st_mtime, 1000000000)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)

        code, out = self.run_fix("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("[k](reference/kuirk-csv.md)", self.read(skill_md))
        self.assertIn("# Katalog Skill", self.read(self.target))

    # --- masukan salah gagal dengan pesan jelas ---

    def test_bad_library_and_bad_catalog_markers(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            links=["Lihat [k](reference/kuirk.md)."],
            reference={"kuirk-csv.md": "kuirk csv\n"},
        )
        skill_md = os.path.join(skill_dir, "SKILL.md")
        skill_before = self.read(skill_md)
        self.write_target(markers=False)

        code, err = self.run_fix_err("--file", self.target)
        self.assertEqual(code, 2)
        self.assertIn("penanda tidak sah", err)
        self.assertEqual(self.read(skill_md), skill_before)

        missing = os.path.join(self.root, "tidak-ada.md")
        code, err = self.run_fix_err("--file", missing)
        self.assertEqual(code, 2)
        self.assertIn("tidak ditemukan", err)

        directory_target = os.path.join(self.root, "folder.md")
        os.makedirs(directory_target)
        code, err = self.run_fix_err("--file", directory_target)
        self.assertEqual(code, 2)
        self.assertIn("berupa direktori", err)

        missing_library = os.path.join(self.root, "tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ci_fix.main([missing_library])
        self.assertEqual(code, 2)
        self.assertIn("bukan direktori", err.getvalue())

    # --- tautan tanpa usulan tetap lulus; katalog mutakhir tidak ditulis ---

    def test_unfixable_link_and_current_catalog_still_pass(self):
        skill_dir = self.write_skill(
            "baca-pdf",
            links=["Lihat [x](docs/xyz.md)."],
        )
        self.write_target()
        self.assertEqual(self.insert_catalog()[0], 0)
        skill_before = self.read(os.path.join(skill_dir, "SKILL.md"))
        target_before = self.read(self.target)
        os.utime(self.target, (1000000000, 1000000000))

        code, out = self.run_fix("--file", self.target)
        self.assertEqual(code, 0)
        self.assertIn("   lulus: ganti tautan", out)
        self.assertIn("   lulus: perbarui katalog %s" % self.target, out)
        self.assertIn("   langkah: 2 | lulus: 2 | gagal: 0", out)
        self.assertEqual(
            self.read(os.path.join(skill_dir, "SKILL.md")), skill_before
        )
        self.assertEqual(self.read(self.target), target_before)
        self.assertEqual(os.stat(self.target).st_mtime, 1000000000)


class SkillCopyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.source = os.path.join(self.root, "pustaka-asal")
        self.destination = os.path.join(self.root, "pustaka-tujuan")
        os.makedirs(self.source)
        os.makedirs(self.destination)

    def write_skill(self, library, name, description="Skill contoh.",
                    reference=None, extra=None):
        skill_dir = os.path.join(library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "---\nname: %s\ndescription: %s\n---\n\n# %s\n" % (
                    name, description, name.title(),
                )
            )
        for rel, content in (reference or {}).items():
            path = os.path.join(skill_dir, "reference", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        if extra is not None:
            with open(
                os.path.join(skill_dir, extra[0]), "w", encoding="utf-8"
            ) as fh:
                fh.write(extra[1])
        return skill_dir

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def run_copy(self, *extra):
        return run_quiet(
            skill_copy.main,
            [self.source, self.destination] + list(extra),
        )

    def run_copy_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_copy.main(
                [self.source, self.destination] + list(extra)
            )
        return code, err.getvalue()

    # --- menyalin Skill, Skill lain tidak disentuh ---

    def test_copies_skill_and_leaves_others_untouched(self):
        source_dir = self.write_skill(
            self.source, "baca-pdf",
            reference={"kuirk.md": "kuirk pdf\n"},
            extra=("catatan.txt", "bukan bagian Skill\n"),
        )
        self.write_skill(self.source, "lain")
        stay_dir = self.write_skill(self.destination, "tetap")
        source_before = self.read(os.path.join(source_dir, "SKILL.md"))
        stay_before = self.read(os.path.join(stay_dir, "SKILL.md"))
        source_listing = sorted(os.listdir(self.source))

        code, out = self.run_copy("baca-pdf", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("== Salin Skill baca-pdf", out)
        self.assertIn("   dari: %s" % source_dir, out)
        target = os.path.join(self.destination, "baca-pdf")
        self.assertIn("   ke: %s" % target, out)

        self.assertEqual(
            self.read(os.path.join(target, "SKILL.md")), source_before
        )
        self.assertEqual(
            self.read(os.path.join(target, "reference", "kuirk.md")),
            "kuirk pdf\n",
        )
        self.assertEqual(
            self.read(os.path.join(target, "catatan.txt")),
            "bukan bagian Skill\n",
        )
        self.assertEqual(sorted(os.listdir(self.destination)), ["baca-pdf", "tetap"])
        self.assertEqual(
            self.read(os.path.join(stay_dir, "SKILL.md")), stay_before
        )
        self.assertEqual(sorted(os.listdir(self.source)), source_listing)
        self.assertEqual(
            self.read(os.path.join(source_dir, "SKILL.md")), source_before
        )

    # --- menolak menimpa tanpa --force ---

    def test_refuses_existing_target_without_force(self):
        source_dir = self.write_skill(
            self.source, "lama", description="Versi dua."
        )
        target_dir = self.write_skill(
            self.destination, "lama", description="Versi satu.",
            reference={"lama.md": "isi lama\n"},
        )
        target_before = self.read(os.path.join(target_dir, "SKILL.md"))

        code, err = self.run_copy_err("lama", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("sudah ada di pustaka tujuan", err)
        self.assertIn("--force", err)
        self.assertEqual(
            self.read(os.path.join(target_dir, "SKILL.md")), target_before
        )
        self.assertTrue(
            os.path.isfile(os.path.join(target_dir, "reference", "lama.md"))
        )

        code, out = self.run_copy("lama", "--yes", "--force")
        self.assertEqual(code, 0)
        self.assertIn("   ke: %s" % target_dir, out)
        self.assertIn(
            "Versi dua.", self.read(os.path.join(target_dir, "SKILL.md"))
        )
        self.assertTrue(
            os.path.isfile(os.path.join(source_dir, "SKILL.md"))
        )

    # --- meminta izin user ---

    def test_requires_permission_without_yes(self):
        self.write_skill(self.source, "lama")
        original = sys.stdin
        try:
            sys.stdin = io.StringIO("n\n")
            code, out = self.run_copy("lama")
            self.assertEqual(code, 0)
            self.assertIn("Salin Skill 'lama'", out)
            self.assertIn("[y/N]", out)
            self.assertIn("Dibatalkan: tidak ada yang disalin.", out)
            self.assertNotIn(
                "lama", os.listdir(self.destination)
            )

            sys.stdin = io.StringIO("ya\n")
            code, out = self.run_copy("lama")
            self.assertEqual(code, 0)
            self.assertIn("== Salin Skill lama", out)
            self.assertNotIn("Dibatalkan", out)
        finally:
            sys.stdin = original

        self.assertIn("lama", os.listdir(self.destination))
        self.assertTrue(
            os.path.isfile(
                os.path.join(self.destination, "lama", "SKILL.md")
            )
        )

    # --- nama Skill tidak ada dan pustaka tidak sah ---

    def test_unknown_skill_and_bad_libraries(self):
        self.write_skill(self.source, "lain")
        os.makedirs(os.path.join(self.source, "tanpa-skill-md"))

        for name in ("tidak-ada", "a/b", "tanpa-skill-md"):
            code, err = self.run_copy_err(name, "--yes")
            self.assertEqual(code, 2, name)
            self.assertIn("Skill tidak ditemukan di pustaka asal", err)

        missing_source = os.path.join(self.root, "asal-tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_copy.main([missing_source, self.destination, "lain", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("pustaka asal bukan direktori", err.getvalue())

        source_file = os.path.join(self.root, "asal.md")
        with open(source_file, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_copy.main([source_file, self.destination, "lain", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("pustaka asal bukan direktori", err.getvalue())

        missing_destination = os.path.join(self.root, "tujuan-tidak-ada")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_copy.main([self.source, missing_destination, "lain", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("pustaka tujuan bukan direktori", err.getvalue())

        destination_file = os.path.join(self.root, "tujuan.md")
        with open(destination_file, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = skill_copy.main([self.source, destination_file, "lain", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("pustaka tujuan bukan direktori", err.getvalue())

    # --- --force mengganti seluruh direktori tujuan ---

    def test_force_replaces_whole_directory_and_keeps_other_skills(self):
        source_dir = self.write_skill(
            self.source, "lama", description="Baru.",
            reference={"baru.md": "isi baru\n"},
        )
        target_dir = self.write_skill(
            self.destination, "lama", description="Lama.",
            extra=("hapus.txt", "isi lama\n"),
        )
        stay_dir = self.write_skill(self.destination, "tetap")
        stay_before = self.read(os.path.join(stay_dir, "SKILL.md"))
        source_before = self.read(os.path.join(source_dir, "SKILL.md"))

        code, out = self.run_copy("lama", "--yes", "--force")
        self.assertEqual(code, 0)
        self.assertIn("== Salin Skill lama", out)
        self.assertIn(
            "Baru.", self.read(os.path.join(target_dir, "SKILL.md"))
        )
        self.assertTrue(
            os.path.isfile(os.path.join(target_dir, "reference", "baru.md"))
        )
        self.assertFalse(
            os.path.exists(os.path.join(target_dir, "hapus.txt"))
        )
        self.assertNotIn(
            "lama.md", os.listdir(os.path.join(target_dir, "reference"))
        )
        self.assertEqual(
            self.read(os.path.join(stay_dir, "SKILL.md")), stay_before
        )
        self.assertEqual(
            self.read(os.path.join(source_dir, "SKILL.md")), source_before
        )


class ProgressTargetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def add(self, gap, decision, date, target=None, confidence="C", source=None):
        argv = [
            "--file", self.path, "add", "--gap", gap, "--decision", decision,
            "--date", date, "--confidence", confidence,
        ]
        if target:
            argv += ["--target", target]
        if source:
            argv += ["--source", source]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0, "gagal menambah catatan uji: %s" % gap)

    def run_target(self, *extra):
        return run_quiet(progress_target.main, ["--file", self.path] + list(extra))

    # --- riwayat per target urut nama ---

    def test_history_per_target_sorted_with_last_entry_and_confidence(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("endpoint ekspor berubah", "patch", "2026-12-02",
                 target="pakai-sdk-x", confidence="A", source="probe")
        self.add("membaca PDF hasil scan", "skill", "2026-12-10",
                 target="baca-pdf-scan", confidence="C")
        self.add("versi Python proyek", "memory", "2026-11-20",
                 target="env:python", confidence="U")

        code, out = self.run_target()
        self.assertEqual(code, 0)
        self.assertIn("== Riwayat target %s (3 target)" % self.path, out)
        self.assertIn("== pakai-sdk-x (2 catatan)", out)
        self.assertLess(out.index("== baca-pdf-scan"), out.index("== env:python"))
        self.assertLess(out.index("== env:python"), out.index("== pakai-sdk-x"))

        sdk = out.split("== pakai-sdk-x")[1]
        self.assertIn("tanggal terakhir: 2026-12-02", sdk)
        self.assertIn("keputusan terakhir: patch", sdk)
        self.assertIn("keyakinan: A=1 | B=1 | C=0 | U=0", sdk)

        pdf = out.split("== baca-pdf-scan")[1].split("== env:python")[0]
        self.assertIn("tanggal terakhir: 2026-12-10", pdf)
        self.assertIn("keputusan terakhir: skill", pdf)
        self.assertIn("keyakinan: A=0 | B=0 | C=1 | U=0", pdf)

        python_env = out.split("== env:python")[1].split("== pakai-sdk-x")[0]
        self.assertIn("keyakinan: A=0 | B=0 | C=0 | U=1", python_env)

        self.assertIn("target: 3 | tercatat: 3 | belum tercatat: 0", out)

    def test_last_entry_uses_date_not_file_order(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "date": "2026-12-02", "gap": "baru", '
                '"decision": "patch", "target": "pakai-sdk-x", '
                '"confidence": "A", "sources": ["probe"]}\n'
                '{"id": 2, "date": "2026-11-05", "gap": "lama", '
                '"decision": "skill", "target": "pakai-sdk-x", '
                '"confidence": "B", "sources": ["docs"]}\n'
            )
        code, out = self.run_target("--target", "pakai-sdk-x")
        self.assertEqual(code, 0)
        self.assertIn("== pakai-sdk-x (2 catatan)", out)
        self.assertIn("tanggal terakhir: 2026-12-02", out)
        self.assertIn("keputusan terakhir: patch", out)
        self.assertIn("keyakinan: A=1 | B=1 | C=0 | U=0", out)

    # --- --target untuk satu nama saja ---

    def test_target_filter_prints_only_that_target(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("membaca PDF", "skill", "2026-12-10",
                 target="baca-pdf", confidence="B", source="docs")

        code, out = self.run_target("--target", "baca-pdf")
        self.assertEqual(code, 0)
        self.assertIn("== Riwayat target %s (1 target)" % self.path, out)
        self.assertIn("== baca-pdf (1 catatan)", out)
        self.assertIn("keyakinan: A=0 | B=1 | C=0 | U=0", out)
        self.assertNotIn("pakai-sdk-x", out)
        self.assertIn("target: 1 | tercatat: 1 | belum tercatat: 0", out)

    def test_target_without_records_is_marked_belum_tercatat(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")

        code, out = self.run_target("--target", "tidak-tercatat")
        self.assertEqual(code, 0)
        self.assertIn("tidak-tercatat  belum tercatat", out)
        self.assertIn("target: 1 | tercatat: 0 | belum tercatat: 1", out)
        self.assertNotIn("pakai-sdk-x", out)

    # --- ketahanan masukan ---

    def test_missing_ledger_fails_with_clear_message(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = progress_target.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = progress_target.main(["--file", missing, "--target", "x"])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())

    def test_empty_and_corrupt_ledger(self):
        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_target()
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "date": "2026-12-01", "gap": "bisa dibaca", '
                '"decision": "none", "confidence": "C"}\n'
                "bukan json\n"
            )
        code, out = self.run_target()
        self.assertEqual(code, 0)
        self.assertIn("== %s (1 catatan)" % progress_target.WITHOUT_TARGET, out)
        self.assertIn("target: 1 | tercatat: 1 | belum tercatat: 0", out)

    def test_entries_without_date_show_tanpa_tanggal(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "gap": "tanpa tanggal", "decision": "skill", '
                '"target": "pakai-sdk-x", "confidence": "C"}\n'
            )
        code, out = self.run_target()
        self.assertEqual(code, 0)
        self.assertIn("tanggal terakhir: %s" % progress_target.NO_DATE, out)
        self.assertIn("keputusan terakhir: skill", out)

    # --- --out menulis laporan Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("endpoint ekspor berubah", "patch", "2026-12-02",
                 target="pakai-sdk-x", confidence="A", source="probe")
        self.add("membaca PDF hasil scan", "skill", "2026-12-10",
                 target="baca-pdf-scan", confidence="C")

        code, plain = self.run_target()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "riwayat.md")
        code, out = self.run_target("--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Riwayat Target Skill\n"))
        self.assertIn("Ledger: %s (2 target)" % self.path, text)
        self.assertLess(text.index("## baca-pdf-scan"), text.index("## pakai-sdk-x"))

        sdk = text.split("## pakai-sdk-x")[1].split("## Ringkasan")[0]
        self.assertIn("- catatan: 2", sdk)
        self.assertIn("- tanggal terakhir: 2026-12-02", sdk)
        self.assertIn("- keputusan terakhir: patch", sdk)
        self.assertIn("- keyakinan: A=1 | B=1 | C=0 | U=0", sdk)

        pdf = text.split("## baca-pdf-scan")[1].split("## pakai-sdk-x")[0]
        self.assertIn("- catatan: 1", pdf)
        self.assertIn("- tanggal terakhir: 2026-12-10", pdf)
        self.assertIn("- keputusan terakhir: skill", pdf)
        self.assertIn("- keyakinan: A=0 | B=0 | C=1 | U=0", pdf)

        self.assertIn(
            "## Ringkasan\n\ntarget: 2 | tercatat: 2 | belum tercatat: 0\n", text
        )

    def test_out_with_target_filter_and_belum_tercatat(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")

        target = os.path.join(self.tmp.name, "satu.md")
        code, out = self.run_target("--target", "pakai-sdk-x", "--out", target)
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Ledger: %s (1 target)" % self.path, text)
        self.assertIn("## pakai-sdk-x", text)
        self.assertIn("- catatan: 1", text)
        self.assertIn(
            "target: 1 | tercatat: 1 | belum tercatat: 0", text
        )

        missing = os.path.join(self.tmp.name, "kosong.md")
        code, out = self.run_target("--target", "tidak-tercatat", "--out", missing)
        self.assertEqual(code, 0)
        with open(missing, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("## tidak-tercatat", text)
        self.assertIn("- belum tercatat", text)
        self.assertIn(
            "target: 1 | tercatat: 0 | belum tercatat: 1", text
        )

    def test_out_write_failure_returns_1(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = progress_target.main(
                ["--file", self.path, "--out", directory]
            )
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== Riwayat target", out.getvalue())


class LedgerOrphansTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.library = os.path.join(self.root, "skills")
        os.makedirs(self.library)
        self.path = os.path.join(self.root, "ledger.jsonl")

    def write_skill(self, name):
        skill_dir = os.path.join(self.library, name)
        os.makedirs(skill_dir, exist_ok=True)
        with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as fh:
            fh.write("---\nname: %s\ndescription: Mengolah X. Gunakan saat X.\n---\n" % name)

    def add(self, gap, decision, date, target, confidence="C", source=None):
        argv = [
            "--file", self.path, "add", "--gap", gap, "--decision", decision,
            "--date", date, "--confidence", confidence, "--target", target,
        ]
        if source:
            argv += ["--source", source]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0, "gagal menambah catatan uji: %s" % gap)

    def run_orphans(self, *extra):
        return run_quiet(
            ledger_orphans.main,
            [self.library, "--file", self.path] + list(extra),
        )

    def run_orphans_err(self, library=None, ledger_path=None):
        err = io.StringIO()
        argv = ["--file", ledger_path or self.path]
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_orphans.main([library or self.library] + argv)
        return code, err.getvalue()

    # --- target tanpa Skill, urut nama, jumlah catatan dan tanggal terakhir ---

    def test_orphans_sorted_with_counts_and_last_date(self):
        self.write_skill("baca-pdf")
        self.add("pakai SDK lama", "skill", "2026-11-05",
                 target="pakai-sdk-lama", confidence="B", source="docs")
        self.add("pakai SDK lama lagi", "patch", "2026-12-02",
                 target="pakai-sdk-lama", confidence="A", source="probe")
        self.add("skill hilang", "skill", "2026-12-10",
                 target="skill-hilang", confidence="C")
        self.add("pakai SDK sekarang", "skill", "2026-12-11",
                 target="baca-pdf", confidence="B", source="docs")

        code, out = self.run_orphans()
        self.assertEqual(code, 0)
        self.assertIn("== Target tanpa Skill %s (2 target)" % self.library, out)
        self.assertLess(out.index("pakai-sdk-lama"), out.index("skill-hilang"))
        self.assertIn(
            "   pakai-sdk-lama  2 catatan  tanggal terakhir: 2026-12-02", out
        )
        self.assertIn(
            "   skill-hilang  1 catatan  tanggal terakhir: 2026-12-10", out
        )
        self.assertNotIn("baca-pdf", out)
        self.assertIn(
            "   target: 3 | di pustaka: 1 | tanpa Skill: 2 | kunci memori: 0", out
        )

    def test_directory_without_skill_md_counts_as_orphan(self):
        os.makedirs(os.path.join(self.library, "tanpa-skill-md"))
        self.add("skill tanpa SKILL.md", "skill", "2026-12-01",
                 target="tanpa-skill-md", confidence="C")
        code, out = self.run_orphans()
        self.assertEqual(code, 0)
        self.assertIn(
            "   tanpa-skill-md  1 catatan  tanggal terakhir: 2026-12-01", out
        )
        self.assertIn(
            "   target: 1 | di pustaka: 0 | tanpa Skill: 1 | kunci memori: 0", out
        )

    def test_entry_without_date_shows_tanpa_tanggal(self):
        self.add("tanpa tanggal", "skill", "2026-12-01",
                 target="skill-hilang", confidence="C")
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "gap": "tanpa tanggal", "decision": "skill", '
                '"target": "skill-hilang", "confidence": "C"}\n'
            )
        code, out = self.run_orphans()
        self.assertEqual(code, 0)
        self.assertIn(
            "   skill-hilang  1 catatan  tanggal terakhir: %s" % ledger_orphans.NO_DATE,
            out,
        )

    # --- kunci memori dilewati dan dilaporkan terpisah ---

    def test_memory_keys_skipped_and_reported_separately(self):
        self.add("versi Python proyek", "memory", "2026-11-20",
                 target="env:python", confidence="C")
        self.add("versi Python proyek lagi", "memory", "2026-12-05",
                 target="env:python", confidence="C")
        self.add("skill hilang", "skill", "2026-12-10",
                 target="skill-hilang", confidence="C")

        code, out = self.run_orphans()
        self.assertEqual(code, 0)
        self.assertIn("== Target tanpa Skill %s (1 target)" % self.library, out)
        orphan_part = out.split("== Kunci memori")[0]
        self.assertIn("skill-hilang", orphan_part)
        self.assertNotIn("env:python", orphan_part)

        self.assertIn("== Kunci memori (dilewati, 1)", out)
        memory_part = out.split("== Kunci memori")[1].split("== Ringkasan")[0]
        self.assertIn("   env:python  2 catatan", memory_part)
        self.assertNotIn("skill-hilang", memory_part)
        self.assertIn(
            "   target: 2 | di pustaka: 0 | tanpa Skill: 1 | kunci memori: 1", out
        )

    def test_no_orphans(self):
        self.write_skill("baca-pdf")
        self.add("pakai SDK", "skill", "2026-12-11",
                 target="baca-pdf", confidence="B", source="docs")
        code, out = self.run_orphans()
        self.assertEqual(code, 0)
        self.assertIn("== Target tanpa Skill %s (0 target)" % self.library, out)
        self.assertIn("   tidak ada target tanpa Skill di ledger", out)
        self.assertNotIn("== Kunci memori", out)
        self.assertIn(
            "   target: 1 | di pustaka: 1 | tanpa Skill: 0 | kunci memori: 0", out
        )

    # --- masukan tidak sah ---

    def test_missing_or_invalid_ledger_and_library(self):
        missing = os.path.join(self.root, "tidak-ada.jsonl")
        code, err = self.run_orphans_err(ledger_path=missing)
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(missing, err)

        code, err = self.run_orphans_err(
            library=os.path.join(self.root, "pustaka-tidak-ada")
        )
        self.assertEqual(code, 2)
        self.assertIn("ERROR direktori pustaka tidak ada", err)

        file_library = os.path.join(self.root, "bukan-direktori")
        with open(file_library, "w", encoding="utf-8") as fh:
            fh.write("x\n")
        code, err = self.run_orphans_err(library=file_library)
        self.assertEqual(code, 2)
        self.assertIn("ERROR bukan direktori", err)

    def test_script_only_reads_files(self):
        self.write_skill("baca-pdf")
        self.add("skill hilang", "skill", "2026-12-10",
                 target="skill-hilang", confidence="C")
        with open(self.path, encoding="utf-8") as fh:
            ledger_before = fh.read()
        skill_md = os.path.join(self.library, "baca-pdf", "SKILL.md")
        with open(skill_md, encoding="utf-8") as fh:
            skill_before = fh.read()
        listing_before = sorted(os.listdir(self.library))

        code, _ = self.run_orphans()
        self.assertEqual(code, 0)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), ledger_before)
        with open(skill_md, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), skill_before)
        self.assertEqual(sorted(os.listdir(self.library)), listing_before)

    # --- --out menulis laporan Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.write_skill("baca-pdf")
        self.add("pakai SDK lama", "skill", "2026-11-05",
                 target="pakai-sdk-lama", confidence="B", source="docs")
        self.add("pakai SDK lama lagi", "patch", "2026-12-02",
                 target="pakai-sdk-lama", confidence="A", source="probe")
        self.add("skill hilang", "skill", "2026-12-10",
                 target="skill-hilang", confidence="C")
        self.add("pakai SDK sekarang", "skill", "2026-12-11",
                 target="baca-pdf", confidence="B", source="docs")
        self.add("versi Python proyek", "memory", "2026-11-20",
                 target="env:python", confidence="C")
        self.add("versi Python proyek lagi", "memory", "2026-12-05",
                 target="env:python", confidence="C")

        code, plain = self.run_orphans()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "yatim.md")
        code, out = self.run_orphans("--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Target Tanpa Skill\n"))
        self.assertIn("Pustaka: %s (2 target)" % self.library, text)
        self.assertLess(text.index("## pakai-sdk-lama"), text.index("## skill-hilang"))

        lama = text.split("## pakai-sdk-lama")[1].split("## skill-hilang")[0]
        self.assertIn("- catatan: 2", lama)
        self.assertIn("- tanggal terakhir: 2026-12-02", lama)

        hilang = text.split("## skill-hilang")[1].split("## Kunci memori")[0]
        self.assertIn("- catatan: 1", hilang)
        self.assertIn("- tanggal terakhir: 2026-12-10", hilang)

        memori = text.split("## Kunci memori (dilewati)")[1].split("## Ringkasan")[0]
        self.assertIn("- env:python: 2 catatan", memori)
        self.assertIn(
            "## Ringkasan\n\ntarget: 4 | di pustaka: 1 | tanpa Skill: 2 | kunci memori: 1",
            text,
        )

    def test_out_with_no_orphans_and_no_memory_keys(self):
        self.write_skill("baca-pdf")
        self.add("pakai SDK", "skill", "2026-12-11",
                 target="baca-pdf", confidence="B", source="docs")
        target = os.path.join(self.tmp.name, "bersih.md")
        code, _ = self.run_orphans("--out", target)
        self.assertEqual(code, 0)
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Pustaka: %s (0 target)" % self.library, text)
        self.assertIn("tidak ada target tanpa Skill di ledger", text)
        self.assertNotIn("## Kunci memori", text)
        self.assertIn(
            "## Ringkasan\n\ntarget: 1 | di pustaka: 1 | tanpa Skill: 0 | kunci memori: 0",
            text,
        )

    def test_out_write_failure_returns_1(self):
        self.write_skill("baca-pdf")
        self.add("skill hilang", "skill", "2026-12-10",
                 target="skill-hilang", confidence="C")
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_orphans.main(
                [self.library, "--file", self.path, "--out", directory]
            )
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== Target tanpa Skill", out.getvalue())


class LedgerWindowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def add(self, gap, decision, date, target=None, confidence="C", source=None):
        argv = [
            "--file", self.path, "add", "--gap", gap, "--decision", decision,
            "--date", date, "--confidence", confidence,
        ]
        if target:
            argv += ["--target", target]
        if source:
            argv += ["--source", source]
        code, _ = run_quiet(ledger.main, argv)
        self.assertEqual(code, 0, "gagal menambah catatan uji: %s" % gap)

    def run_window(self, *extra):
        return run_quiet(ledger_window.main, ["--file", self.path] + list(extra))

    def run_window_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_window.main(["--file", self.path] + list(extra))
        return code, err.getvalue()

    def write_three(self):
        self.add("pakai SDK X", "skill", "2026-11-05",
                 target="pakai-sdk-x", confidence="B", source="docs")
        self.add("versi Python proyek", "memory", "2026-12-02",
                 target="env:python", confidence="C")
        self.add("membaca PDF", "skill", "2026-12-10",
                 target="baca-pdf", confidence="A", source="probe")
        self.add("endpoint berubah", "patch", "2026-01-15",
                 target="pakai-sdk-x", confidence="U")

    # --- rentang tanggal, urut tanggal ---

    def test_window_between_dates_sorted_with_summary(self):
        self.write_three()
        code, out = self.run_window("--from", "2026-12-01", "--to", "2026-12-31")
        self.assertEqual(code, 0)
        self.assertIn(
            "== Catatan ledger %s (2026-12-01 s.d. 2026-12-31)" % self.path, out
        )
        self.assertLess(out.index("2026-12-02"), out.index("2026-12-10"))
        self.assertNotIn("2026-11-05", out)
        self.assertNotIn("2026-01-15", out)
        self.assertIn("gap=versi Python proyek", out)
        self.assertIn("gap=membaca PDF", out)
        self.assertIn("catatan: 2", out)
        self.assertIn("keputusan: skill=1 | patch=0 | memory=1 | none=0", out)
        self.assertIn("keyakinan: A=1 | B=0 | C=1 | U=0", out)

    def test_bounds_are_inclusive(self):
        self.write_three()
        code, out = self.run_window("--from", "2026-12-02", "--to", "2026-12-10")
        self.assertEqual(code, 0)
        self.assertIn("2026-12-02", out)
        self.assertIn("2026-12-10", out)
        self.assertIn("catatan: 2", out)

    # --- satu batas atau tanpa batas ---

    def test_only_one_bound_or_none(self):
        self.write_three()
        code, out = self.run_window("--from", "2026-12-05")
        self.assertEqual(code, 0)
        self.assertIn("(sejak 2026-12-05)", out)
        self.assertIn("2026-12-10", out)
        self.assertNotIn("2026-12-02", out)
        self.assertNotIn("2026-11-05", out)
        self.assertIn("catatan: 1", out)

        code, out = self.run_window("--to", "2026-11-30")
        self.assertEqual(code, 0)
        self.assertIn("(sampai 2026-11-30)", out)
        self.assertIn("2026-01-15", out)
        self.assertIn("2026-11-05", out)
        self.assertNotIn("2026-12-02", out)
        self.assertIn("catatan: 2", out)

        code, out = self.run_window()
        self.assertEqual(code, 0)
        self.assertIn("(semua tanggal)", out)
        self.assertIn("catatan: 4", out)
        self.assertLess(out.index("2026-01-15"), out.index("2026-11-05"))

    def test_empty_window_shows_no_records(self):
        self.write_three()
        code, out = self.run_window("--from", "2025-01-01", "--to", "2025-12-31")
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada catatan di rentang ini", out)
        self.assertIn("catatan: 0", out)
        self.assertIn("keputusan: skill=0 | patch=0 | memory=0 | none=0", out)
        self.assertIn("keyakinan: A=0 | B=0 | C=0 | U=0", out)

    # --- masukan tidak sah dan ketahanan ---

    def test_invalid_dates_fail_with_clear_message(self):
        self.write_three()
        for flag, value in (("--from", "12-2026"), ("--to", "2026-13-01"),
                            ("--from", "kemarin"), ("--to", "2026/12/01")):
            code, err = self.run_window_err(flag, value)
            self.assertEqual(code, 2, value)
            self.assertIn("ERROR tanggal %s tidak sah" % flag, err)
            self.assertIn(value, err)
            self.assertIn("YYYY-MM-DD", err)

    def test_missing_and_empty_ledger(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_window.main(["--file", missing, "--from", "2026-12-01"])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_window()
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

    def test_entries_without_date_are_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(
                '{"id": 1, "gap": "bertanggal", "decision": "skill", '
                '"target": "x", "confidence": "C", "date": "2026-12-05"}\n'
                '{"id": 2, "gap": "tanpa tanggal", "decision": "skill", '
                '"target": "x", "confidence": "C"}\n'
                "bukan json\n"
            )
        code, out = self.run_window("--from", "2026-12-01", "--to", "2026-12-31")
        self.assertEqual(code, 0)
        self.assertIn("gap=bertanggal", out)
        self.assertNotIn("tanpa tanggal", out)
        self.assertIn("catatan: 1", out)

    def test_script_only_reads_ledger(self):
        self.write_three()
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, _ = self.run_window("--from", "2026-12-01")
        self.assertEqual(code, 0)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --out menulis laporan Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.write_three()
        code, plain = self.run_window("--from", "2026-12-01", "--to", "2026-12-31")
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "jendela.md")
        code, out = self.run_window(
            "--from", "2026-12-01", "--to", "2026-12-31", "--out", target
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Catatan Ledger\n"))
        self.assertIn(
            "Ledger: %s (2026-12-01 s.d. 2026-12-31)" % self.path, text
        )
        self.assertIn("- [2] 2026-12-02  gap=versi Python proyek", text)
        self.assertIn("decision=memory  target=env:python  confidence=C", text)
        self.assertIn("- [3] 2026-12-10  gap=membaca PDF", text)
        self.assertIn("decision=skill  target=baca-pdf  confidence=A", text)
        self.assertNotIn("2026-11-05", text)
        self.assertIn("## Ringkasan", text)
        self.assertIn("catatan: 2", text)
        self.assertIn("keputusan: skill=1 | patch=0 | memory=1 | none=0", text)
        self.assertIn("keyakinan: A=1 | B=0 | C=1 | U=0", text)

    def test_out_with_empty_window_and_one_bound(self):
        self.write_three()
        target = os.path.join(self.tmp.name, "kosong.md")
        code, _ = self.run_window(
            "--from", "2025-01-01", "--to", "2025-12-31", "--out", target
        )
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("(2025-01-01 s.d. 2025-12-31)", text)
        self.assertIn("tidak ada catatan di rentang ini", text)
        self.assertIn("catatan: 0", text)
        self.assertIn("keputusan: skill=0 | patch=0 | memory=0 | none=0", text)
        self.assertIn("keyakinan: A=0 | B=0 | C=0 | U=0", text)

        satu = os.path.join(self.tmp.name, "sejak.md")
        code, _ = self.run_window("--from", "2026-12-05", "--out", satu)
        self.assertEqual(code, 0)
        with open(satu, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("(sejak 2026-12-05)", text)
        self.assertIn("- [3] 2026-12-10", text)
        self.assertIn("catatan: 1", text)

    def test_out_write_failure_returns_1(self):
        self.write_three()
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_window.main(
                ["--file", self.path, "--from", "2026-12-01", "--out", directory]
            )
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== Catatan ledger", out.getvalue())


class LedgerDedupeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B"):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": "", "verified": date,
        }

    def run_dedupe(self, *extra):
        return run_quiet(ledger_dedupe.main, ["--file", self.path] + list(extra))

    def run_dedupe_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_dedupe.main(["--file", self.path] + list(extra))
        return code, err.getvalue()

    # --- menemukan catatan kembar ---

    def test_reports_duplicates_with_kept_id_and_leaves_file(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, gap="membaca PDF", target="baca-pdf"),
            self.entry(3),
            self.entry(4, confidence="A"),
            self.entry(5),
        ])
        before = self.read_entries()
        code, out = self.run_dedupe()
        self.assertEqual(code, 0)
        self.assertIn("== Catatan kembar %s (2 kembar)" % self.path, out)
        self.assertLess(out.index("[3]"), out.index("[5]"))
        self.assertIn(
            "   [3] duplikat dari [1]  2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=pakai-sdk-x  confidence=B", out
        )
        self.assertIn("   [5] duplikat dari [1]  ", out)
        self.assertNotIn("[2] duplikat", out)
        self.assertNotIn("[4] duplikat", out)
        self.assertIn("   catatan: 5 | kembar: 2 | tersisa: 3", out)
        self.assertEqual(self.read_entries(), before)

    def test_different_field_is_not_a_duplicate(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, date="2026-12-06"),
            self.entry(3, confidence="C"),
            self.entry(4, target="skill-lain"),
            self.entry(5, decision="patch"),
        ])
        code, out = self.run_dedupe()
        self.assertEqual(code, 0)
        self.assertIn("== Catatan kembar %s (0 kembar)" % self.path, out)
        self.assertIn("   tidak ada catatan kembar", out)
        self.assertIn("   catatan: 5 | kembar: 0 | tersisa: 5", out)

    # --- --remove menulis ulang ledger ---

    def test_remove_keeps_first_entry_and_order(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, gap="membaca PDF", target="baca-pdf"),
            self.entry(3),
            self.entry(4, confidence="A"),
            self.entry(5),
        ])
        code, out = self.run_dedupe("--remove")
        self.assertEqual(code, 0)
        self.assertIn("   dihapus: 2 catatan", out)
        self.assertIn("   ditulis: %s" % self.path, out)
        ids = [item["id"] for item in self.read_entries()]
        self.assertEqual(ids, [1, 2, 4])
        kept = self.read_entries()
        self.assertEqual(kept[0]["gap"], "pakai SDK X")
        self.assertEqual(kept[1]["gap"], "membaca PDF")
        self.assertEqual(kept[2]["confidence"], "A")

    def test_remove_check_does_not_write(self):
        self.write_entries([self.entry(1), self.entry(2), self.entry(3)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_dedupe("--remove", "--check")
        self.assertEqual(code, 0)
        self.assertIn("   akan dihapus: 2 catatan", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_remove_without_duplicates_leaves_file_untouched(self):
        self.write_entries([self.entry(1), self.entry(2, gap="membaca PDF",
                                            target="baca-pdf")])
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_dedupe("--remove")
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada yang dihapus; berkas tidak disentuh", out)
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    # --- ketahanan dan kegagalan ---

    def test_missing_and_empty_ledger(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_dedupe.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_dedupe()
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2)) + "\n")
        code, out = self.run_dedupe()
        self.assertEqual(code, 0)
        self.assertIn("   [2] duplikat dari [1]", out)
        self.assertIn("   catatan: 2 | kembar: 1 | tersisa: 1", out)

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1), self.entry(2)])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_dedupe_err("--remove")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual([item["id"] for item in self.read_entries()], [1, 2])


class LedgerSearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        item = {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }
        return item

    def run_search(self, pattern, *extra):
        return run_quiet(
            ledger_search.main, [pattern, "--file", self.path] + list(extra)
        )

    def run_search_err(self, pattern):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_search.main([pattern, "--file", self.path])
        return code, err.getvalue()

    # --- mencari di gap, note, dan target ---

    def test_matches_in_gap_note_and_target_sorted(self):
        self.write_entries([
            self.entry(1, gap="membaca PDF hasil scan", target="baca-pdf",
                       date="2026-12-10", note="catatan PDF"),
            self.entry(2, gap="menulis CSV", target="tulis-csv",
                       date="2026-11-05", note=""),
            self.entry(3, gap="versi Python proyek", decision="memory",
                       target="env:python", date="2026-12-02", confidence="C",
                       note="cek ulang python"),
            self.entry(4, gap="endpoint berubah", decision="patch",
                       target="pakai-sdk-x", date="2026-12-01", confidence="A"),
        ])
        code, out = self.run_search("pdf")
        self.assertEqual(code, 0)
        self.assertIn("== Cari catatan ledger %s (pdf) (1 cocok)" % self.path, out)
        self.assertIn("[1] 2026-12-10  gap=membaca PDF hasil scan", out)
        self.assertNotIn("[2]", out)
        self.assertNotIn("[3]", out)
        self.assertNotIn("[4]", out)
        self.assertIn("   catatan: 4 | cocok: 1", out)

        code, out = self.run_search("python")
        self.assertEqual(code, 0)
        self.assertIn("(python) (1 cocok)", out)
        self.assertIn("[3] 2026-12-02", out)
        self.assertNotIn("[1]", out)

        code, out = self.run_search("pakai-sdk")
        self.assertEqual(code, 0)
        self.assertIn("(pakai-sdk) (1 cocok)", out)
        self.assertIn("[4] 2026-12-01", out)

    def test_pattern_is_regex_and_case_sensitive(self):
        self.write_entries([
            self.entry(1, gap="membaca PDF", target="baca-pdf"),
            self.entry(2, gap="membaca CSV", target="baca-csv",
                       date="2026-12-06"),
        ])
        code, out = self.run_search("PDF|CSV")
        self.assertEqual(code, 0)
        self.assertIn("(2 cocok)", out)
        self.assertLess(out.index("2026-12-05"), out.index("2026-12-06"))

        code, out = self.run_search("baca-(pdf|csv)")
        self.assertEqual(code, 0)
        self.assertIn("(2 cocok)", out)

        code, out = self.run_search("pdf")
        self.assertEqual(code, 0)
        self.assertIn("(1 cocok)", out)
        self.assertNotIn("membaca CSV", out)

    def test_entries_without_date_are_listed_last(self):
        self.write_entries([
            self.entry(1, gap="tanpa tanggal", date=""),
            self.entry(2, gap="bertanggal", date="2026-12-05"),
        ])
        code, out = self.run_search("tanggal")
        self.assertEqual(code, 0)
        self.assertIn("(2 cocok)", out)
        self.assertLess(out.index("bertanggal"), out.index("tanpa tanggal"))

    def test_no_matches_returns_0(self):
        self.write_entries([self.entry(1)])
        code, out = self.run_search("tidak-ada-kata-ini")
        self.assertEqual(code, 0)
        self.assertIn("(0 cocok)", out)
        self.assertIn("   tidak ada catatan yang cocok", out)
        self.assertIn("   catatan: 1 | cocok: 0", out)

    # --- masukan tidak sah dan ketahanan ---

    def test_invalid_or_empty_pattern_fails(self):
        self.write_entries([self.entry(1)])
        code, err = self.run_search_err("(")
        self.assertEqual(code, 2)
        self.assertIn("ERROR pola tidak sah", err)
        self.assertIn("(", err)

        code, err = self.run_search_err("")
        self.assertEqual(code, 2)
        self.assertIn("ERROR pola tidak boleh kosong", err)

    def test_missing_and_empty_ledger(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_search.main(["pakai", "--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_search("pakai")
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1, gap="bisa dicari")) + "\n")
            fh.write("bukan json\n")
        code, out = self.run_search("dicari")
        self.assertEqual(code, 0)
        self.assertIn("(1 cocok)", out)
        self.assertIn("   catatan: 1 | cocok: 1", out)

    def test_script_only_reads_ledger(self):
        self.write_entries([self.entry(1)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, _ = self.run_search("pakai")
        self.assertEqual(code, 0)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --out menulis laporan Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.write_entries([
            self.entry(1, gap="membaca PDF hasil scan", target="baca-pdf",
                       date="2026-12-10", note="catatan PDF"),
            self.entry(2, gap="menulis CSV", target="tulis-csv",
                       date="2026-11-05", note=""),
        ])
        code, plain = self.run_search("pdf")
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "cari.md")
        code, out = self.run_search("pdf", "--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Pencarian Ledger\n"))
        self.assertIn("Cari: pdf", text)
        self.assertIn("Ledger: %s" % self.path, text)
        self.assertIn("- [1] 2026-12-10  gap=membaca PDF hasil scan", text)
        self.assertIn("decision=skill  target=baca-pdf  confidence=B", text)
        self.assertNotIn("menulis CSV", text)
        self.assertIn("## Ringkasan", text)
        self.assertIn("catatan: 2 | cocok: 1", text)

    def test_out_with_no_matches(self):
        self.write_entries([self.entry(1)])
        target = os.path.join(self.tmp.name, "kosong.md")
        code, _ = self.run_search("tidak-ada-kata-ini", "--out", target)
        self.assertEqual(code, 0)
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Cari: tidak-ada-kata-ini", text)
        self.assertIn("tidak ada catatan yang cocok", text)
        self.assertIn("catatan: 1 | cocok: 0", text)

    def test_out_write_failure_returns_1(self):
        self.write_entries([self.entry(1)])
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_search.main(["pakai", "--file", self.path,
                                       "--out", directory])
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== Cari catatan ledger", out.getvalue())


class LedgerEditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_edit(self, *extra):
        return run_quiet(ledger_edit.main, list(extra) + ["--file", self.path])

    def run_edit_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_edit.main(list(extra) + ["--file", self.path])
        return code, err.getvalue()

    # --- mengubah field yang diberikan saja ---

    def test_edits_only_given_fields_and_keeps_other_rows(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, gap="lama sekali", confidence="C"),
            self.entry(3, gap="membaca PDF", target="baca-pdf",
                       date="2026-12-10"),
        ])
        before = self.read_entries()
        code, out = self.run_edit(
            "2", "--gap", "pakai SDK Y", "--confidence", "A",
            "--note", "dicek ulang",
        )
        self.assertEqual(code, 0)
        self.assertIn("== Sunting catatan [2] di %s" % self.path, out)
        self.assertIn("   gap: lama sekali -> pakai SDK Y", out)
        self.assertIn("   confidence: C -> A", out)
        self.assertIn("   note: - -> dicek ulang", out)
        self.assertIn("   id: 2 | field: 3", out)
        self.assertIn("   ditulis: %s" % self.path, out)

        after = self.read_entries()
        self.assertEqual([item["id"] for item in after], [1, 2, 3])
        self.assertEqual(after[0], before[0])
        self.assertEqual(after[2], before[2])
        self.assertEqual(after[1]["gap"], "pakai SDK Y")
        self.assertEqual(after[1]["confidence"], "A")
        self.assertEqual(after[1]["note"], "dicek ulang")
        self.assertEqual(after[1]["id"], 2)
        self.assertEqual(after[1]["decision"], "skill")
        self.assertEqual(after[1]["target"], "pakai-sdk-x")

    def test_changes_decision_and_target_together(self):
        self.write_entries([self.entry(1)])
        code, out = self.run_edit(
            "1", "--decision", "memory", "--target", "env:python",
            "--confidence", "C",
        )
        self.assertEqual(code, 0)
        self.assertIn("   decision: skill -> memory", out)
        self.assertIn("   target: pakai-sdk-x -> env:python", out)
        updated = self.read_entries()[0]
        self.assertEqual(updated["decision"], "memory")
        self.assertEqual(updated["target"], "env:python")
        self.assertEqual(updated["confidence"], "C")

    # --- rencana, tanpa perubahan, dan ketahanan ---

    def test_no_fields_leaves_file_untouched(self):
        self.write_entries([self.entry(1)])
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_edit("1")
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada perubahan; berkas tidak disentuh", out)
        self.assertIn("   id: 1 | field: 0", out)
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    def test_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(1)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_edit("1", "--gap", "baru", "--check")
        self.assertEqual(code, 0)
        self.assertIn("   gap: pakai SDK X -> baru", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_unknown_id_and_decision_without_target(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, decision="none", target=""),
        ])
        code, err = self.run_edit_err("99", "--gap", "baru")
        self.assertEqual(code, 2)
        self.assertIn("ERROR id 99 tidak ditemukan", err)
        self.assertIn(self.path, err)

        code, err = self.run_edit_err("2", "--decision", "skill")
        self.assertEqual(code, 2)
        self.assertIn("ERROR keputusan 'skill' butuh --target", err)

        code, err = self.run_edit_err("1", "--target", "")
        self.assertEqual(code, 2)
        self.assertIn("ERROR keputusan 'skill' butuh --target", err)

        code, out = self.run_edit("2", "--decision", "skill", "--target", "x")
        self.assertEqual(code, 0)
        self.assertEqual(self.read_entries()[1]["target"], "x")

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_edit.main(["1", "--gap", "baru", "--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1)])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_edit_err("1", "--gap", "baru")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual(self.read_entries()[0]["gap"], "pakai SDK X")


class LedgerDeleteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_delete(self, *extra):
        return run_quiet(ledger_delete.main, list(extra) + ["--file", self.path])

    def run_delete_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_delete.main(list(extra) + ["--file", self.path])
        return code, err.getvalue()

    # --- menghapus baris itu saja ---

    def test_deletes_only_that_entry_and_keeps_order(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, gap="membaca PDF", target="baca-pdf",
                       date="2026-12-10"),
            self.entry(3, gap="versi Python proyek", decision="memory",
                       target="env:python", confidence="C"),
        ])
        before = self.read_entries()
        code, out = self.run_delete("2")
        self.assertEqual(code, 0)
        self.assertIn("== Hapus catatan [2] di %s" % self.path, out)
        self.assertIn("   [2] 2026-12-10  gap=membaca PDF", out)
        self.assertIn("   catatan: 3 | tersisa: 2", out)
        self.assertIn("   ditulis: %s" % self.path, out)

        after = self.read_entries()
        self.assertEqual([item["id"] for item in after], [1, 3])
        self.assertEqual(after, [before[0], before[2]])

    def test_deletes_first_and_last_entry(self):
        self.write_entries([self.entry(1), self.entry(2), self.entry(3)])
        code, out = self.run_delete("1")
        self.assertEqual(code, 0)
        self.assertEqual([item["id"] for item in self.read_entries()], [2, 3])

        code, out = self.run_delete("3")
        self.assertEqual(code, 0)
        self.assertEqual([item["id"] for item in self.read_entries()], [2])

    # --- rencana dan masukan tidak sah ---

    def test_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(1), self.entry(2)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_delete("2", "--check")
        self.assertEqual(code, 0)
        self.assertIn("== Hapus catatan [2] di %s" % self.path, out)
        self.assertIn("   catatan: 2 | tersisa: 1", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertNotIn("   ditulis:", out.replace("   akan ditulis:", ""))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_unknown_id_fails(self):
        self.write_entries([self.entry(1)])
        code, err = self.run_delete_err("99")
        self.assertEqual(code, 2)
        self.assertIn("ERROR id 99 tidak ditemukan", err)
        self.assertIn(self.path, err)
        self.assertEqual([item["id"] for item in self.read_entries()], [1])

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_delete.main(["1", "--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1), self.entry(2)])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_delete_err("2")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual([item["id"] for item in self.read_entries()], [1, 2])


class LedgerExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_export(self, *extra):
        return run_quiet(ledger_export.main, ["--file", self.path] + list(extra))

    def run_export_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_export.main(["--file", self.path] + list(extra))
        return code, err.getvalue()

    # --- halaman Markdown bertabel ---

    def test_exports_table_to_stdout(self):
        self.write_entries([
            self.entry(1, gap="pakai SDK X", note="cek ulang"),
            self.entry(2, gap="membaca PDF", target="baca-pdf",
                       decision="patch", date="2026-12-10", confidence="A",
                       note=""),
            self.entry(3, gap="endpoint | cepat", decision="none", target="",
                       date="2026-12-11", confidence="U"),
        ])
        code, out = self.run_export()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("# Ekspor Ledger\n"))
        self.assertIn("Ledger: %s (3 catatan)" % self.path, out)
        self.assertIn(
            "| id | tanggal | keputusan | target | keyakinan | celah | catatan |", out
        )
        self.assertIn("|---|---|---|---|---|---|---|", out)
        self.assertIn(
            "| 1 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | cek ulang |",
            out,
        )
        self.assertIn(
            "| 2 | 2026-12-10 | patch | baca-pdf | A | membaca PDF | - |", out
        )
        self.assertIn(
            "| 3 | 2026-12-11 | none | - | U | endpoint \\| cepat | - |", out
        )
        self.assertEqual(len(out.strip().split("\n")), 9)

    def test_empty_note_and_multiline_gap_stay_in_one_cell(self):
        self.write_entries([
            self.entry(1, gap="pakai\nSDK   X", note="baris\nkedua"),
        ])
        code, out = self.run_export()
        self.assertEqual(code, 0)
        self.assertIn(
            "| 1 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | baris kedua |",
            out,
        )

    # --- --out menulis berkas ---

    def test_out_writes_file_and_mentions_destination(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, gap="membaca PDF", target="baca-pdf"),
        ])
        code, plain = self.run_export()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "ekspor", "dalam", "ledger.md")
        code, out = self.run_export("--out", target)
        self.assertEqual(code, 0)
        self.assertIn("Ekspor ledger: 2 catatan", out)
        self.assertIn("   berkas: %s" % target, out)
        self.assertIn(
            "   direktori: %s" % os.path.dirname(target), out
        )
        with open(target, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), plain)

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1)])
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        code, err = self.run_export_err("--out", directory)
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)

    # --- ketahanan dan masukan tidak sah ---

    def test_missing_and_empty_ledger(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_export.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_export()
        self.assertEqual(code, 0)
        self.assertIn("Belum ada catatan", out)

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, gap="membaca PDF",
                                            target="baca-pdf")) + "\n")
        code, err = self.run_export_err()
        self.assertEqual(code, 0)
        self.assertIn("WARNING", err)
        code, out = self.run_export()
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (2 catatan)" % self.path, out)

    # --- --from dan --to membatasi tabel ---

    def write_range_entries(self):
        self.write_entries([
            self.entry(1, gap="pakai SDK X", date="2026-11-05"),
            self.entry(2, gap="membaca PDF", target="baca-pdf",
                       date="2026-12-02"),
            self.entry(3, gap="endpoint berubah", decision="patch",
                       date="2026-12-10", confidence="A"),
            self.entry(4, gap="tanpa tanggal", decision="none", target="",
                       date=""),
        ])
        with open(self.path, encoding="utf-8") as fh:
            entries = [json.loads(line) for line in fh if line.strip()]
        entries[3]["verified"] = ""
        self.write_entries(entries)

    def test_range_filters_entries_inclusive(self):
        self.write_range_entries()
        code, out = self.run_export("--from", "2026-12-01",
                                    "--to", "2026-12-31")
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (2 catatan)" % self.path, out)
        self.assertIn("| 2 | 2026-12-02 |", out)
        self.assertIn("| 3 | 2026-12-10 |", out)
        self.assertNotIn("| 1 |", out)
        self.assertNotIn("| 4 |", out)

        code, out = self.run_export("--from", "2026-12-02",
                                    "--to", "2026-12-10")
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (2 catatan)" % self.path, out)
        self.assertIn("| 2 | 2026-12-02 |", out)
        self.assertIn("| 3 | 2026-12-10 |", out)

    def test_only_one_bound_or_no_bounds(self):
        self.write_range_entries()
        code, out = self.run_export("--from", "2026-12-05")
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (1 catatan)" % self.path, out)
        self.assertIn("| 3 | 2026-12-10 |", out)
        self.assertNotIn("| 2 |", out)

        code, out = self.run_export("--to", "2026-11-30")
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (1 catatan)" % self.path, out)
        self.assertIn("| 1 | 2026-11-05 |", out)
        self.assertNotIn("| 3 |", out)

        code, out = self.run_export()
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (4 catatan)" % self.path, out)
        self.assertIn("| 4 |", out)

    def test_invalid_reversed_bounds_fail(self):
        self.write_range_entries()
        for flag, value in (("--from", "12-2026"), ("--to", "2026-13-01"),
                            ("--from", "2026/12/01")):
            code, err = self.run_export_err(flag, value)
            self.assertEqual(code, 2, value)
            self.assertIn("ERROR tanggal %s tidak sah" % flag, err)
            self.assertIn(value, err)
            self.assertIn("YYYY-MM-DD", err)

        code, err = self.run_export_err("--from", "2026-12-31",
                                        "--to", "2026-12-01")
        self.assertEqual(code, 2)
        self.assertIn("ERROR batas terbalik", err)
        self.assertIn("2026-12-31", err)
        self.assertIn("2026-12-01", err)

    def test_range_without_matches_with_out(self):
        self.write_range_entries()
        target = os.path.join(self.tmp.name, "kosong.md")
        code, out = self.run_export("--from", "2025-01-01",
                                    "--to", "2025-12-31", "--out", target)
        self.assertEqual(code, 0)
        self.assertIn("Ekspor ledger: 0 catatan", out)
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Ledger: %s (0 catatan)" % self.path, text)
        self.assertIn(
            "| id | tanggal | keputusan | target | keyakinan | celah | catatan |",
            text,
        )
        self.assertNotIn("| 1 |", text)
        self.assertEqual(len(text.strip().split("\n")), 6)


class LedgerLintTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_lint(self, *extra):
        return run_quiet(ledger_lint.main, ["--file", self.path] + list(extra))

    def run_lint_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_lint.main(["--file", self.path] + list(extra))
        return code, err.getvalue()

    # --- temuan per catatan urut id ---

    def test_reports_findings_sorted_by_id(self):
        self.write_entries([
            self.entry(5, gap=""),
            self.entry(2, target=""),
            self.entry(3, confidence="Z"),
            self.entry(1),
            self.entry(1, gap="pakai SDK Y"),
            self.entry(4, date="12/05/2026"),
        ])
        code, out = self.run_lint()
        self.assertEqual(code, 0)
        self.assertIn("== Periksa ledger %s (6 catatan)" % self.path, out)
        self.assertLess(out.index("[1] id ganda"), out.index("[2] target kosong"))
        self.assertLess(out.index("[2] target kosong"), out.index("[3] confidence"))
        self.assertLess(out.index("[3] confidence"), out.index("[4] tanggal"))
        self.assertLess(out.index("[4] tanggal"), out.index("[5] gap kosong"))

        self.assertIn("   [1] id ganda (dengan [1])", out)
        self.assertIn("   [2] target kosong untuk decision skill", out)
        self.assertIn("   [3] confidence tidak sah: Z", out)
        self.assertIn("   [4] tanggal tidak sah: 12/05/2026", out)
        self.assertIn("   [5] gap kosong", out)
        self.assertIn("   catatan: 6 | temuan: 5", out)

    def test_invalid_decision_and_date_and_missing_fields(self):
        self.write_entries([
            self.entry(1, decision="hapus", target=""),
            self.entry(2, decision="", confidence=""),
            self.entry(3, date="2026-13-01"),
            self.entry(4, date=""),
            self.entry(5, decision="none", target="", gap="catatan",
                       confidence="C"),
        ])
        code, out = self.run_lint()
        self.assertEqual(code, 0)
        self.assertIn("   [1] decision tidak sah: hapus", out)
        self.assertNotIn("[1] target kosong", out)
        self.assertIn("   [2] decision kosong", out)
        self.assertIn("   [2] confidence kosong", out)
        self.assertIn("   [3] tanggal tidak sah: 2026-13-01", out)
        self.assertNotIn("[4]", out)
        self.assertNotIn("[5]", out)
        self.assertIn("   catatan: 5 | temuan: 4", out)

    def test_valid_ledger_has_no_findings(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, decision="memory", target="env:python",
                       confidence="C"),
            self.entry(3, decision="none", target="", confidence="U",
                       date=""),
        ])
        code, out = self.run_lint()
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada temuan", out)
        self.assertIn("   catatan: 3 | temuan: 0", out)

    # --- ketahanan dan masukan tidak sah ---

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_lint.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

    def test_corrupt_line_is_skipped_and_empty_ledger(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, gap="")) + "\n")
        code, err = self.run_lint_err()
        self.assertEqual(code, 0)
        self.assertIn("WARNING", err)

        code, out = self.run_lint()
        self.assertEqual(code, 0)
        self.assertIn("   [2] gap kosong", out)
        self.assertIn("   catatan: 2 | temuan: 1", out)

        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_lint()
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada temuan", out)
        self.assertIn("   catatan: 0 | temuan: 0", out)

    def test_script_only_reads_ledger(self):
        self.write_entries([self.entry(1), self.entry(2, gap="")])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, _ = self.run_lint()
        self.assertEqual(code, 0)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --out menulis laporan Markdown ---

    def test_out_writes_markdown_and_keeps_stdout(self):
        self.write_entries([
            self.entry(1, gap=""),
            self.entry(1, gap="pakai SDK Y"),
            self.entry(2, target=""),
            self.entry(3, confidence="Z"),
            self.entry(4),
        ])
        code, plain = self.run_lint()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "temuan.md")
        code, out = self.run_lint("--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(out, plain)

        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Periksa Ledger\n"))
        self.assertIn(
            "Ledger: %s (5 catatan, 4 temuan)" % self.path, text
        )
        self.assertIn("- [1] gap kosong", text)
        self.assertIn("- [1] id ganda (dengan [1])", text)
        self.assertIn("- [2] target kosong untuk decision skill", text)
        self.assertIn("- [3] confidence tidak sah: Z", text)
        self.assertNotIn("- [4]", text)
        self.assertIn("## Ringkasan", text)
        self.assertIn("catatan: 5 | temuan: 4", text)

    def test_out_with_no_findings(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, decision="memory", target="env:python",
                       confidence="C"),
            self.entry(3, decision="none", target="", confidence="U",
                       date=""),
        ])
        target = os.path.join(self.tmp.name, "bersih.md")
        code, _ = self.run_lint("--out", target)
        self.assertEqual(code, 0)
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Ledger: %s (3 catatan, 0 temuan)" % self.path, text)
        self.assertIn("tidak ada temuan", text)
        self.assertNotIn("- [1]", text)
        self.assertIn("catatan: 3 | temuan: 0", text)

    def test_out_write_failure_returns_1(self):
        self.write_entries([self.entry(1, gap="")])
        directory = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(directory)
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_lint.main(["--file", self.path, "--out", directory])
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err.getvalue())
        self.assertIn("== Periksa ledger", out.getvalue())


class LedgerRepairTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_repair(self, *extra):
        return run_quiet(ledger_repair.main, ["--file", self.path] + list(extra))

    def run_repair_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_repair.main(["--file", self.path] + list(extra))
        return code, err.getvalue()

    # --- laporan rencana tanpa --fix ---

    def test_reports_plan_without_fix(self):
        self.write_entries([
            self.entry(1, gap="pakai  SDK  X", note="catatan   lama"),
            self.entry(2, target="", decision="skill"),
            self.entry(3, decision="", confidence="", target=""),
            self.entry(4, date="12/05/2026"),
            self.entry(5, confidence="Z"),
            self.entry(6, target="pakai   sdk", decision="skill"),
        ])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_repair()
        self.assertEqual(code, 0)
        self.assertIn("== Perbaiki ledger %s (6 catatan)" % self.path, out)
        self.assertIn("   [1] gap: pakai  SDK  X -> pakai SDK X", out)
        self.assertIn("   [1] note: catatan   lama -> catatan lama", out)
        self.assertIn(
            "   [2] decision: skill -> none (target kosong)", out
        )
        self.assertIn("   [3] confidence: - -> U", out)
        self.assertIn("   [3] decision: - -> none", out)
        self.assertIn("   [4] tanggal: 12/05/2026 -> -", out)
        self.assertIn("   [6] target: pakai   sdk -> pakai sdk", out)
        self.assertNotIn("[5]", out)
        self.assertIn("catatan: 6 | diubah: 5 | perubahan: 7", out)
        self.assertNotIn("akan ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --fix menulis ledger yang dirapikan ---

    def test_fix_writes_repaired_entries(self):
        self.write_entries([
            self.entry(1, gap="pakai  SDK", target="pakai   sdk",
                       decision="skill", note="cek   ulang", confidence="",
                       date="12/05/2026"),
            self.entry(2, target="", decision="patch"),
            self.entry(3, decision="", confidence="", target=""),
            self.entry(4, date="2026-13-01"),
        ])
        code, out = self.run_repair("--fix")
        self.assertEqual(code, 0)
        self.assertIn("== Perbaiki ledger %s (4 catatan)" % self.path, out)
        self.assertIn("   ditulis: %s" % self.path, out)
        self.assertIn("catatan: 4 | diubah: 4 | perubahan: 9", out)
        self.assertNotIn("--check", out)

        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 2, 3, 4])
        first = entries[0]
        self.assertEqual(first["gap"], "pakai SDK")
        self.assertEqual(first["target"], "pakai sdk")
        self.assertEqual(first["note"], "cek ulang")
        self.assertEqual(first["confidence"], "U")
        self.assertEqual(first["date"], "")
        self.assertEqual(first["decision"], "skill")
        self.assertEqual(entries[1]["decision"], "none")
        self.assertEqual(entries[1]["target"], "")
        self.assertEqual(entries[2]["decision"], "none")
        self.assertEqual(entries[2]["confidence"], "U")
        self.assertEqual(entries[3]["date"], "")
        self.assertEqual(entries[3]["decision"], "skill")

    def test_duplicate_ids_get_new_ids_at_end(self):
        self.write_entries([
            self.entry(1),
            self.entry(1, gap="pakai SDK Y"),
            self.entry(1, gap="pakai SDK Z"),
            self.entry(2),
            self.entry(5, gap="pakai SDK W"),
            self.entry(5, gap="pakai SDK V"),
        ])
        code, out = self.run_repair("--fix")
        self.assertEqual(code, 0)
        self.assertIn("   [1] id: 1 -> 6 (id ganda)", out)
        self.assertIn("   [1] id: 1 -> 7 (id ganda)", out)
        self.assertIn("   [5] id: 5 -> 8 (id ganda)", out)
        self.assertIn("catatan: 6 | diubah: 3 | perubahan: 3", out)
        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 6, 7, 2, 5, 8])
        self.assertEqual(entries[0]["gap"], "pakai SDK X")
        self.assertEqual(entries[1]["gap"], "pakai SDK Y")
        self.assertEqual(entries[2]["gap"], "pakai SDK Z")
        self.assertEqual(entries[5]["gap"], "pakai SDK V")

    # --- --fix --check dan ketahanan ---

    def test_fix_with_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(1, gap="pakai  SDK")])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_repair("--fix", "--check")
        self.assertEqual(code, 0)
        self.assertIn("   [1] gap: pakai  SDK -> pakai SDK", out)
        self.assertIn("catatan: 1 | diubah: 1 | perubahan: 1", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_unknown_values_and_corrupt_line_are_left_alone(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(
                1, decision="hapus", target="", confidence="Z"
            )) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, gap="")) + "\n")
        code, err = self.run_repair_err("--fix")
        self.assertEqual(code, 0)
        self.assertIn("WARNING", err)
        code, out = self.run_repair("--fix")
        self.assertEqual(code, 0)
        self.assertIn("== Perbaiki ledger %s (2 catatan)" % self.path, out)
        self.assertIn("   tidak ada yang perlu diperbaiki", out)
        self.assertIn("catatan: 2 | diubah: 0 | perubahan: 0", out)
        self.assertIn(
            "   tidak ada yang diperbaiki; berkas tidak disentuh", out
        )
        entries = []
        with open(self.path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line == "bukan json":
                    continue
                entries.append(json.loads(line))
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["decision"], "hapus")
        self.assertEqual(entries[0]["confidence"], "Z")
        self.assertEqual(entries[1]["gap"], "")

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_repair.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1, gap="pakai  SDK")])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_repair_err("--fix")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1])
        self.assertEqual(entries[0]["gap"], "pakai  SDK")


class LedgerMergeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path_a = os.path.join(self.tmp.name, "a.jsonl")
        self.path_b = os.path.join(self.tmp.name, "b.jsonl")
        self.out = os.path.join(self.tmp.name, "gabung", "hasil.jsonl")

    def write_entries(self, path, entries):
        with open(path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self, path):
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_merge(self, *extra):
        return run_quiet(
            ledger_merge.main,
            [self.path_a, self.path_b, "--out", self.out] + list(extra),
        )

    def run_merge_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_merge.main(
                [self.path_a, self.path_b, "--out", self.out] + list(extra)
            )
        return code, err.getvalue()

    # --- menggabungkan dengan id berikutnya ---

    def test_merges_with_next_ids_skips_duplicates_and_reports_conflicts(self):
        self.write_entries(self.path_a, [
            self.entry(1),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        self.write_entries(self.path_b, [
            self.entry(1, gap="belajar hal baru", target="baca-pdf"),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
            self.entry(7, gap="pakai SDK Z", target="pakai-sdk-z"),
        ])
        with open(self.path_a, encoding="utf-8") as fh:
            before_a = fh.read()
        with open(self.path_b, encoding="utf-8") as fh:
            before_b = fh.read()

        code, out = self.run_merge()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Gabung ledger %s dari %s dan %s (2 + 3 catatan)"
            % (self.out, self.path_a, self.path_b),
            out,
        )
        self.assertIn(
            "   bentrok: [1] -> [3] 2026-12-05  gap=belajar hal baru  "
            "decision=skill  target=baca-pdf  confidence=B",
            out,
        )
        self.assertIn("   lewati: [2] kembar dengan [2]", out)
        self.assertIn(
            "   tambah: [4] 2026-12-05  gap=pakai SDK Z  "
            "decision=skill  target=pakai-sdk-z  confidence=B",
            out,
        )
        self.assertIn(
            "catatan: 2 + 3 | ditambahkan: 2 | bentrok: 1 | "
            "dilewati: 1 | hasil: 4",
            out,
        )
        self.assertIn("   ditulis: %s" % self.out, out)

        entries = self.read_entries(self.out)
        self.assertEqual([item["id"] for item in entries], [1, 2, 3, 4])
        self.assertEqual(entries[1]["gap"], "pakai SDK Y")
        self.assertEqual(entries[2]["gap"], "belajar hal baru")
        self.assertEqual(entries[2]["target"], "baca-pdf")
        self.assertEqual(entries[3]["gap"], "pakai SDK Z")
        with open(self.path_a, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_a)
        with open(self.path_b, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before_b)

    def test_duplicates_within_second_ledger_and_missing_id(self):
        self.write_entries(self.path_a, [self.entry(1)])
        self.write_entries(self.path_b, [
            self.entry(5, gap="pakai SDK Y", target="pakai-sdk-y"),
            self.entry(6, gap="pakai SDK Y", target="pakai-sdk-y"),
            self.entry("", gap="pakai SDK Z", target="pakai-sdk-z"),
        ])
        code, out = self.run_merge()
        self.assertEqual(code, 0)
        self.assertIn(
            "   tambah: [2] 2026-12-05  gap=pakai SDK Y  "
            "decision=skill  target=pakai-sdk-y  confidence=B",
            out,
        )
        self.assertIn("   lewati: [6] kembar dengan [2]", out)
        self.assertIn(
            "   tambah: [3] 2026-12-05  gap=pakai SDK Z  "
            "decision=skill  target=pakai-sdk-z  confidence=B",
            out,
        )
        self.assertIn(
            "catatan: 1 + 3 | ditambahkan: 2 | bentrok: 0 | "
            "dilewati: 1 | hasil: 3",
            out,
        )
        entries = self.read_entries(self.out)
        self.assertEqual([item["id"] for item in entries], [1, 2, 3])

    # --- --check, --force, dan ketahanan ---

    def test_check_reports_plan_without_writing(self):
        self.write_entries(self.path_a, [self.entry(1)])
        self.write_entries(self.path_b, [
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        code, out = self.run_merge("--check")
        self.assertEqual(code, 0)
        self.assertIn(
            "   tambah: [2] 2026-12-05  gap=pakai SDK Y  "
            "decision=skill  target=pakai-sdk-y  confidence=B",
            out,
        )
        self.assertIn(
            "catatan: 1 + 1 | ditambahkan: 1 | bentrok: 0 | "
            "dilewati: 0 | hasil: 2",
            out,
        )
        self.assertIn("   akan ditulis: %s" % self.out, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertFalse(os.path.exists(self.out))

    def test_refuses_existing_destination_without_force(self):
        self.write_entries(self.path_a, [self.entry(1)])
        self.write_entries(self.path_b, [
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        os.makedirs(os.path.dirname(self.out), exist_ok=True)
        self.write_entries(
            self.out, [self.entry(9, gap="pakai SDK lama", target="pakai-sdk-lama")]
        )
        code, err = self.run_merge_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tujuan sudah ada", err)
        self.assertIn(self.out, err)
        self.assertIn("--force", err)
        entries = self.read_entries(self.out)
        self.assertEqual([item["id"] for item in entries], [9])

    def test_force_overwrites_existing_destination(self):
        self.write_entries(self.path_a, [self.entry(1)])
        self.write_entries(self.path_b, [
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        os.makedirs(os.path.dirname(self.out), exist_ok=True)
        self.write_entries(
            self.out, [self.entry(9, gap="pakai SDK lama", target="pakai-sdk-lama")]
        )
        code, out = self.run_merge("--force")
        self.assertEqual(code, 0)
        self.assertIn("   ditulis: %s" % self.out, out)
        entries = self.read_entries(self.out)
        self.assertEqual([item["id"] for item in entries], [1, 2])
        self.assertEqual(entries[1]["gap"], "pakai SDK Y")

    def test_missing_ledgers_fail(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        self.write_entries(self.path_b, [self.entry(1)])
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_merge.main([missing, self.path_b, "--out", self.out])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        self.write_entries(self.path_a, [self.entry(1)])
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_merge.main([self.path_a, missing, "--out", self.out])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertFalse(os.path.exists(self.out))

    def test_write_failure_returns_1(self):
        self.write_entries(self.path_a, [self.entry(1)])
        self.write_entries(self.path_b, [
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        os.makedirs(os.path.dirname(self.out), exist_ok=True)
        os.makedirs(self.out + ".tmp")
        code, err = self.run_merge_err()
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)


class LedgerBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.backup_dir = os.path.join(self.tmp.name, "cadangan", "dalam")

    def write_entries(self, path, entries):
        with open(path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self, path):
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_backup(self, *extra):
        return run_quiet(
            ledger_backup.main,
            ["--file", self.path, "--out-dir", self.backup_dir] + list(extra),
        )

    def run_backup_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_backup.main(
                ["--file", self.path, "--out-dir", self.backup_dir]
                + list(extra)
            )
        return code, err.getvalue()

    # --- menyalin ledger ke berkas cadangan bertanggal ---

    def test_backup_copies_ledger_into_dated_file(self):
        self.write_entries(self.path, [self.entry(1), self.entry(2)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_backup()
        self.assertEqual(code, 0)
        self.assertIn("== Cadangkan ledger %s (2 catatan)" % self.path, out)
        self.assertTrue(os.path.isdir(self.backup_dir))
        names = os.listdir(self.backup_dir)
        self.assertEqual(len(names), 1)
        self.assertRegex(names[0], r"^ledger-\d{8}-\d{6}\.jsonl$")
        copied = os.path.join(self.backup_dir, names[0])
        self.assertIn("   cadangan: %s" % copied, out)
        with open(copied, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        self.assertEqual(
            [item["id"] for item in self.read_entries(copied)], [1, 2]
        )

    def test_backup_keeps_raw_bytes_and_counts_valid_entries(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(
                json.dumps(self.entry(2, gap="pakai SDK Y",
                                      target="pakai-sdk-y")) + "\n"
            )
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_backup()
        self.assertEqual(code, 0)
        self.assertIn("(2 catatan)", out)
        names = os.listdir(self.backup_dir)
        self.assertEqual(len(names), 1)
        with open(os.path.join(self.backup_dir, names[0]),
                  encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --list menampilkan cadangan urut waktu ---

    def test_list_shows_backups_sorted_by_time_with_counts(self):
        os.makedirs(self.backup_dir)
        older = os.path.join(self.backup_dir, "ledger-20261218-090000.jsonl")
        newer = os.path.join(self.backup_dir, "ledger-20261219-101500.jsonl")
        self.write_entries(older, [self.entry(1)])
        self.write_entries(newer, [self.entry(1), self.entry(2), self.entry(3)])
        with open(os.path.join(self.backup_dir, "catatan.txt"), "w",
                  encoding="utf-8") as fh:
            fh.write("bukan cadangan\n")
        os.makedirs(os.path.join(self.backup_dir, "ledger-20261220-111111.jsonl"))

        code, out = self.run_backup("--list")
        self.assertEqual(code, 0)
        self.assertIn(
            "== Daftar cadangan %s (2 berkas)" % self.backup_dir, out
        )
        self.assertIn(
            "   2026-12-18 09:00:00  ledger-20261218-090000.jsonl  1 catatan",
            out,
        )
        self.assertIn(
            "   2026-12-19 10:15:00  ledger-20261219-101500.jsonl  3 catatan",
            out,
        )
        self.assertLess(
            out.index("2026-12-18 09:00:00"),
            out.index("2026-12-19 10:15:00"),
        )
        self.assertNotIn("catatan.txt", out)
        self.assertNotIn("20261220", out)
        self.assertIn("   berkas: 2 | catatan: 4", out)

    def test_list_with_empty_dir(self):
        os.makedirs(self.backup_dir)
        code, out = self.run_backup("--list")
        self.assertEqual(code, 0)
        self.assertIn(
            "== Daftar cadangan %s (0 berkas)" % self.backup_dir, out
        )
        self.assertIn("   tidak ada berkas cadangan di sini", out)
        self.assertNotIn("== Ringkasan", out)

    def test_list_missing_or_not_directory_fails(self):
        code, err = self.run_backup_err("--list")
        self.assertEqual(code, 2)
        self.assertIn("ERROR direktori cadangan tidak ada", err)
        self.assertIn(self.backup_dir, err)

        os.makedirs(os.path.dirname(self.backup_dir), exist_ok=True)
        with open(self.backup_dir, "w", encoding="utf-8") as fh:
            fh.write("x")
        code, err = self.run_backup_err("--list")
        self.assertEqual(code, 2)
        self.assertIn("ERROR bukan direktori", err)

    # --- masukan tidak sah dan gagal menulis ---

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_backup.main(
                ["--file", missing, "--out-dir", self.backup_dir]
            )
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())
        self.assertFalse(os.path.exists(self.backup_dir))

    def test_write_failure_returns_1(self):
        self.write_entries(self.path, [self.entry(1)])
        os.makedirs(os.path.dirname(self.backup_dir), exist_ok=True)
        with open(self.backup_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        code, err = self.run_backup_err()
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)


class LedgerDoctorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_doctor(self, *extra):
        return run_quiet(
            ledger_doctor.main, ["--file", self.path] + list(extra)
        )

    def run_doctor_all(self, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_doctor.main(["--file", self.path] + list(extra))
        return code, out.getvalue(), err.getvalue()

    def mixed_entries(self):
        return [
            self.entry(1, gap="pakai  SDK"),
            self.entry(2, target="", decision="skill"),
            self.entry(3, gap=""),
            self.entry(4, confidence="Z"),
            self.entry(1, gap="pakai SDK Y", target="pakai-sdk-y"),
        ]

    # --- laporan temuan dan rencana tanpa menulis ---

    def test_reports_findings_and_plans_without_writing(self):
        self.write_entries(self.mixed_entries())
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_doctor()
        self.assertEqual(code, 1)
        self.assertIn("== Dokter ledger %s (5 catatan)" % self.path, out)
        self.assertIn("   [1] rencana: gap: pakai  SDK -> pakai SDK", out)
        self.assertIn("   [1] id ganda (dengan [1])", out)
        self.assertIn("   [1] rencana: id: 1 -> 5 (id ganda)", out)
        self.assertIn(
            "   [2] target kosong untuk decision skill", out
        )
        self.assertIn(
            "   [2] rencana: decision: skill -> none (target kosong)", out
        )
        self.assertIn("   [3] gap kosong", out)
        self.assertIn("   [4] confidence tidak sah: Z", out)
        self.assertIn(
            "   catatan: 5 | temuan: 4 | rencana: 3", out
        )
        self.assertNotIn("Periksa ulang", out)
        self.assertNotIn("ditulis:", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- --fix menerapkan rencana lalu memeriksa ulang ---

    def test_fix_applies_plans_and_reports_remaining(self):
        self.write_entries(self.mixed_entries())
        code, out = self.run_doctor("--fix")
        self.assertEqual(code, 1)
        self.assertIn("   [1] rencana: id: 1 -> 5 (id ganda)", out)
        self.assertIn("   ditulis: %s" % self.path, out)
        self.assertIn(
            "== Periksa ulang ledger %s (5 catatan)" % self.path, out
        )
        self.assertIn("   [3] gap kosong", out)
        self.assertIn("   [4] confidence tidak sah: Z", out)
        self.assertNotIn("   [1] id ganda", out.split("Periksa ulang")[1])
        self.assertIn(
            "   catatan: 5 | temuan: 4 | rencana: 3 | tersisa: 2", out
        )

        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 2, 3, 4, 5])
        self.assertEqual(entries[0]["gap"], "pakai SDK")
        self.assertEqual(entries[1]["decision"], "none")
        self.assertEqual(entries[1]["target"], "")
        self.assertEqual(entries[2]["gap"], "")
        self.assertEqual(entries[3]["confidence"], "Z")
        self.assertEqual(entries[4]["gap"], "pakai SDK Y")

    def test_fix_clean_ledger_returns_0(self):
        self.write_entries([
            self.entry(1, gap="pakai  SDK"),
            self.entry(2, target="", decision="skill"),
        ])
        code, out = self.run_doctor("--fix")
        self.assertEqual(code, 0)
        self.assertIn("   ditulis: %s" % self.path, out)
        self.assertIn("   tidak ada temuan tersisa", out)
        self.assertIn(
            "   catatan: 2 | temuan: 1 | rencana: 2 | tersisa: 0", out
        )
        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 2])
        self.assertEqual(entries[0]["gap"], "pakai SDK")
        self.assertEqual(entries[1]["decision"], "none")
        self.assertEqual(entries[1]["target"], "")

    def test_fix_no_plans_leaves_ledger_untouched(self):
        self.write_entries([
            self.entry(1),
            self.entry(2, decision="memory", target="env:python",
                       confidence="C"),
        ])
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_doctor("--fix")
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada temuan atau rencana perbaikan", out)
        self.assertIn("   tidak ada temuan tersisa", out)
        self.assertIn(
            "   tidak ada perbaikan yang perlu ditulis; berkas tidak disentuh",
            out,
        )
        self.assertIn(
            "   catatan: 2 | temuan: 0 | rencana: 0 | tersisa: 0", out
        )
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    # --- masukan tidak sah, baris rusak, dan gagal menulis ---

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_doctor.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

    def test_corrupt_line_is_skipped(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, gap="")) + "\n")
        code, out, err = self.run_doctor_all()
        self.assertEqual(code, 1)
        self.assertIn("WARNING", err)
        self.assertIn("== Dokter ledger %s (2 catatan)" % self.path, out)
        self.assertIn("   [2] gap kosong", out)
        self.assertIn("   catatan: 2 | temuan: 1 | rencana: 0", out)

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1, gap="pakai  SDK")])
        os.makedirs(self.path + ".tmp")
        code, _out, err = self.run_doctor_all("--fix")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        entries = self.read_entries()
        self.assertEqual(entries[0]["gap"], "pakai  SDK")


class LedgerReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_report(self, *extra):
        return run_quiet(
            ledger_report.main, ["--file", self.path] + list(extra)
        )

    def run_report_all(self, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_report.main(["--file", self.path] + list(extra))
        return code, out.getvalue(), err.getvalue()

    # --- laporan lengkap ke stdout ---

    def test_report_to_stdout_has_all_sections(self):
        self.write_entries([
            self.entry(1, gap="pakai  SDK", date="2026-12-05"),
            self.entry(2, target="", decision="skill", date="2026-12-10"),
            self.entry(3, gap="", date="2026-11-05"),
            self.entry(4, confidence="Z", date="2026-12-05"),
        ])
        code, out = self.run_report()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("# Laporan Belajar Ledger\n"))
        self.assertIn("Ledger: %s (4 catatan)" % self.path, out)
        self.assertIn("## Temuan", out)
        self.assertIn("- [2] target kosong untuk decision skill", out)
        self.assertIn("- [3] gap kosong", out)
        self.assertIn("- [4] confidence tidak sah: Z", out)
        self.assertIn("## Kemajuan", out)
        self.assertIn("### 2026-11 (1 catatan)", out)
        self.assertIn("### 2026-12 (3 catatan)", out)
        self.assertLess(
            out.index("### 2026-11"), out.index("### 2026-12")
        )
        self.assertIn("- [1] gap: pakai  SDK -> pakai SDK", out)
        self.assertIn(
            "- [2] decision: skill -> none (target kosong)", out
        )
        self.assertIn("## Ringkasan", out)
        self.assertIn(
            "catatan: 4 | temuan: 3 | rencana: 2 | bulan: 2", out
        )
        self.assertLess(out.index("## Temuan"), out.index("## Kemajuan"))
        self.assertLess(out.index("## Kemajuan"), out.index("## Perbaikan"))
        self.assertLess(out.index("## Perbaikan"), out.index("## Ringkasan"))

    def test_report_out_writes_markdown_and_keeps_parent(self):
        self.write_entries([
            self.entry(1, gap="pakai  SDK"),
            self.entry(2, target="", decision="skill"),
        ])
        code, report_text = self.run_report()
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "laporan", "dalam", "belajar.md")
        code, out = self.run_quiet_report("--out", target)
        self.assertEqual(code, 0)
        self.assertIn(
            "Laporan belajar: %s (2 catatan | 1 temuan | 2 rencana)" % target,
            out,
        )
        self.assertNotIn("# Laporan Belajar", out)
        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), report_text)

    def run_quiet_report(self, *extra):
        return run_quiet(
            ledger_report.main, ["--file", self.path] + list(extra)
        )

    # --- ketahanan dan masukan tidak sah ---

    def test_report_out_write_failure_returns_1(self):
        self.write_entries([self.entry(1, gap="pakai  SDK")])
        target = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(target)
        code, out, err = self.run_report_all("--out", target)
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual(out, "")

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_report.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())
        self.assertEqual(out.getvalue(), "")

    def test_corrupt_line_is_skipped_with_warning(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1, gap="pakai  SDK")) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, gap="")) + "\n")
        code, out, err = self.run_report_all()
        self.assertEqual(code, 0)
        self.assertIn("WARNING", err)
        self.assertIn("Ledger: %s (2 catatan)" % self.path, out)
        self.assertIn("- [2] gap kosong", out)
        self.assertIn("- [1] gap: pakai  SDK -> pakai SDK", out)
        self.assertIn(
            "catatan: 2 | temuan: 1 | rencana: 1 | bulan: 1", out
        )

    def test_empty_ledger_report_has_zero_counts(self):
        with open(self.path, "w", encoding="utf-8"):
            pass
        code, out = self.run_report()
        self.assertEqual(code, 0)
        self.assertIn("Ledger: %s (0 catatan)" % self.path, out)
        self.assertIn("## Temuan\n\ntidak ada temuan", out)
        self.assertIn("## Kemajuan\n\nbelum ada catatan", out)
        self.assertIn("## Perbaikan\n\ntidak ada rencana perbaikan", out)
        self.assertIn(
            "catatan: 0 | temuan: 0 | rencana: 0 | bulan: 0", out
        )


class LedgerTrimTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.archive_dir = os.path.join(self.tmp.name, ".learning", "archive")
        self.archive_path = os.path.join(
            self.archive_dir, "ledger-2026-12-01.jsonl"
        )

    def write_entries_to(self, path, entries):
        with open(path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def write_entries(self, entries):
        self.write_entries_to(self.path, entries)

    def read_entries(self, path):
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_trim(self, *extra):
        return run_quiet(
            ledger_trim.main,
            ["--file", self.path, "--out-dir", self.archive_dir]
            + list(extra),
        )

    def run_trim_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_trim.main(
                ["--file", self.path, "--out-dir", self.archive_dir]
                + list(extra)
            )
        return code, err.getvalue()

    # --- memindahkan catatan lama ke arsip ---

    def test_moves_old_entries_and_keeps_rest_order(self):
        os.makedirs(self.archive_dir)
        self.write_entries([
            self.entry(1, date="2026-11-01"),
            self.entry(2, date="2026-12-05"),
            self.entry(3, date="2026-11-20"),
            self.entry(4, date="2026-12-10"),
            self.entry(5, date="2026-12-01"),
            self.entry(6, date=""),
            self.entry(7, date="12/05/2026"),
            self.entry(8, date="2026-12-05"),
        ])
        code, out = self.run_trim("--before", "2026-12-01")
        self.assertEqual(code, 0)
        self.assertIn("== Pindah ledger %s (8 catatan)" % self.path, out)
        self.assertIn("   sebelum: 2026-12-01", out)
        self.assertIn("   arsip: %s" % self.archive_path, out)
        self.assertIn("   dipindahkan: 2 | tersisa: 6", out)
        self.assertIn("   ditulis: %s" % self.archive_path, out)
        self.assertIn("   ditulis: %s" % self.path, out)
        archive = self.read_entries(self.archive_path)
        self.assertEqual([item["id"] for item in archive], [1, 3])
        self.assertEqual(
            [item["date"] for item in archive],
            ["2026-11-01", "2026-11-20"],
        )
        entries = self.read_entries(self.path)
        self.assertEqual(
            [item["id"] for item in entries], [2, 4, 5, 6, 7, 8]
        )
        self.assertEqual(entries[4]["date"], "12/05/2026")

    def test_check_reports_plan_without_writing(self):
        os.makedirs(self.archive_dir)
        self.write_entries([
            self.entry(1, date="2026-11-01"),
            self.entry(2, date="2026-12-05"),
        ])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_trim("--before", "2026-12-01", "--check")
        self.assertEqual(code, 0)
        self.assertIn("   dipindahkan: 1 | tersisa: 1", out)
        self.assertIn("   akan ditulis: %s" % self.archive_path, out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertFalse(os.path.exists(self.archive_path))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- menimpa arsip dan tanpa catatan lama ---

    def test_refuses_existing_archive_without_force(self):
        os.makedirs(self.archive_dir)
        self.write_entries([
            self.entry(1, date="2026-11-01"),
            self.entry(2, date="2026-12-05"),
        ])
        self.write_entries_to(
            self.archive_path, [self.entry(9, date="2026-10-01")]
        )
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, err = self.run_trim_err("--before", "2026-12-01")
        self.assertEqual(code, 2)
        self.assertIn("ERROR arsip sudah ada", err)
        self.assertIn(self.archive_path, err)
        self.assertIn("--force", err)
        archive = self.read_entries(self.archive_path)
        self.assertEqual([item["id"] for item in archive], [9])
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_force_overwrites_existing_archive(self):
        os.makedirs(self.archive_dir)
        self.write_entries([
            self.entry(1, date="2026-11-01"),
            self.entry(2, date="2026-12-05"),
        ])
        self.write_entries_to(
            self.archive_path, [self.entry(9, date="2026-10-01")]
        )
        code, out = self.run_trim("--before", "2026-12-01", "--force")
        self.assertEqual(code, 0)
        self.assertIn("   ditulis: %s" % self.archive_path, out)
        archive = self.read_entries(self.archive_path)
        self.assertEqual([item["id"] for item in archive], [1])
        entries = self.read_entries(self.path)
        self.assertEqual([item["id"] for item in entries], [2])

    def test_no_old_entries_leaves_files_untouched(self):
        os.makedirs(self.archive_dir)
        self.write_entries([
            self.entry(1, date="2026-12-01"),
            self.entry(2, date="2026-12-05"),
        ])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_trim("--before", "2026-12-01")
        self.assertEqual(code, 0)
        self.assertIn("   dipindahkan: 0 | tersisa: 2", out)
        self.assertIn(
            "   tidak ada catatan yang dipindahkan; berkas tidak disentuh",
            out,
        )
        self.assertFalse(os.path.exists(self.archive_path))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- masukan dan berkas tidak sah ---

    def test_invalid_before_date_fails(self):
        os.makedirs(self.archive_dir)
        self.write_entries([self.entry(1, date="2026-11-01")])
        code, err = self.run_trim_err("--before", "12/01/2026")
        self.assertEqual(code, 2)
        self.assertIn("ERROR tanggal --before tidak sah", err)
        self.assertIn("12/01/2026", err)
        code, err = self.run_trim_err("--before", "2026-13-01")
        self.assertEqual(code, 2)
        self.assertIn("ERROR tanggal --before tidak sah", err)
        self.assertIn("2026-13-01", err)

    def test_missing_ledger_or_archive_dir_fails(self):
        os.makedirs(self.archive_dir)
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_trim.main(
                ["--file", missing, "--before", "2026-12-01",
                 "--out-dir", self.archive_dir]
            )
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())

        self.write_entries([self.entry(1, date="2026-11-01")])
        os.rmdir(self.archive_dir)
        code, err = self.run_trim_err("--before", "2026-12-01")
        self.assertEqual(code, 2)
        self.assertIn("ERROR direktori arsip tidak ada", err)
        self.assertIn(self.archive_dir, err)

        with open(self.archive_dir, "w", encoding="utf-8") as fh:
            fh.write("bukan direktori\n")
        code, err = self.run_trim_err("--before", "2026-12-01")
        self.assertEqual(code, 2)
        self.assertIn("ERROR bukan direktori", err)

    def test_write_failure_returns_1(self):
        os.makedirs(self.archive_dir)
        self.write_entries([self.entry(1, date="2026-11-01")])
        os.makedirs(self.archive_path + ".tmp")
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, err = self.run_trim_err("--before", "2026-12-01")
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertFalse(os.path.exists(self.archive_path))
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)


class LedgerDiffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.left = os.path.join(self.tmp.name, "kiri.jsonl")
        self.right = os.path.join(self.tmp.name, "kanan.jsonl")

    def write_entries(self, path, entries):
        with open(path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_diff(self, left=None, right=None):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_diff.main(
                [left or self.left, right or self.right]
            )
        return code, out.getvalue(), err.getvalue()

    # --- perbedaan per id ---

    def test_reports_only_entries_and_changed_fields(self):
        self.write_entries(self.left, [
            self.entry(1),
            self.entry(2),
            self.entry(3, gap="lama", decision="memory",
                       target="env:python", confidence="C"),
            self.entry(6, gap="hanya kiri", target="kiri"),
        ])
        self.write_entries(self.right, [
            self.entry(1),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y",
                       confidence="A", decision="patch",
                       date="2026-12-06", note="baru"),
            self.entry(3, gap="lama", decision="memory",
                       target="env:python", confidence="C"),
            self.entry(7, gap="hanya kanan", target="kanan"),
        ])
        code, out, _err = self.run_diff()
        self.assertEqual(code, 1)
        self.assertIn(
            "== Bandingkan ledger %s vs %s (4 + 4 catatan)"
            % (self.left, self.right),
            out,
        )
        self.assertIn("   [2] gap: pakai SDK X -> pakai SDK Y", out)
        self.assertIn("   [2] decision: skill -> patch", out)
        self.assertIn("   [2] target: pakai-sdk-x -> pakai-sdk-y", out)
        self.assertIn("   [2] confidence: B -> A", out)
        self.assertIn("   [2] date: 2026-12-05 -> 2026-12-06", out)
        self.assertIn("   [2] note: - -> baru", out)
        self.assertIn(
            "   [6] hanya di kiri: 2026-12-05  gap=hanya kiri  "
            "decision=skill  target=kiri  confidence=B  note=-",
            out,
        )
        self.assertIn(
            "   [7] hanya di kanan: 2026-12-05  gap=hanya kanan  "
            "decision=skill  target=kanan  confidence=B  note=-",
            out,
        )
        self.assertNotIn("[1]", out)
        self.assertNotIn("[3]", out)
        self.assertLess(out.index("[2] note"), out.index("[6] hanya"))
        self.assertIn("== Ringkasan", out)
        self.assertIn(
            "   catatan: 4 + 4 | hanya kiri: 1 | hanya kanan: 1 | "
            "berubah: 1 | field: 6",
            out,
        )

    def test_identical_ledgers_return_0(self):
        entries = [
            self.entry(1),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ]
        self.write_entries(self.left, entries)
        self.write_entries(self.right, entries)
        code, out, _err = self.run_diff()
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada perbedaan", out)
        self.assertIn(
            "   catatan: 2 + 2 | hanya kiri: 0 | hanya kanan: 0 | "
            "berubah: 0 | field: 0",
            out,
        )
        self.assertNotIn("[1]", out)

    def test_only_listed_fields_are_compared(self):
        left_entry = self.entry(1)
        left_entry["sources"] = ["https://contoh"]
        left_entry["verified"] = "2026-11-01"
        self.write_entries(self.left, [left_entry])
        self.write_entries(self.right, [self.entry(1)])
        code, out, _err = self.run_diff()
        self.assertEqual(code, 0)
        self.assertIn("   tidak ada perbedaan", out)
        self.assertIn(
            "   catatan: 1 + 1 | hanya kiri: 0 | hanya kanan: 0 | "
            "berubah: 0 | field: 0",
            out,
        )

    # --- masukan tidak sah dan baris rusak ---

    def test_missing_ledger_fails(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        self.write_entries(self.right, [self.entry(1)])
        code, out, err = self.run_diff(missing, self.right)
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(missing, err)
        self.assertEqual(out, "")

        self.write_entries(self.left, [self.entry(1)])
        code, out, err = self.run_diff(self.left, missing)
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(missing, err)
        self.assertEqual(out, "")

    def test_corrupt_lines_are_skipped_with_warning(self):
        with open(self.left, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2)) + "\n")
        self.write_entries(self.right, [
            self.entry(1),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y"),
        ])
        code, out, err = self.run_diff()
        self.assertEqual(code, 1)
        self.assertIn("WARNING", err)
        self.assertIn(
            "== Bandingkan ledger %s vs %s (2 + 2 catatan)"
            % (self.left, self.right),
            out,
        )
        self.assertIn("   [2] gap: pakai SDK X -> pakai SDK Y", out)
        self.assertIn("   [2] target: pakai-sdk-x -> pakai-sdk-y", out)
        self.assertIn(
            "   catatan: 2 + 2 | hanya kiri: 0 | hanya kanan: 0 | "
            "berubah: 1 | field: 2",
            out,
        )


class LedgerQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.today = date.today()

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note="", verified=None):
        if verified is None:
            verified = date
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": verified,
        }

    def run_queue(self, *extra):
        return run_quiet(
            ledger_queue.main, ["--file", self.path] + list(extra)
        )

    def run_queue_all(self, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_queue.main(["--file", self.path] + list(extra))
        return code, out.getvalue(), err.getvalue()

    # --- antrean urut paling lama ---

    def test_queue_orders_oldest_first_and_includes_reasons(self):
        old200 = (self.today - timedelta(days=200)).isoformat()
        old91 = (self.today - timedelta(days=91)).isoformat()
        old90 = (self.today - timedelta(days=90)).isoformat()
        fresh = (self.today - timedelta(days=5)).isoformat()
        self.write_entries([
            self.entry(1, gap="satu", target="satu-target",
                       date="2026-11-01", verified=old200),
            self.entry(2, gap="dua", target="dua-target",
                       date="2026-12-05", confidence="U", verified=fresh),
            self.entry(3, gap="tiga", target="tiga-target",
                       date="2026-10-01", verified=""),
            self.entry(4, gap="empat", target="empat-target",
                       verified=fresh),
            self.entry(5, gap="lima", target="lima-target",
                       verified=old90),
            self.entry(6, gap="enam", target="enam-target",
                       date="2026-09-01", verified=old91),
        ])
        code, out = self.run_queue()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Antrean verifikasi ledger %s (hari 90)" % self.path, out
        )
        line3 = (
            "   [3] 2026-10-01  gap=tiga  target=tiga-target  "
            "saran: ledger.py verify 3"
        )
        line1 = (
            "   [1] 2026-11-01  gap=satu  target=satu-target  "
            "saran: ledger.py verify 1"
        )
        line6 = (
            "   [6] 2026-09-01  gap=enam  target=enam-target  "
            "saran: ledger.py verify 6"
        )
        line2 = (
            "   [2] 2026-12-05  gap=dua  target=dua-target  "
            "saran: ledger.py verify 2"
        )
        self.assertIn(line3, out)
        self.assertIn(line1, out)
        self.assertIn(line6, out)
        self.assertIn(line2, out)
        self.assertLess(out.index(line3), out.index(line1))
        self.assertLess(out.index(line1), out.index(line6))
        self.assertLess(out.index(line6), out.index(line2))
        self.assertNotIn("[4]", out)
        self.assertNotIn("[5]", out)
        self.assertIn("== Ringkasan", out)
        self.assertIn("   antrean: 4 | catatan: 6", out)

    def test_limit_limits_displayed_lines(self):
        self.write_entries([
            self.entry(3, gap="tiga", target="tiga-target", verified=""),
            self.entry(1, gap="satu", target="satu-target", verified=""),
            self.entry(2, gap="dua", target="dua-target", verified=""),
        ])
        code, out = self.run_queue("--limit", "2")
        self.assertEqual(code, 0)
        line1 = (
            "   [1] 2026-12-05  gap=satu  target=satu-target  "
            "saran: ledger.py verify 1"
        )
        line2 = (
            "   [2] 2026-12-05  gap=dua  target=dua-target  "
            "saran: ledger.py verify 2"
        )
        line3 = (
            "   [3] 2026-12-05  gap=tiga  target=tiga-target  "
            "saran: ledger.py verify 3"
        )
        self.assertIn(line1, out)
        self.assertIn(line2, out)
        self.assertNotIn(line3, out)
        self.assertLess(out.index(line1), out.index(line2))
        self.assertIn("   antrean: 3 | catatan: 3", out)

    # --- --out menulis berkas Markdown ---

    def test_out_writes_markdown_and_creates_parent(self):
        self.write_entries([
            self.entry(1, gap="satu", target="satu-target",
                       date="2026-11-01", verified=""),
            self.entry(2, gap="dua", target="dua-target",
                       verified=self.today.isoformat()),
        ])
        target = os.path.join(self.tmp.name, "laporan", "dalam", "antrean.md")
        code, out = self.run_queue("--out", target)
        self.assertEqual(code, 0)
        self.assertIn(
            "Antrean verifikasi: %s (1 antrean | 2 catatan)" % target, out
        )
        self.assertNotIn("== Antrean verifikasi ledger", out)
        self.assertTrue(os.path.isfile(target))
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("# Antrean Verifikasi Ledger\n"))
        self.assertIn("Ledger: %s (2 catatan)" % self.path, text)
        self.assertIn("Hari: 90", text)
        self.assertIn(
            "- [1] 2026-11-01  gap=satu  target=satu-target  "
            "saran: ledger.py verify 1",
            text,
        )
        self.assertNotIn("[2]", text)
        self.assertIn("## Ringkasan", text)
        self.assertIn("antrean: 1 | catatan: 2", text)

    def test_out_write_failure_returns_1(self):
        self.write_entries([
            self.entry(1, gap="satu", target="satu-target", verified=""),
        ])
        target = os.path.join(self.tmp.name, "tujuan-adalah-direktori")
        os.makedirs(target)
        code, out, err = self.run_queue_all("--out", target)
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual(out, "")

    # --- antrean kosong, masukan tidak sah, dan baris rusak ---

    def test_empty_queue_reports_no_entries(self):
        self.write_entries([
            self.entry(1, verified=self.today.isoformat()),
        ])
        code, out = self.run_queue()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Antrean verifikasi ledger %s (hari 90)" % self.path, out
        )
        self.assertIn("   tidak ada catatan yang perlu diverifikasi", out)
        self.assertIn("   antrean: 0 | catatan: 1", out)
        self.assertNotIn("saran: ledger.py verify", out)

    def test_missing_ledger_and_invalid_options_fail(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_queue.main(["--file", missing])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())
        self.assertIn(missing, err.getvalue())
        self.assertEqual(out.getvalue(), "")

        self.write_entries([self.entry(1)])
        code, out, err = self.run_queue_all("--days", "-1")
        self.assertEqual(code, 2)
        self.assertIn("ERROR --days tidak boleh negatif", err)
        self.assertEqual(out, "")
        code, out, err = self.run_queue_all("--limit", "-1")
        self.assertEqual(code, 2)
        self.assertIn("ERROR --limit tidak boleh negatif", err)
        self.assertEqual(out, "")

    def test_corrupt_lines_skipped_with_warning_and_days_option(self):
        old60 = (self.today - timedelta(days=60)).isoformat()
        old5 = (self.today - timedelta(days=5)).isoformat()
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(
                1, gap="satu", target="satu-target", verified=old60
            )) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(
                2, gap="dua", target="dua-target", confidence="U",
                verified=old5
            )) + "\n")
        code, out, err = self.run_queue_all("--days", "30")
        self.assertEqual(code, 0)
        self.assertIn("WARNING", err)
        self.assertIn(
            "== Antrean verifikasi ledger %s (hari 30)" % self.path, out
        )
        line1 = (
            "   [1] 2026-12-05  gap=satu  target=satu-target  "
            "saran: ledger.py verify 1"
        )
        line2 = (
            "   [2] 2026-12-05  gap=dua  target=dua-target  "
            "saran: ledger.py verify 2"
        )
        self.assertIn(line1, out)
        self.assertIn(line2, out)
        self.assertLess(out.index(line1), out.index(line2))
        self.assertIn("   antrean: 2 | catatan: 2", out)


class LedgerBatchVerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def run_batch(self, *extra):
        return run_quiet(
            ledger_batch_verify.main,
            ["--file", self.path] + list(extra),
        )

    def run_batch_all(self, path=None, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_batch_verify.main(
                ["--file", path or self.path] + list(extra)
            )
        return code, out.getvalue(), err.getvalue()

    # --- verifikasi banyak id dan tulis sekali ---

    def test_verifies_ids_and_writes_once_preserving_order(self):
        self.write_entries([
            self.entry(1), self.entry(2), self.entry(3), self.entry(5),
        ])
        calls = []
        original = ledger_batch_verify.ledger.write_entries

        def fake_write(path, entries):
            calls.append((path, entries))
            return original(path, entries)

        ledger_batch_verify.ledger.write_entries = fake_write
        self.addCleanup(
            setattr, ledger_batch_verify.ledger, "write_entries", original
        )

        code, out = self.run_batch(
            "--ids", "5,1", "--confidence", "C", "--note", "cek  batch",
            "--source", "probe:batch", "--source", "probe:batch",
            "--date", "2026-12-19", "--apply",
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], self.path)
        self.assertEqual(len(calls[0][1]), 4)
        self.assertIn(
            "== Verifikasi batch ledger %s (2 id)" % self.path, out
        )
        line5 = (
            "   [5] 2026-12-05  gap=pakai SDK X  decision=skill  "
            "target=pakai-sdk-x  confidence=C"
        )
        line1 = (
            "   [1] 2026-12-05  gap=pakai SDK X  decision=skill  "
            "target=pakai-sdk-x  confidence=C"
        )
        self.assertIn(line5, out)
        self.assertIn(line1, out)
        self.assertLess(out.index(line5), out.index(line1))
        self.assertIn("   id: 2 | catatan: 4", out)
        self.assertIn("   ditulis: %s" % self.path, out)

        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 2, 3, 5])
        self.assertEqual(entries[0]["confidence"], "C")
        self.assertEqual(entries[0]["verified"], "2026-12-19")
        self.assertEqual(entries[0]["note"], "cek batch")
        self.assertEqual(entries[0]["sources"], ["probe:batch"])
        self.assertEqual(entries[0]["revisions"], 1)
        self.assertEqual(entries[1]["confidence"], "B")
        self.assertNotIn("revisions", entries[1])
        self.assertEqual(entries[3]["confidence"], "C")
        self.assertEqual(entries[3]["revisions"], 1)

    def test_plan_without_apply_leaves_ledger_untouched(self):
        self.write_entries([self.entry(1), self.entry(2)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_batch("--id", "1")
        self.assertEqual(code, 0)
        self.assertIn(
            "== Verifikasi batch ledger %s (1 id)" % self.path, out
        )
        self.assertIn(
            "   rencana: tidak ada berkas yang ditulis", out
        )
        self.assertNotIn("ditulis: %s" % self.path, out)
        self.assertNotIn("akan ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_apply_with_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(1), self.entry(2)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_batch(
            "--ids", "1,2", "--apply", "--check"
        )
        self.assertEqual(code, 0)
        self.assertIn(
            "== Verifikasi batch ledger %s (2 id)" % self.path, out
        )
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertNotIn("   ditulis: %s" % self.path, out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    # --- masukan tidak sah dan id kembar ---

    def test_missing_ids_fail_before_writing_and_name_all(self):
        self.write_entries([self.entry(1)])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out, err = self.run_batch_all(
            None, "--ids", "1,3,9", "--apply"
        )
        self.assertEqual(code, 2)
        self.assertIn("ERROR id tidak ditemukan", err)
        self.assertIn("3, 9", err)
        self.assertIn(self.path, err)
        self.assertEqual(out, "")
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_missing_ledger_and_no_ids_fail(self):
        self.write_entries([self.entry(1)])
        code, out, err = self.run_batch_all(None)
        self.assertEqual(code, 2)
        self.assertIn("ERROR tidak ada id yang diberikan", err)
        self.assertEqual(out, "")

        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        code, out, err = self.run_batch_all(missing, "--ids", "1")
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(missing, err)
        self.assertEqual(out, "")

    def test_duplicate_requested_ids_are_processed_once(self):
        self.write_entries([self.entry(1), self.entry(2)])
        code, out = self.run_batch(
            "--ids", "1, 1", "--id", "1", "--apply", "--confidence", "A",
        )
        self.assertEqual(code, 0)
        self.assertIn("(1 id)", out)
        self.assertIn("   id: 1 | catatan: 2", out)
        entries = self.read_entries()
        self.assertEqual(entries[0]["confidence"], "A")
        self.assertEqual(entries[0]["revisions"], 1)
        self.assertEqual(entries[1]["confidence"], "B")
        self.assertNotIn("revisions", entries[1])


class LedgerHealthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.today = date.today()

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note="", verified=None):
        if verified is None:
            verified = date
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": verified,
        }

    def run_health(self, *extra):
        return run_quiet(
            ledger_health.main, ["--file", self.path] + list(extra)
        )

    def run_health_all(self, path=None, *extra):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_health.main(
                ["--file", path or self.path] + list(extra)
            )
        return code, out.getvalue(), err.getvalue()

    # --- papan per catatan dan urutan paling menghambat ---

    def test_board_combines_and_orders_by_severity(self):
        fresh = self.today.isoformat()
        self.write_entries([
            self.entry(1, verified=fresh),
            self.entry(2, target="", decision="skill", verified=fresh),
            self.entry(3, gap="", verified=fresh),
            self.entry(4, gap="pakai  SDK", verified=fresh),
            self.entry(5, verified=""),
            self.entry(6, confidence="U", verified=fresh),
            self.entry(7, verified=fresh),
        ])
        code, out = self.run_health()
        self.assertEqual(code, 1)
        self.assertIn(
            "== Papan kesehatan ledger %s (hari 90)" % self.path, out
        )
        line2 = (
            "   [!] [2] 2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=-  confidence=B"
        )
        line3 = (
            "   [!] [3] 2026-12-05  gap=  "
            "decision=skill  target=pakai-sdk-x  confidence=B"
        )
        line4 = (
            "   [!] [4] 2026-12-05  gap=pakai  SDK  "
            "decision=skill  target=pakai-sdk-x  confidence=B"
        )
        line5 = (
            "   [?] [5] 2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=pakai-sdk-x  confidence=B"
        )
        line6 = (
            "   [?] [6] 2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=pakai-sdk-x  confidence=U"
        )
        for line in (line2, line3, line4, line5, line6):
            self.assertIn(line, out)
        self.assertLess(out.index(line2), out.index(line3))
        self.assertLess(out.index(line3), out.index(line4))
        self.assertLess(out.index(line4), out.index(line5))
        self.assertLess(out.index(line5), out.index(line6))
        self.assertNotIn("[1]", out)
        self.assertNotIn("[7]", out)
        self.assertIn(
            "       temuan: target kosong untuk decision skill", out
        )
        self.assertIn(
            "       rencana: decision: skill -> none (target kosong)", out
        )
        self.assertIn("       temuan: gap kosong", out)
        self.assertIn(
            "       rencana: gap: pakai  SDK -> pakai SDK", out
        )
        self.assertIn("       antrean: belum punya verified", out)
        self.assertIn("       antrean: confidence U", out)
        self.assertIn(
            "   catatan: 7 | temuan: 2 | antrean: 2 | rencana: 2",
            out,
        )

    def test_plan_only_returns_0(self):
        self.write_entries([
            self.entry(4, gap="pakai  SDK", verified=self.today.isoformat()),
        ])
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn("   [!] [4] 2026-12-05", out)
        self.assertIn(
            "       rencana: gap: pakai  SDK -> pakai SDK", out
        )
        self.assertNotIn("       antrean: ", out)
        self.assertIn(
            "   catatan: 1 | temuan: 0 | antrean: 0 | rencana: 1",
            out,
        )

    def test_days_option_controls_verification_queue(self):
        old100 = (self.today - timedelta(days=100)).isoformat()
        old20 = (self.today - timedelta(days=20)).isoformat()
        self.write_entries([
            self.entry(1, verified=old100),
            self.entry(2, verified=old20),
            self.entry(3, gap="", verified=self.today.isoformat()),
        ])
        code, out = self.run_health()
        self.assertEqual(code, 1)
        self.assertIn(
            "== Papan kesehatan ledger %s (hari 90)" % self.path, out
        )
        line3 = "   [!] [3] 2026-12-05"
        line1 = (
            "   [?] [1] 2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=pakai-sdk-x  confidence=B"
        )
        self.assertIn("       antrean: verified lebih dari 90 hari", out)
        self.assertLess(out.index(line3), out.index(line1))
        self.assertIn(
            "   catatan: 3 | temuan: 1 | antrean: 1 | rencana: 0",
            out,
        )

        code, out = self.run_health("--days", "10")
        self.assertEqual(code, 1)
        self.assertIn(
            "== Papan kesehatan ledger %s (hari 10)" % self.path, out
        )
        self.assertIn("       antrean: verified lebih dari 10 hari", out)
        self.assertIn(
            "   [?] [2] 2026-12-05  gap=pakai SDK X  "
            "decision=skill  target=pakai-sdk-x  confidence=B",
            out,
        )
        self.assertIn(
            "   catatan: 3 | temuan: 1 | antrean: 2 | rencana: 0",
            out,
        )

    def test_clean_ledger_reports_no_attention(self):
        fresh = self.today.isoformat()
        self.write_entries([
            self.entry(1, verified=fresh),
            self.entry(2, gap="pakai SDK Y", target="pakai-sdk-y",
                       verified=fresh),
        ])
        code, out = self.run_health()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Papan kesehatan ledger %s (hari 90)" % self.path, out
        )
        self.assertIn(
            "   tidak ada catatan yang perlu perhatian", out
        )
        self.assertIn(
            "   catatan: 2 | temuan: 0 | antrean: 0 | rencana: 0",
            out,
        )
        self.assertNotIn("   [!]", out)
        self.assertNotIn("   [?]", out)

    # --- masukan tidak sah dan baris rusak ---

    def test_missing_ledger_and_invalid_days_fail(self):
        missing = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        code, out, err = self.run_health_all(missing)
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(missing, err)
        self.assertEqual(out, "")

        self.write_entries([self.entry(1, verified=self.today.isoformat())])
        code, out, err = self.run_health_all(None, "--days", "-1")
        self.assertEqual(code, 2)
        self.assertIn("ERROR --days tidak boleh negatif", err)
        self.assertEqual(out, "")

    def test_corrupt_line_skipped_with_warning(self):
        fresh = self.today.isoformat()
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(1, gap="", verified=fresh)) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps(self.entry(2, verified=fresh)) + "\n")
        code, out, err = self.run_health_all()
        self.assertEqual(code, 1)
        self.assertIn("WARNING", err)
        self.assertIn(
            "== Papan kesehatan ledger %s (hari 90)" % self.path, out
        )
        self.assertIn("   [!] [1] 2026-12-05  gap=  decision", out)
        self.assertIn("       temuan: gap kosong", out)
        self.assertIn(
            "   catatan: 2 | temuan: 1 | antrean: 0 | rencana: 0",
            out,
        )

    def test_duplicate_id_plan_is_included(self):
        fresh = self.today.isoformat()
        self.write_entries([
            self.entry(1, verified=fresh),
            self.entry(1, verified=fresh),
        ])
        code, out = self.run_health()
        self.assertEqual(code, 1)
        self.assertIn("   [!] [1] 2026-12-05", out)
        self.assertIn("       temuan: id ganda (dengan [1])", out)
        self.assertIn(
            "       rencana: id: 1 -> 2 (id ganda)", out
        )
        self.assertIn(
            "   catatan: 2 | temuan: 1 | antrean: 0 | rencana: 1",
            out,
        )


class LedgerImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.page = os.path.join(self.tmp.name, "ekspor.md")

    def write_entries(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def read_entries(self):
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note=""):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": [], "note": note, "verified": date,
        }

    def write_page(self, rows):
        lines = [
            "# Ekspor Ledger",
            "",
            "Ledger: lama.jsonl (%d catatan)" % len(rows),
            "",
            "| id | tanggal | keputusan | target | keyakinan | celah | catatan |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += rows
        with open(self.page, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    def run_import(self, *extra):
        return run_quiet(
            ledger_import.main, [self.page, "--file", self.path] + list(extra)
        )

    def run_import_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_import.main(
                [self.page, "--file", self.path] + list(extra)
            )
        return code, err.getvalue()

    # --- menambahkan baris baru dengan id berikutnya ---

    def test_imports_rows_with_next_ids_and_skips_existing(self):
        self.write_entries([self.entry(1)])
        self.write_page([
            "| 1 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | - |",
            "| 2 | 2026-12-10 | patch | baca-pdf | A | endpoint \\| cepat | cek ulang |",
            "| 3 | 2026-12-11 | none | - | U | sesuatu | - |",
        ])
        code, out = self.run_import()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Impor ledger %s dari %s (3 baris)" % (self.path, self.page), out
        )
        self.assertIn(
            "   tambah: [2] 2026-12-10  gap=endpoint | cepat  decision=patch  "
            "target=baca-pdf  confidence=A", out
        )
        self.assertIn("   lewati: [1] sudah ada di ledger", out)
        self.assertIn("   baris: 3 | ditambahkan: 2 | dilewati: 1", out)
        self.assertIn("   ditulis: %s" % self.path, out)

        entries = self.read_entries()
        self.assertEqual([item["id"] for item in entries], [1, 2, 3])
        gap_escaped = entries[1]
        self.assertEqual(gap_escaped["gap"], "endpoint | cepat")
        self.assertEqual(gap_escaped["date"], "2026-12-10")
        self.assertEqual(gap_escaped["verified"], "2026-12-10")
        self.assertEqual(gap_escaped["decision"], "patch")
        self.assertEqual(gap_escaped["target"], "baca-pdf")
        self.assertEqual(gap_escaped["confidence"], "A")
        self.assertEqual(gap_escaped["note"], "cek ulang")
        self.assertEqual(gap_escaped["sources"], [])
        self.assertEqual(gap_escaped["v"], 1)
        empty_cells = entries[2]
        self.assertEqual(empty_cells["target"], "")
        self.assertEqual(empty_cells["note"], "")
        self.assertEqual(empty_cells["decision"], "none")
        self.assertEqual(empty_cells["confidence"], "U")

    def test_round_trip_with_export(self):
        self.write_entries([
            self.entry(1, gap="pakai SDK | X", note="cek ulang"),
            self.entry(2, decision="none", target="", confidence="U",
                       date="2026-12-09"),
        ])
        source = os.path.join(self.tmp.name, "asal.jsonl")
        export_page = os.path.join(self.tmp.name, "halaman.md")
        with open(source, "w", encoding="utf-8") as fh:
            with open(self.path, encoding="utf-8") as src:
                fh.write(src.read())
        code, _ = run_quiet(
            ledger_export.main, ["--file", source, "--out", export_page]
        )
        self.assertEqual(code, 0)

        target = os.path.join(self.tmp.name, "tujuan.jsonl")
        with open(target, "w", encoding="utf-8"):
            pass
        code, _ = run_quiet(
            ledger_import.main, [export_page, "--file", target]
        )
        self.assertEqual(code, 0)
        with open(source, encoding="utf-8") as fh:
            before = [json.loads(line) for line in fh if line.strip()]
        with open(target, encoding="utf-8") as fh:
            after = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(after, before)

    # --- --check dan ketahanan ---

    def test_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(1)])
        self.write_page([
            "| 5 | 2026-12-10 | patch | baca-pdf | A | membaca PDF | - |",
        ])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        code, out = self.run_import("--check")
        self.assertEqual(code, 0)
        self.assertIn("   baris: 1 | ditambahkan: 1 | dilewati: 0", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_nothing_to_add_leaves_ledger_untouched(self):
        self.write_entries([self.entry(1), self.entry(2)])
        self.write_page([
            "| 1 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | - |",
            "| 2 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | - |",
        ])
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_import()
        self.assertEqual(code, 0)
        self.assertIn("   baris: 2 | ditambahkan: 0 | dilewati: 2", out)
        self.assertIn("   tidak ada yang ditambahkan; berkas tidak disentuh", out)
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    # --- tabel tidak sah dan masukan tidak sah ---

    def test_invalid_table_and_short_rows(self):
        self.write_entries([self.entry(1)])

        with open(self.page, "w", encoding="utf-8") as fh:
            fh.write("# Bukan tabel\n\n| id | tanggal |\n|---|---|\n| 1 | x |\n")
        code, err = self.run_import_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR tabel tidak sah", err)
        self.assertIn(self.page, err)

        with open(self.page, "w", encoding="utf-8") as fh:
            fh.write(
                "| id | tanggal | keputusan | target | keyakinan | celah | catatan |\n"
                "| 1 | 2026-12-05 |\n"
            )
        code, err = self.run_import_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR tabel tidak sah", err)

        self.write_page([
            "| 2 | 2026-12-10 | skill |",
            "| 3 | 2026-12-11 | none | - | U | sesuatu | - |",
        ])
        code, err = self.run_import_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR baris", err)
        self.assertIn("kolomnya kurang", err)
        self.assertEqual([item["id"] for item in self.read_entries()], [1])

    def test_missing_files_fail(self):
        missing_page = os.path.join(self.tmp.name, "tidak-ada.md")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_import.main([missing_page, "--file", self.path])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())

        self.write_entries([self.entry(1)])
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_import.main([missing_page, "--file", self.path])
        self.assertEqual(code, 2)
        self.assertIn("ERROR berkas tidak ditemukan", err.getvalue())
        self.assertIn(missing_page, err.getvalue())

        missing_ledger = os.path.join(self.tmp.name, "tidak-ada.jsonl")
        self.write_page([
            "| 2 | 2026-12-10 | patch | baca-pdf | A | membaca PDF | - |",
        ])
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_import.main([self.page, "--file", missing_ledger])
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err.getvalue())

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1)])
        self.write_page([
            "| 9 | 2026-12-10 | patch | baca-pdf | A | membaca PDF | - |",
        ])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_import_err()
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual([item["id"] for item in self.read_entries()], [1])


class LedgerUntrimTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "ledger.jsonl")
        self.archive_dir = os.path.join(self.tmp.name, ".learning", "archive")
        os.makedirs(self.archive_dir)
        self.archive_path = os.path.join(
            self.archive_dir, "ledger-2026-12-01.jsonl"
        )

    def write_entries_to(self, path, entries):
        with open(path, "w", encoding="utf-8") as fh:
            for entry in entries:
                fh.write(json.dumps(entry) + "\n")

    def write_entries(self, entries):
        self.write_entries_to(self.path, entries)

    def write_archive(self, entries):
        self.write_entries_to(self.archive_path, entries)

    def read_entries(self, path):
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def entry(self, id_, gap="pakai SDK X", decision="skill",
              target="pakai-sdk-x", date="2026-12-05", confidence="B",
              note="", sources=None):
        return {
            "v": 1, "id": id_, "date": date, "gap": gap,
            "decision": decision, "target": target, "confidence": confidence,
            "sources": list(sources or []), "note": note, "verified": date,
        }

    def run_untrim(self, *extra):
        return run_quiet(
            ledger_untrim.main,
            [self.archive_path, "--file", self.path] + list(extra),
        )

    def run_untrim_err(self, *extra):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = ledger_untrim.main(
                [self.archive_path, "--file", self.path] + list(extra)
            )
        return code, err.getvalue()

    # --- mengembalikan catatan arsip dengan id berikutnya ---

    def test_restores_entries_with_next_ids_and_keeps_order(self):
        self.write_entries([
            self.entry(5, date="2026-12-05"),
            self.entry(6, date="2026-12-06", gap="catatan baru"),
        ])
        self.write_archive([
            self.entry(1, gap="lama satu", date="2026-11-01",
                       sources=["https://a.example"]),
            self.entry(2, gap="lama dua", date="2026-11-03", note="cek ulang"),
        ])
        os.utime(self.archive_path, (1000000000, 1000000000))
        code, out = self.run_untrim()
        self.assertEqual(code, 0)
        self.assertIn(
            "== Kembalikan ledger %s dari arsip %s (2 catatan)"
            % (self.path, self.archive_path),
            out,
        )
        self.assertIn(
            "   tambah: [7] 2026-11-01  gap=lama satu  decision=skill  "
            "target=pakai-sdk-x  confidence=B",
            out,
        )
        self.assertIn(
            "   tambah: [8] 2026-11-03  gap=lama dua  decision=skill  "
            "target=pakai-sdk-x  confidence=B",
            out,
        )
        self.assertIn("   arsip: 2 | ditambahkan: 2 | dilewati: 0", out)
        self.assertIn("   ditulis: %s" % self.path, out)

        entries = self.read_entries(self.path)
        self.assertEqual([item["id"] for item in entries], [5, 6, 7, 8])
        restored = entries[2]
        self.assertEqual(restored["gap"], "lama satu")
        self.assertEqual(restored["date"], "2026-11-01")
        self.assertEqual(restored["verified"], "2026-11-01")
        self.assertEqual(restored["sources"], ["https://a.example"])
        self.assertEqual(entries[3]["note"], "cek ulang")
        self.assertEqual(entries[3]["target"], "pakai-sdk-x")
        self.assertEqual(entries[3]["v"], 1)

        archive = self.read_entries(self.archive_path)
        self.assertEqual([item["id"] for item in archive], [1, 2])
        self.assertEqual(os.stat(self.archive_path).st_mtime, 1000000000)

    def test_skips_entries_whose_id_is_already_in_ledger(self):
        self.write_entries([self.entry(1), self.entry(2)])
        self.write_archive([
            self.entry(1, gap="sudah ada satu"),
            self.entry(3, gap="belum ada"),
            self.entry(2, gap="sudah ada dua"),
        ])
        code, out = self.run_untrim()
        self.assertEqual(code, 0)
        self.assertIn("   lewati: [1] sudah ada di ledger", out)
        self.assertIn("   lewati: [2] sudah ada di ledger", out)
        self.assertIn("   arsip: 3 | ditambahkan: 1 | dilewati: 2", out)
        entries = self.read_entries(self.path)
        self.assertEqual([item["id"] for item in entries], [1, 2, 3])
        self.assertEqual(entries[2]["gap"], "belum ada")
        self.assertEqual(entries[0]["gap"], "pakai SDK X")

    def test_round_trip_with_trim(self):
        self.write_entries([
            self.entry(1, gap="lama satu", date="2026-11-01"),
            self.entry(2, gap="baru", date="2026-12-05"),
            self.entry(3, gap="lama dua", date="2026-11-15"),
        ])
        code, _ = run_quiet(
            ledger_trim.main,
            [
                "--file", self.path, "--before", "2026-12-01",
                "--out-dir", self.archive_dir,
            ],
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            [item["id"] for item in self.read_entries(self.path)], [2]
        )
        code, out = self.run_untrim()
        self.assertEqual(code, 0)
        self.assertIn("   arsip: 2 | ditambahkan: 2 | dilewati: 0", out)
        entries = self.read_entries(self.path)
        self.assertEqual([item["id"] for item in entries], [2, 3, 4])
        self.assertEqual(
            sorted(item["gap"] for item in entries),
            ["baru", "lama dua", "lama satu"],
        )
        self.assertEqual(
            [item["id"] for item in self.read_entries(self.archive_path)],
            [1, 3],
        )

    # --- --check dan berkas yang tidak disentuh ---

    def test_check_reports_plan_without_writing(self):
        self.write_entries([self.entry(5)])
        self.write_archive([self.entry(1, gap="dari arsip")])
        with open(self.path, encoding="utf-8") as fh:
            before = fh.read()
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_untrim("--check")
        self.assertEqual(code, 0)
        self.assertIn("   arsip: 1 | ditambahkan: 1 | dilewati: 0", out)
        self.assertIn("   akan ditulis: %s" % self.path, out)
        self.assertIn("   --check: tidak ada berkas yang ditulis", out)
        self.assertNotIn("   ditulis: %s" % self.path, out)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    def test_nothing_to_add_leaves_ledger_untouched(self):
        self.write_entries([self.entry(1), self.entry(2)])
        self.write_archive([self.entry(1), self.entry(2)])
        os.utime(self.path, (1000000000, 1000000000))
        code, out = self.run_untrim()
        self.assertEqual(code, 0)
        self.assertIn("   arsip: 2 | ditambahkan: 0 | dilewati: 2", out)
        self.assertIn(
            "   tidak ada yang ditambahkan; berkas tidak disentuh", out
        )
        self.assertEqual(os.stat(self.path).st_mtime, 1000000000)

    # --- arsip rusak dan masukan tidak sah ---

    def test_corrupt_archive_line_skipped_with_warning(self):
        self.write_entries([self.entry(1)])
        with open(self.archive_path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.entry(2, gap="dari arsip")) + "\n")
            fh.write("bukan json\n")
            fh.write(json.dumps("teks") + "\n")
            fh.write(json.dumps(self.entry(1)) + "\n")
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ledger_untrim.main(
                [self.archive_path, "--file", self.path]
            )
        self.assertEqual(code, 0)
        self.assertIn("WARNING baris 2 rusak", err.getvalue())
        self.assertIn("   lewati: baris bukan objek", out.getvalue())
        self.assertIn(
            "   lewati: [1] sudah ada di ledger", out.getvalue()
        )
        self.assertIn(
            "   arsip: 3 | ditambahkan: 1 | dilewati: 2", out.getvalue()
        )
        entries = self.read_entries(self.path)
        self.assertEqual([item["id"] for item in entries], [1, 2])
        self.assertEqual(entries[1]["gap"], "dari arsip")

    def test_missing_ledger_and_archive_fail(self):
        code, err = self.run_untrim_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR ledger tidak ditemukan", err)
        self.assertIn(self.path, err)

        self.write_entries([self.entry(1)])
        code, err = self.run_untrim_err()
        self.assertEqual(code, 2)
        self.assertIn("ERROR arsip tidak ditemukan", err)
        self.assertIn(self.archive_path, err)
        self.assertEqual(
            [item["id"] for item in self.read_entries(self.path)], [1]
        )

    def test_write_failure_returns_1(self):
        self.write_entries([self.entry(1)])
        self.write_archive([self.entry(9, gap="dari arsip")])
        os.makedirs(self.path + ".tmp")
        code, err = self.run_untrim_err()
        self.assertEqual(code, 1)
        self.assertIn("ERROR gagal menulis", err)
        self.assertEqual(
            [item["id"] for item in self.read_entries(self.path)], [1]
        )


if __name__ == "__main__":
    unittest.main()
