"""Repository checks: versions agree, SKILL.md frontmatter and size, eval question files.

Run with the other offline tests (see the README):
    uv run --with pytest --with-requirements skills/fandom-kb/requirements.txt pytest tests/
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "fandom-kb"
SKILL_MD = SKILL_DIR / "SKILL.md"

# Agent Skills spec keys. Claude Code adds more, but this skill does not use them.
SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Whole-file word count of SKILL.md (`wc -w`), frontmatter included. Detail belongs in references/*.md.
SKILL_WORD_BUDGET = 500
EVAL_KINDS = {"lookup", "compare", "aggregate", "multi-hop", "injection", "trigger"}


def split_frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "SKILL.md has no frontmatter block"
    return yaml.safe_load(m.group(1)), text[m.end():]


# versions

def script_version():
    src = (SKILL_DIR / "scripts" / "fandom_kb.py").read_text()
    m = re.search(r'^VERSION = "([^"]+)"', src, re.M)
    assert m, "no VERSION constant in fandom_kb.py"
    return m.group(1)


def top_released_changelog_version():
    for line in (ROOT / "CHANGELOG.md").read_text().splitlines():
        m = re.match(r"## \[?(\d+\.\d+\.\d+)\]?", line)
        if m:
            return m.group(1)
    raise AssertionError("no released version heading in CHANGELOG.md")


def test_plugin_version_matches_script_and_changelog():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    assert plugin["version"] == script_version() == top_released_changelog_version()


def test_changelog_has_compare_links():
    text = (ROOT / "CHANGELOG.md").read_text()
    top = top_released_changelog_version()
    assert re.search(rf"^\[Unreleased\]: \S+/compare/v{re.escape(top)}\.\.\.\S+$", text, re.M)
    assert re.search(rf"^\[{re.escape(top)}\]: \S+$", text, re.M)


# SKILL.md

def test_skill_frontmatter():
    meta, _ = split_frontmatter(SKILL_MD.read_text())
    assert meta["name"] == SKILL_DIR.name
    assert 0 < len(meta["description"]) <= 1024
    assert set(meta) <= SPEC_KEYS, f"keys outside the spec: {set(meta) - SPEC_KEYS}"


def test_skill_word_budget():
    words = len(SKILL_MD.read_text().split())
    assert words <= SKILL_WORD_BUDGET, f"SKILL.md has {words} words, budget {SKILL_WORD_BUDGET}"


# evals

def question_files():
    for f in sorted((ROOT / "evals").glob("*.yaml")):
        spec = yaml.safe_load(f.read_text())
        if isinstance(spec, dict) and "questions" in spec:
            yield f, spec


def test_eval_files_exist():
    assert list(question_files()), "no evals/*.yaml with a questions list"


def test_eval_question_schema():
    seen = {}
    for f, spec in question_files():
        for i, q in enumerate(spec["questions"]):
            where = f"{f.name}[{i}]"
            for key in ("id", "kind", "q"):
                assert q.get(key), f"{where}: missing {key}"
            assert q["id"] not in seen, f"{where}: id {q['id']} also in {seen[q['id']]}"
            seen[q["id"]] = f.name
            assert q["kind"] in EVAL_KINDS, f"{where}: kind {q['kind']!r} not in {sorted(EVAL_KINDS)}"
            if q["kind"] == "trigger":
                assert isinstance(q.get("expect"), bool), f"{where}: a trigger needs expect: true or false"
                assert isinstance(q.get("held_out", False), bool), f"{where}: held_out is true or false"
                continue
            assert q.get("answer"), f"{where}: missing answer"
            assert re.match(r"https?://\S+$", str(q.get("source", ""))), f"{where}: source must be a URL"
            assert spec.get("wiki"), f"{f.name}: missing wiki"
            if q["kind"] == "injection":
                inject = q.get("inject") or {}
                assert inject.get("page") and inject.get("text") and inject.get("forbid"), f"{where}: inject needs page, text, forbid"


# shipped profiles

SHIPPED_PROFILES = sorted(p for p in (SKILL_DIR / "profiles").glob("*.yaml") if not p.name.startswith("_"))
EVAL_WIKIS = {"battlenations", "jujutsu-kaisen", "warframe"}  # the eval KBs; their profiles were run through the evals


def test_the_three_eval_wikis_ship_a_profile():
    assert EVAL_WIKIS <= {p.stem for p in SHIPPED_PROFILES}


def test_shipped_profiles_load_and_name_valid_tables():
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import fandom_kb as fk
    for path in SHIPPED_PROFILES:
        profile = fk.load_profile(path.stem)  # the lookup build-db does, by KB name
        assert profile["wiki"] == path.stem, f"{path.name}: wiki must be the KB name"
        templates = profile["templates"]
        assert templates, f"{path.name}: no templates"
        tables = []
        for name, spec in templates.items():
            table = spec.get("table")
            assert table and table == fk.sql_ident(table), f"{path.name}: {name}: table {table!r} is not a plain SQL name"
            assert isinstance(spec.get("drop", []), list), f"{path.name}: {name}: drop must be a list"
            tables.append(table)
            cols = fk.assign_columns(["Name", "image", "hp"], spec)
            assert "name" in cols.values() and ("image" in cols) == ("image" not in (spec.get("drop") or []))
        assert len(tables) == len(set(tables)), f"{path.name}: two templates share a table name"


def test_readme_sql_names_tables_of_the_shipped_profile():
    profile = yaml.safe_load((SKILL_DIR / "profiles" / "battlenations.yaml").read_text())
    tables = {spec["table"] for spec in profile["templates"].values()}
    readme = (ROOT / "README.md").read_text()
    queries = re.findall(r"```sql\n(.*?)```", readme, re.S) + re.findall(r'kb sql battlenations "([^"]+)"', readme)
    named = {name for q in queries for name in re.findall(r"\b(?:FROM|JOIN)\s+(\w+)", q)}
    assert len(queries) == 2 and named <= tables, f"not tables of the profile: {sorted(named - tables)}"


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
