"""Offline tests. From the repository root:

    uv run --with pytest --with-requirements skills/fandom-kb/requirements.txt pytest tests/
    uv run --with-requirements skills/fandom-kb/requirements.txt python tests/test_fandom_kb.py   # no pytest needed
"""
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "fandom-kb" / "scripts"))
sys.path.insert(0, str(HERE / "fixtures"))

import fandom_kb as fk  # noqa: E402
from sample_wiki import PAGES, FakeClient, to_xml_dump  # noqa: E402
from portable_wiki import PI_PAGES, PI_PROPS  # noqa: E402


def test_resolve():
    w = fk.resolve("battlenations")
    assert (w.slug, w.api) == ("battlenations", "https://battlenations.fandom.com/api.php")
    w = fk.resolve("https://onepiece.fandom.com/fr/wiki/Monkey_D._Luffy")
    assert (w.slug, w.lang, w.page, w.api) == ("onepiece-fr", "fr", "Monkey D. Luffy", "https://onepiece.fandom.com/fr/api.php")
    w = fk.resolve("battlenations.fandom.com/wiki/Heavy_Gunner")
    assert w.slug == "battlenations" and w.page == "Heavy Gunner"
    assert fk.resolve("minecraft", lang="de").base == "https://minecraft.fandom.com/de"
    assert fk.resolve("https://terraria.wiki.gg/wiki/Zenith").slug == "terraria-wiki-gg"


def test_parse_page():
    doc = fk.parse_wikitext(PAGES["Heavy Gunner"], "Heavy Gunner")
    box = doc["infoboxes"][0]
    assert box["template"] == "Infobox Unit"
    assert box["fields"]["type"] == "Infantry" and box["fields"]["cost"] == "1,200 Gold"
    assert doc["categories"] == ["Units", "Infantry"]
    assert "Raider" in doc["links"] and "Barracks" in doc["links"]
    assert doc["images"] == ["HeavyGunner_full.png|thumb"] or doc["images"][0].startswith("HeavyGunner_full.png")
    md = doc["markdown"]
    assert "**Heavy Gunner**" in md and "Patch notes" not in md and "NOTOC" not in md and "Navbox" not in md
    assert "| Machine Gun | 12-18 | 1-3 |" in md
    assert "- Strong against raiders." in md and "  - Keep him in the front row." in md
    assert [s["title"] for s in doc["sections"]] == ["Intro", "Attacks", "Strategy"]
    assert doc["summary"].startswith("The Heavy Gunner is a sturdy Infantry unit")


def test_data_templates_and_tabber():
    doc = fk.parse_wikitext(PAGES["Barracks"], "Barracks")
    assert [t["fields"]["level"] for t in doc["templates"]] == ["1", "2"]
    assert "- time: 4h" in doc["markdown"]
    raider = fk.parse_wikitext(PAGES["Raider"], "Raider")
    assert "**Rank 6**" in raider["markdown"] and "Medals" in raider["markdown"]


def test_numbers():
    assert fk.parse_number("1,200 Gold") == 1200
    assert fk.parse_number("2.5k") == 2500
    assert fk.parse_number("15%") == 15
    assert fk.parse_number("3,5") == 3.5
    assert fk.parse_number("Vehicle") is None


def _sync(root, client=None, **scope):
    client = client or FakeClient()
    wiki = fk.resolve("samplewiki")
    kb = fk.KB(root, wiki.slug)
    return fk.sync(kb, client, wiki, scope), client, wiki


def test_sync_incremental_and_queries():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        res, client, wiki = _sync(root)
        assert res["pages"] == 3 and res["downloaded"] == 3
        # infoboxes always; body/nested data templates once used on 2+ pages (Upgrade is on 1 page only)
        assert set(res["tables"]) == {"Infobox Unit", "Infobox Building", "WeaponBox", "AttackBox", "UnitRanks"}
        kb = fk.KB(root, "samplewiki")
        assert kb.find("HG")["title"] == "Heavy Gunner" and kb.find("heavy gunner")
        assert kb.meta["license"]["text"] == "CC BY-SA"
        assert (kb.dir / "pages" / "Heavy_Gunner.md").read_text().startswith("---\ntitle: \"Heavy Gunner\"")

        # second run: nothing changed → no content requests
        res2, client2, _ = _sync(root)
        assert res2["downloaded"] == 0 and client2.content_requests == 0
        # one page edited, one deleted
        c3 = FakeClient()
        c3.revs["Raider"] += 1
        del c3.pages["Barracks"]; del c3.revs["Barracks"]
        res3, _, _ = _sync(root, c3)
        assert res3["downloaded"] == 1 and res3["deleted"] == 1 and res3["pages"] == 2

        kb = fk.KB(root, "samplewiki")
        hits = fk.search(kb, "front row")
        assert hits and hits[0]["title"] == "Heavy Gunner"
        assert fk.search(kb, "HG")[0]["match"] == "title"
        cols, rows = fk.run_sql(kb, "SELECT title, cost, dodge FROM infobox_unit ORDER BY cost DESC")
        assert rows == [("Raider", 2500, 15), ("Heavy Gunner", 1200, 5)]


def test_profile_split_ranks():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        draft = fk.profile_init(kb, min_pages=2)
        assert "Infobox Unit" in draft and "split: /" in draft
        profile = {"templates": {"Infobox Unit": {"table": "units", "drop": ["image", "name"],
                                                  "fields": {"hp": {"type": "int", "split": "/"},
                                                             "cost": {"type": "number", "rename": "gold_cost"}}}}}
        kb.build_db(profile)
        cols, rows = fk.run_sql(kb, "SELECT title, gold_cost, hp_1, hp_6 FROM units ORDER BY hp_6 DESC")
        assert rows == [("Heavy Gunner", 1200, 40, 70), ("Raider", 2500, 30, 50)]
        assert "image" not in cols


def test_nested_templates_are_extracted():
    doc = fk.parse_wikitext(fk_page("Heavy Gunner"), "Heavy Gunner")
    weapon = [t for t in doc["templates"] if t["template"] == "WeaponBox"][0]
    attacks = [n for n in doc["nested"] if n["template"] == "AttackBox"]
    assert [a["fields"]["name"] for a in attacks] == ["Burst", "Suppressive Fire"]
    assert all(a["parent_idx"] == weapon["idx"] and a["parent_template"] == "WeaponBox" for a in attacks)
    assert [a["parent_field"] for a in attacks] == ["attack1", "attack2"]
    stun = [n for n in doc["nested"] if n["template"] == "Stun"][0]
    assert stun["parent_idx"] == attacks[1]["idx"] and stun["fields"] == {"chance": "25", "duration": "1"}
    assert "[AttackBox: name=Burst" in doc["markdown"]  # still readable inline


def test_data_templates_queryable_without_profile():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        cols, rows = fk.run_sql(kb, "SELECT title, maxdmg FROM attackbox ORDER BY maxdmg DESC LIMIT 1")
        assert rows == [("Raider", 24)]
        # nested rows join back to their parent template instance
        cols, rows = fk.run_sql(kb, """SELECT a.name, w.slot, a.parent_field FROM attackbox a
            JOIN weaponbox w ON w.title = a.title AND w.idx = a.parent_idx
            WHERE a.title = 'Heavy Gunner' ORDER BY a.idx""")
        assert rows == [("Burst", "primary", "attack1"), ("Suppressive Fire", "primary", "attack2")]
        # every template field, any template, in one long table (Upgrade has no wide table)
        cols, rows = fk.run_sql(kb, """SELECT value, num FROM template_values
            WHERE title = 'Barracks' AND template = 'Upgrade' AND field = 'cost' ORDER BY idx""")
        assert rows == [("500", 500), ("2,000", 2000)]
        cols, rows = fk.run_sql(kb, "SELECT value FROM template_values WHERE template = 'Stun' AND field = 'chance'")
        assert rows == [("25",)]


def test_categories_from_api():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        assert kb.index["Raider"]["categories"] == ["Units", "Vehicles", "Fast units"]
        assert "Pages with broken file links" not in kb.index["Heavy Gunner"]["categories"]
        assert kb.load_doc(kb.index["Heavy Gunner"])["categories"] == ["Units", "Infantry", "Tier 2"]
        assert 'categories: ["Units", "Vehicles", "Fast units"]' in (kb.dir / "pages" / "Raider.md").read_text()
        cols, rows = fk.run_sql(kb, "SELECT title FROM categories WHERE category = 'Tier 2'")
        assert rows == [("Heavy Gunner",)]


def test_profile_init_detects_semicolon_ranks():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        draft = fk.yaml.safe_load(fk.profile_init(kb, min_pages=2))
        ranks = draft["templates"]["UnitRanks"]["fields"]
        assert ranks["hp"]["split"] == ";" and ranks["hp"]["type"] == "number"
        assert "split" not in ranks["sp2"] and ranks["sp2"]["type"] == "number"
        assert draft["templates"]["Infobox Unit"]["fields"]["hp"]["split"] == "/"
        kb.build_db(draft)
        cols, rows = fk.run_sql(kb, "SELECT title, hp_1, hp_6 FROM unitranks ORDER BY hp_6 DESC")
        assert rows == [("Heavy Gunner", 40, 70), ("Raider", 30, 50)]


def test_schema_shows_common_text_values():
    import contextlib, io
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        vals = fk.column_values(kb)
        assert vals["infobox_unit"]["type"] == [("Infantry", 1), ("Vehicle", 1)]
        assert vals["attackbox"]["damagetype"] == [("Piercing", 2), ("Crushing", 1)]
        assert "name" not in vals["attackbox"]          # all distinct: not a filter column
        assert "mindmg" not in vals["attackbox"]        # numeric columns are skipped
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            fk.main(["--root", str(root), "schema", "samplewiki"])
        assert "damagetype: Piercing (2), Crushing (1)" in out.getvalue()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            fk.main(["--root", str(root), "schema", "samplewiki", "--json"])
        tables = {t["table"]: t for t in json.loads(out.getvalue())["sql_tables"]}
        assert tables["infobox_unit"]["values"]["type"] == [["Infantry", 1], ["Vehicle", 1]]


def test_script_declares_inline_dependencies():
    text = (HERE.parent / "skills" / "fandom-kb" / "scripts" / "fandom_kb.py").read_text()
    block = text.split("# /// script", 1)[1].split("# ///", 1)[0]
    reqs = (HERE.parent / "skills" / "fandom-kb" / "requirements.txt").read_text().split()
    assert all(r in block for r in reqs)


def test_plugin_version_matches_the_script():
    manifest = json.loads((HERE.parent / ".claude-plugin" / "plugin.json").read_text())
    assert manifest["version"] == fk.VERSION


def test_python_floor_is_the_same_everywhere():
    root = HERE.parent
    floors = {}
    for rel in ("skills/fandom-kb/scripts/fandom_kb.py", "tools/compat.py", "evals/run.py", "evals/grade.py"):
        m = re.search(r'^# requires-python = ">=(\d+\.\d+)"', (root / rel).read_text(), re.M)
        floors[rel] = m.group(1) if m else None
    assert len(set(floors.values())) == 1 and None not in floors.values(), floors
    assert f"Requires Python {floors['tools/compat.py']}+" in (root / "README.md").read_text()


def test_data_parser_function_is_a_template():
    # Wowpedia writes item stats as {{#data:Itemtip|...}} instead of a plain template call
    text = "{{#data:Itemtip\n|name=Ashkandi\n|quality=epic\n|slot=Two-Hand\n|dmglow=6\n|dmghigh=10\n}}\nA sword."
    doc = fk.parse_wikitext(text, "Ashkandi")
    assert doc["infoboxes"] == [{"template": "Itemtip", "idx": 0,
                                 "fields": {"name": "Ashkandi", "quality": "epic", "slot": "Two-Hand", "dmglow": "6", "dmghigh": "10"}}]
    assert fk.parse_wikitext("{{#if:x|yes}} ok", "T")["markdown"] == "ok"  # other parser functions still skipped


def test_portable_infobox_from_page_props():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        res, client, _ = _sync(root, FakeClient(pages=PI_PAGES, redirects={}, pageprops=PI_PROPS))
        assert client.content_requests == 2  # page props come with the content (+1 category continuation)
        kb = fk.KB(root, "samplewiki")

        rifle = kb.load_doc(kb.index["Pulse Rifle"])
        box = rifle["infoboxes"][0]
        assert box["template"] == "WeaponInfoboxAutomatic" and box["source"] == "portable"
        assert box["fields"] == {"Class": "Rifle", "Mastery": "3", "Impact": "Impact 7.9",
                                 "SellPrice": "5,000", "Spread": "3.50°\n(2.00° min)"}
        assert "| Mastery | 3 |" in (kb.dir / "pages" / "Pulse_Rifle.md").read_text()

        ana = kb.load_doc(kb.index["Ana"])
        assert [b["template"] for b in ana["infoboxes"]] == ["Personaje"]       # matched by shared field names
        assert ana["infoboxes"][0]["fields"] == {"nombre": "Ana", "raza": "Saiyan", "edad": "30",
                                                 "altura": "1,70 m", "ki": "9,000"}  # wikitext + rendered-only fields
        assert [t["template"] for t in ana["templates"]] == ["Quote box"]      # demoted, not an infobox

        cols, rows = fk.run_sql(kb, "SELECT title, mastery, sellprice FROM weaponinfoboxautomatic")
        assert rows == [("Pulse Rifle", 3, 5000)]
        cols, rows = fk.run_sql(kb, "SELECT nombre, ki FROM personaje")
        assert rows == [("Ana", 9000)]


def test_without_page_props_the_wikitext_guess_still_applies():
    doc = fk.parse_wikitext(PI_PAGES["Ana"], "Ana")
    assert [b["template"] for b in doc["infoboxes"]] == ["Quote box", "Personaje"]
    assert fk.parse_wikitext(PI_PAGES["Pulse Rifle"], "Pulse Rifle")["infoboxes"] == []


def test_portable_infobox_drawn_by_lua_module_is_named_after_it():
    props = [{"data": [{"type": "data", "data": {"source": "hp", "label": "HP", "value": "120"}}]}]
    doc = fk.parse_wikitext("{{#invoke:Infobox character|main}}\nText.", "X", portable=props)
    assert doc["infoboxes"] == [{"template": "Infobox character", "fields": {"hp": "120"}, "idx": 0, "source": "portable"}]
    doc = fk.parse_wikitext("{{PvPItem}}\n{{ModBox}}\nText.", "X", portable=props)
    assert doc["infoboxes"][0]["template"] == "ModBox"  # CamelCase "...Box" counts as an infobox name
    doc = fk.parse_wikitext("Just text.", "X", portable=props + props)
    assert len(doc["infoboxes"]) == 1  # identical boxes drawn twice are kept once
    assert doc["infoboxes"][0]["template"] == "Infobox"  # nothing to match: generic name


def test_unclosed_list_tags_do_not_break_templates():
    # MediaWiki accepts <li> without </li>; mwparserfromhell then gives up on the whole template
    text = "{{Fusion\n|nombre = Celia\n|fusionados = <li>[[Cell]]<li>[[Zarbon]]\n|raza = Bio\n|edad = 3\n}}\nTexto."
    doc = fk.parse_wikitext(text, "Celia")
    assert doc["infoboxes"][0]["template"] == "Fusion"
    assert doc["infoboxes"][0]["fields"]["raza"] == "Bio" and "Cell" in doc["infoboxes"][0]["fields"]["fusionados"]
    assert "{{" not in doc["markdown"] and doc["markdown"] == "Texto."
    ok = fk.parse_wikitext("<ul><li>a</li><li>b</li></ul>", "T")["markdown"]
    assert ok == "- a\n- b"  # well-formed lists are left alone


def test_portable_link_placeholders_fall_back_to_wikitext():
    # Fandom stores interwiki links in the page property as placeholders: "<!--IWLINK'" 11-->"
    text = "{{Character Infobox\n|name = Gojo\n|voice = [[Wikipedia:Yuichi Nakamura (voice actor)|Yuichi Nakamura]]\n}}"
    props = [{"data": [
        {"type": "data", "data": {"source": "name", "label": "Name", "value": "Gojo"}},
        {"type": "data", "data": {"source": "voice", "label": "Voice", "value": "<!--IWLINK'\" 11--><br><!--IWLINK'\" 12--> (Child)"}},
        {"type": "data", "data": {"source": "eng", "label": "English", "value": "<!--IWLINK'\" 13-->"}},
    ]}]
    box = fk.parse_wikitext(text, "Gojo", portable=props)["infoboxes"][0]
    assert box["fields"]["voice"] == "Yuichi Nakamura"   # wikitext value, not "(Child)"
    assert "eng" not in box["fields"]                    # nothing but a placeholder: dropped


def test_rank_lists_get_columns_automatically():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        cols, rows = fk.run_sql(kb, "SELECT title, hp, hp_1, hp_6, hp_last, armor_last FROM unitranks ORDER BY hp_last DESC")
        assert rows == [("Heavy Gunner", "40; 46; 52; 58; 64; 70", 40, 70, 70, 10), ("Raider", "30; 34; 38; 42; 46; 50", 30, 50, 50, 30)]
        cols, rows = fk.run_sql(kb, "SELECT hp_1, hp_last FROM infobox_unit ORDER BY hp_last DESC")  # "40 / 46 / ..." too
        assert rows == [(40, 70), (30, 50)]


def test_reparse_rebuilds_pages_offline():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root, FakeClient(pages={**PAGES, **PI_PAGES}, pageprops=PI_PROPS))
        kb = fk.KB(root, "samplewiki")
        doc_path = kb.dir / "pages" / "Heavy_Gunner.json"
        old = json.loads(doc_path.read_text())
        old.pop("nested")  # what a KB built by an older version looks like
        doc_path.write_text(json.dumps(old))
        fk.main(["--root", str(root), "build-db", "samplewiki", "--reparse"])
        kb = fk.KB(root, "samplewiki")
        doc = kb.load_doc(kb.index["Heavy Gunner"])
        assert sorted(n["template"] for n in doc["nested"]) == ["AttackBox", "AttackBox", "Stun"]
        assert doc["categories"] == ["Units", "Infantry", "Tier 2"]             # API categories kept
        assert kb.load_doc(kb.index["Pulse Rifle"])["infoboxes"][0]["source"] == "portable"  # saved page props reused
        assert kb.index["Raider"]["url"] == "https://samplewiki.fandom.com/wiki/Raider"


GADGET_PAGES = {
    "Alpha": "{{Infobox Gadget\n|title=Chief\n|url=docs/alpha\n|idx=7\n|Max HP=10\n|max_hp=20\n|cost=5\n}}\nAlpha text.",
    "Beta": "{{Infobox Gadget\n|max_hp=40\n|Max HP=30\n|title=Scout\n|cost=6\n}}\nBeta text.",
}


def test_fields_named_like_fixed_columns_are_kept():
    # an infobox field called title, url or idx must not vanish behind the fixed columns of the table
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root, FakeClient(pages=GADGET_PAGES, redirects={}))
        kb = fk.KB(root, "samplewiki")
        cols, rows = fk.run_sql(kb, "SELECT title, url, idx, title_field, url_field, idx_field FROM infobox_gadget ORDER BY title")
        assert rows == [("Alpha", "https://samplewiki.fandom.com/wiki/Alpha", 0, "Chief", "docs/alpha", 7),
                        ("Beta", "https://samplewiki.fandom.com/wiki/Beta", 0, "Scout", None, None)]
        # "Max HP" and "max_hp" are the same SQL identifier: the second key seen gets a numeric suffix, the same one on every page
        cols, rows = fk.run_sql(kb, "SELECT title, max_hp, max_hp_2 FROM infobox_gadget ORDER BY title")
        assert rows == [("Alpha", 10, 20), ("Beta", 30, 40)]
        columns = json.loads(fk.run_sql(kb, "SELECT columns FROM template_tables WHERE table_name = 'infobox_gadget'")[1][0][0])
        assert list(columns) == ["title_field", "url_field", "idx_field", "max_hp", "max_hp_2", "cost"]
        # the CSV export keeps the page title in `title` and renames the field instead of overwriting it
        out = root / "gadgets.csv"
        fk.main(["--root", str(root), "export", "samplewiki", "--template", "Infobox Gadget", "-o", str(out)])
        import csv
        with open(out, encoding="utf-8", newline="") as f:
            table = list(csv.DictReader(f))
        assert list(table[0]) == ["title", "url", "title_field", "url_field", "idx", "Max HP", "max_hp", "cost"]
        assert [(r["title"], r["title_field"]) for r in table] == [("Alpha", "Chief"), ("Beta", "Scout")]


def test_sql_and_schema_work_when_the_path_has_uri_characters():
    # "#", "?" and "%" are special in a sqlite file: URI and must be escaped
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "kbs #1 ?x %41"
        root.mkdir()
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        cols, rows = fk.run_sql(kb, "SELECT title FROM infobox_unit ORDER BY title")
        assert rows == [("Heavy Gunner",), ("Raider",)]
        assert fk.column_values(kb)["infobox_unit"]["type"] == [("Infantry", 1), ("Vehicle", 1)]
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            fk.main(["--root", str(root), "schema", "samplewiki"])
        assert "infobox_unit" in out.getvalue()


def test_search_without_a_searchable_term_matches_nothing():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        for q in ("???", "  ", "-- *", ""):
            assert fk.search(kb, q) == []                # with the FTS index
        (kb.dir / "kb.sqlite").unlink()
        for q in ("???", "  ", "-- *", ""):
            assert fk.search(kb, q) == []                # and in the substring-scan fallback
        assert fk.search(kb, "front row")[0]["title"] == "Heavy Gunner"


def test_search_scan_skips_pages_whose_file_is_gone():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root)
        kb = fk.KB(root, "samplewiki")
        (kb.dir / "kb.sqlite").unlink()
        (kb.pages / "Raider.md").unlink()
        assert [h["title"] for h in fk.search(kb, "unit")] == ["Heavy Gunner"]
        assert fk.search(kb, "raider fast") == []


def test_numbers_inside_text_get_a_numeric_column():
    rows = [("A", "u", i, (None, None, None), {"total": v, "name": n, "born": b})
            for i, (v, n, b) in enumerate([("1,620 (48.15% Slash)", "Exergis", "December 7, 1989"),
                                           ("760 (100.00% Heat)", "Felarx", "March 20, 2003"),
                                           ("1,560 (80.00% Slash)", "Tigris Prime", "1989")])]
    fk.add_number_columns(rows)
    assert [f["total_num"] for *_, f in rows] == [1620, 760, 1560]
    assert all("name_num" not in f and "born_num" not in f for *_, f in rows)  # text and dates left alone
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        _sync(root, FakeClient(pages=PI_PAGES, redirects={}, pageprops=PI_PROPS))
        kb = fk.KB(root, "samplewiki")
        cols, rows = fk.run_sql(kb, "SELECT * FROM weaponinfoboxautomatic")
        assert "impact_num" not in cols and "spread_num" in cols  # "Impact 7.9" starts with a word; "3.50°…" a number


def fk_page(title):
    return PAGES[title]


def test_category_scope():
    with tempfile.TemporaryDirectory() as d:
        res, _, _ = _sync(Path(d), categories=["Buildings"])
        assert res["pages"] == 1


def test_import_dump():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        dump = root / "dump.xml"
        dump.write_text(to_xml_dump(), encoding="utf-8")
        fk.main(["--root", str(root), "import", str(dump)])
        kb = fk.KB(root, "samplewiki")
        assert len(kb.index) == 3 and kb.aliases["HG"] == "Heavy Gunner"
        assert kb.index["Raider"]["url"] == "https://samplewiki.fandom.com/wiki/Raider"


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
