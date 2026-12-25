# Changelog

## [Unreleased]

### Fixed
- A build of `kb.sqlite` that is killed (timeout, `SIGKILL`, power cut) leaves its temp file in the KB folder, up to the size of the database. The next build deletes the temp files untouched for over an hour.

## [0.2.0] (2026-12-18)

### Fixed
- Stored data changes. Run `kb build-db <wiki> --reparse` on an existing knowledge base to get them (no download needed; `kb` is `fandom_kb.py`).
  - A bare URL in an infobox field (`|website=https://example.org/a`) is kept. It was stored as an empty value.
  - A per-rank column such as `Max HP=70; 85; 105` no longer loses ranks when another key of the table already has the generated name (`max_hp=20` is stored as `max_hp_2`). The generated column takes a suffix instead (`max_hp_2_r2`), and so does `<col>_num` when a column of that name exists.
  - Keys in other scripts keep their name as a column (`体力`, `Здоровье`, `ステータス`) instead of collapsing to `x`; accents on Latin letters are still dropped (`Défense` is `defense`). `ß`, `ø` and `ł` are now kept as written. Quote such names in SQL: `SELECT "体力" FROM ...`.
- `kb sql` refuses anything that writes, `ATTACH` and `PRAGMA` other than `table_info`, and stops a query after 20 seconds (`--timeout` changes it) with a message that says so.
- A second `fetch`, `import` or `build-db` on the same wiki while one is running stops with a message instead of writing the same files (macOS and Linux; Windows has no lock). `profile-init` takes the same lock when it writes the profile.
- `kb sql` and `kb schema` on a knowledge base without `kb.sqlite` build it, and so does `build-db`: each build now writes to a temp file of its own in the KB folder and renames it into place, so two builds at once no longer share one file.

### Changed
- `kb show` and `kb search` print wiki text between two delimiter lines that name it untrusted wiki content and give its source URL. Both lines carry a random id chosen for each call, and the delimiter words are removed from the wiki text, also when spelled with lookalike letters from other scripts (Cyrillic, Greek, full-width) or split by invisible characters. This marks wiki text for the model; it does not make following it safe. Not fenced: `--json` on either command, `kb sql`, `kb schema`, `kb export`, and `SKILL.md` and `references/cli.md` say so.
- `SKILL.md` is about half as long (500 words or fewer; a CI test holds it at or under 500). It keeps the workflow, a Gotchas list drawn from the eval misses and the rules; fetch scoping and the SQL column rules moved to `references/cli.md`, profiles to `references/profiles.md`, each linked from the step that needs it.
- Evals: `evals/triggers.yaml` checks when the skill loads (5 prompts that should trigger it, 5 that should not, and 3 held-out near misses written after the description was fixed, reported apart because the first 10 were written while it was being tuned), and an `injection` question checks that orders planted in a wiki page are ignored. `grade.py` reports trigger accuracy apart from the answer scores.
- `docs/compatibility.md` is regenerated with 0.1.1 and covers 33 wikis (a Japanese and a Russian one added); recall on pages that show an infobox is 99%.
- The description of `SKILL.md` ends with "Not for Wikipedia or general trivia.": a Wikipedia question loaded the skill in 3 of 3 trigger runs before, and 0 of 3 after.
- Evals: `evals/aggregate.py` combines several graded runs into one report (mean, lowest and highest run) and checks the skill arm against an earlier run. The v4 results are in `evals/results/2026-12-17-v4/` (skill 98%, web only 82%, three runs). The README now shows these numbers instead of the single run of 2026-11-24 (62% and 98%).
- Profiles for `battlenations`, `jujutsu-kaisen` and `warframe` ship in `skills/fandom-kb/profiles/`: friendlier table names (`units` instead of `unitinfobox`, `chapters` instead of `chapter_infobox`, `weapons` instead of `weaponinfoboxautomatic`) and no image columns for the main data templates. This changes the SQL table names of those wikis: an existing knowledge base keeps the old ones until `kb build-db <wiki>` is run (no download needed), and `kb schema <wiki>` lists the new ones. Three eval runs with and without the profiles gave the same answers within the run-to-run spread (`evals/results/2026-12-17-v4-profiles/`).
- CI prints test coverage, runs `ruff check`, and pins its actions by commit SHA.
- New tests check that `plugin.json`, `VERSION` in `fandom_kb.py` and the top CHANGELOG heading agree, the `SKILL.md` frontmatter and size, and the schema of `evals/*.yaml`. The CHANGELOG headings link to GitHub compare pages.

## [0.1.1] (2026-12-09)

### Fixed
- An infobox field named `title`, `url` or `idx` is no longer lost: it is stored as `title_field`, `url_field` or `idx_field`. Two keys that give the same column name (`Max HP`, `max_hp`) become `max_hp` and `max_hp_2`. `kb export` keeps the page title in `title` instead of overwriting it. Run `kb build-db <wiki>` to rebuild an existing knowledge base with these columns.
- `kb sql` and `kb schema` work when the path of the knowledge base contains `#`, `?` or `%`.
- `kb search` returns nothing for a query without any word character (`???`) instead of every page, and the scan fallback skips pages whose `.md` file is missing.
- The install line and the User-Agent use the repository's new name, `Enzojol/WikiFandom-Skill`.

### Changed
- Python 3.11 or newer is required (was 3.9). 3.9 and 3.10 are past end of life, and the current `mwparserfromhell` needs 3.11.
- The offline tests run in GitHub Actions on Python 3.11 and 3.15, and the README gives a test command that works from a fresh clone with uv.
- The README links the eval run behind its numbers (`evals/results/2026-11-24-v3/`); `evals/README.md` marks the two earlier runs as earlier iterations.

## 0.1.0

First public version: fetch a Fandom or MediaWiki wiki (or import an XML dump) into Markdown pages and a SQLite knowledge base, with full-text search, one SQL table per infobox and data template, and profiles.
Ships as the `fandom-kb` Claude Code plugin, with evals that compare answers with and without the skill.

[Unreleased]: https://github.com/Enzojol/WikiFandom-Skill/compare/v0.2.0...main
[0.2.0]: https://github.com/Enzojol/WikiFandom-Skill/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/Enzojol/WikiFandom-Skill/releases/tag/v0.1.1
