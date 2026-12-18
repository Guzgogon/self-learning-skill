"""Uji skrip skill self-learning: scaffold, validate, ledger.

Dijalankan tanpa dependensi: python -m unittest discover -s evals/tests
"""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2] / "self-learning"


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


if __name__ == "__main__":
    unittest.main()
