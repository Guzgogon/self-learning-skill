#!/usr/bin/env python3
"""Uji pemilihan Skill dari deskripsinya, tanpa model dan tanpa eksekusi kode.

Pemakaian:
    python scripts/selection_eval.py <dir-pustaka>

Skrip membaca semua kasus ber-`should_trigger` di `evals/evals.json` setiap
Skill dalam direktori pustaka, lalu menilai pemilihan dengan kata kunci yang
sama seperti `skill_index.py` (kata isi nama + deskripsi, tanpa kata umum):

  - skor = kemiripan Jaccard antara kata kunci query dan kata kunci Skill
  - skor > 0 dianggap terpicu
  - should_trigger=true  -> ditandai bila Skill lain skornya lebih tinggi,
    atau tidak ada kata kunci yang cocok sama sekali
  - should_trigger=false -> ditandai bila ada Skill yang ikut terpicu

Keluar dengan kode 1 bila ada kasus yang ditandai, 2 bila direktori tidak
valid. Hanya stdlib; Python 3.8+.
"""

import argparse
import importlib.util
import os
import sys

TRIM_QUERY = 90
TRIM_TRIGGERED = 3

LABEL = {
    "benar": "BENAR",
    "salah pilih": "SALAH PILIH",
    "ikut terpicu": "IKUT TERPICU",
    "tidak terpicu": "TIDAK TERPICU",
}


def load_sibling(name):
    """Muat skrip di direktori yang sama, baik dipanggil sebagai skrip maupun diimpor."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


skill_index = load_sibling("skill_index")
run_evals = load_sibling("run_evals")


# --------------------------------------------------------------------- skor


def score(query_keywords, skill_keywords):
    """Kemiripan Jaccard antara kata kunci query dan kata kunci Skill."""
    union = query_keywords | skill_keywords
    if not union:
        return 0.0
    return len(query_keywords & skill_keywords) / float(len(union))


def rank(query, skills):
    """Kembalikan daftar (skor, nama) urut dari skor tertinggi."""
    query_keywords = skill_index.keywords(query)
    scored = [(score(query_keywords, skill["keywords"]), skill["name"]) for skill in skills]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored


def describe(query):
    text = " ".join((query or "").split())
    if len(text) > TRIM_QUERY:
        text = text[: TRIM_QUERY - 3] + "..."
    return text or "<tanpa query>"


# ------------------------------------------------------------------ penilaian


def expected_skill(case, owner):
    names = run_evals.expect_list(case.get("skills"))
    return names[0] if names else owner


def evaluate_case(case, skills, owner):
    """Nilai satu kasus; kembalikan dict hasil."""
    query = case.get("query", "")
    should_trigger = case.get("should_trigger")
    scored = rank(query, skills)
    result = {
        "query": query,
        "query_text": describe(query),
        "should_trigger": should_trigger,
        "expected": expected_skill(case, owner),
    }

    if should_trigger:
        expected = result["expected"]
        expected_score = 0.0
        for value, name in scored:
            if name == expected:
                expected_score = value
                break
        higher = [
            (value, name) for value, name in scored
            if name != expected and value > expected_score
        ]
        if higher:
            result["status"] = "salah pilih"
            result["detail"] = "%s (%.2f) lebih tinggi dari %s (%.2f)" % (
                higher[0][1], higher[0][0], expected, expected_score,
            )
        elif not any(value > 0 for value, _name in scored):
            result["status"] = "tidak terpicu"
            result["detail"] = "tidak ada kata kunci yang cocok dengan %s" % expected
        else:
            result["status"] = "benar"
            result["detail"] = "%s (%.2f)" % (expected, expected_score)
        return result

    triggered = [(value, name) for value, name in scored if value > 0]
    if triggered:
        result["status"] = "ikut terpicu"
        shown = ", ".join(
            "%s (%.2f)" % (name, value) for value, name in triggered[:TRIM_TRIGGERED]
        )
        if len(triggered) > TRIM_TRIGGERED:
            shown += " (+%d)" % (len(triggered) - TRIM_TRIGGERED)
        result["detail"] = shown
    else:
        result["status"] = "benar"
        result["detail"] = "tidak ada Skill yang cocok"
    return result


def evaluate_library(library):
    """Kembalikan (jumlah Skill, daftar grup)."""
    skills = skill_index.read_skills(library)
    groups = []
    for skill_dir, evals_file in run_evals.find_groups([library]):
        owner = os.path.basename(os.path.abspath(skill_dir))
        cases, error = run_evals.load_cases(evals_file)
        if error:
            groups.append({"skill": owner, "error": error, "cases": []})
            continue
        results = []
        for case in cases:
            if not isinstance(case, dict):
                continue
            if case.get("should_trigger") is None:
                continue
            results.append(evaluate_case(case, skills, owner))
        if results:
            groups.append({"skill": owner, "error": None, "cases": results})
    return skills, groups


# -------------------------------------------------------------------- laporan


def cmd_selection(args):
    library = args.library
    if not os.path.isdir(library):
        print("ERROR bukan direktori: %s" % library, file=sys.stderr)
        return 2

    skills, groups = evaluate_library(library)
    print("== Pustaka %s (%d Skill)" % (library, len(skills)))
    if not groups:
        print("   tidak ada kasus ber- should_trigger di evals/evals.json")
        return 0

    counts = {"benar": 0, "salah pilih": 0, "ikut terpicu": 0, "tidak terpicu": 0}
    total = 0
    errors = 0
    for group in groups:
        print("")
        print("== %s" % group["skill"])
        if group["error"]:
            errors += 1
            print("   [GAGAL] %s" % group["error"])
            continue
        for result in group["cases"]:
            total += 1
            counts[result["status"]] += 1
            flag = "true" if result["should_trigger"] else "false"
            print(
                "   [%s] %s  should_trigger=%s -> %s"
                % (LABEL[result["status"]], result["query_text"], flag, result["detail"])
            )

    print("")
    print("== Ringkasan")
    print(
        "   Skill: %d | kasus ber- should_trigger: %d | benar: %d | salah pilih: %d | "
        "ikut terpicu: %d | tidak terpicu: %d"
        % (
            len(skills),
            total,
            counts["benar"],
            counts["salah pilih"],
            counts["ikut terpicu"],
            counts["tidak terpicu"],
        )
    )
    findings = (total - counts["benar"]) + errors
    return 1 if findings else 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Uji pemilihan Skill dari deskripsi memakai kata kunci skill_index."
    )
    parser.add_argument("library", help="direktori pustaka yang berisi <nama>/SKILL.md")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_selection(args)


if __name__ == "__main__":
    sys.exit(main())
