# Changelog

## 0.1.1 (2026-12-09)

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
