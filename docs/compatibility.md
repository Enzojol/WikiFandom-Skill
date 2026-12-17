# Compatibility scorecard

Generated 2026-12-17 by `uv run tools/compat.py` (fandom-kb 0.1.1): 20 random articles per wiki, full pipeline (fetch, parse, build SQLite).

| wiki | pages | has_box | infobox | recall | wikitext_only | portable | guessed | unnamed | numeric | leak | tables | invoke | wikitable | bare | top | missed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| battlenations | 20 | 70 | 70 | 100 | 70 | 0 | 70 | 0 | 60 | 0 | 9 | 0 | 15 | 15 | UnitInfobox, Infobox/NPC, BuildingInfoBox |  |
| wow | 20 | 100 | 100 | 100 | 100 | 0 | 100 | 0 | 20 | 0 | 7 | 0 | 5 | 0 | Npcbox, Itemtip, Questbox |  |
| warframe | 20 | 75 | 75 | 100 | 40 | 60 | 15 | 2 | 26 | 0 | 9 | 5 | 40 | 25 | ModBox, AbilityU10.3, Avionic |  |
| leagueoflegends | 20 | 55 | 50 | 91 | 35 | 50 | 0 | 0 | 7 | 10 | 9 | 15 | 30 | 45 | Card infobox, Champion bio, TFT trait infobox | Ornn/LoL |
| genshin-impact | 20 | 95 | 95 | 100 | 95 | 70 | 25 | 0 | 16 | 0 | 20 | 0 | 15 | 0 | Tutorial, Miliastra Wonderland Cosmetic Component Infobox, Soundtrack Infobox |  |
| eldenring | 20 | 85 | 85 | 100 | 85 | 85 | 0 | 0 | 45 | 0 | 7 | 0 | 5 | 15 | Infobox Item, Infobox Armor, Infobox Dungeon |  |
| minecraft | 20 | 50 | 50 | 100 | 45 | 45 | 5 | 0 | 11 | 0 | 12 | 0 | 20 | 35 | Version nav, Entity, Structure |  |
| fallout | 20 | 70 | 70 | 100 | 70 | 70 | 0 | 0 | 9 | 0 | 13 | 0 | 25 | 25 | Infobox character, Infobox person, Infobox perk |  |
| witcher | 20 | 95 | 95 | 100 | 95 | 95 | 0 | 0 | 12 | 0 | 10 | 0 | 0 | 5 | Infobox Item3, Infobox Character, Infobox Location |  |
| residentevil | 20 | 80 | 80 | 100 | 80 | 80 | 0 | 0 | 2 | 0 | 9 | 0 | 10 | 20 | Infobox item, Infobox award, Infobox character |  |
| pokemon | 20 | 50 | 50 | 100 | 50 | 50 | 0 | 0 | 12 | 0 | 8 | 0 | 5 | 40 | TCGCardBox, CharacterPokémonBox, CharacterBox |  |
| zelda | 20 | 95 | 95 | 100 | 95 | 80 | 15 | 0 | 9 | 0 | 13 | 0 | 5 | 5 | Infobox Item, Infobox Location, Infobox Character |  |
| finalfantasy | 20 | 60 | 60 | 100 | 60 | 60 | 0 | 0 | 29 | 0 | 7 | 5 | 15 | 40 | Infobox enemy, Infobox ability, Infobox quest |  |
| darksouls | 20 | 100 | 95 | 95 | 85 | 70 | 25 | 0 | 61 | 0 | 13 | 0 | 5 | 5 | DaSIIArmor, DaSIIExtendedWeapon, DaSIIEnemy | Stunlock |
| hollowknight | 20 | 90 | 90 | 100 | 85 | 75 | 15 | 18 | 9 | 0 | 16 | 0 | 10 | 10 | Infobox, HK Infobox Enemy, HK Infobox Boss |  |
| onepiece | 20 | 100 | 100 | 100 | 100 | 100 | 0 | 0 | 20 | 0 | 8 | 0 | 35 | 0 | Chapter Box, Char Box, Episode Box |  |
| naruto | 20 | 85 | 75 | 88 | 75 | 75 | 0 | 0 | 1 | 0 | 3 | 0 | 0 | 25 | Infobox/Jutsu, Infobox/Naruto/Chapter, Infobox/Naruto/Episode | Hōki (Takumi), Amayo |
| jujutsu-kaisen | 20 | 85 | 85 | 100 | 85 | 85 | 0 | 0 | 7 | 0 | 9 | 0 | 20 | 5 | Chapter Infobox, Technique Infobox, Character Infobox |  |
| attackontitan | 20 | 85 | 85 | 100 | 85 | 65 | 20 | 1 | 10 | 0 | 12 | 0 | 0 | 5 | Infobox character, Media icons, Infobox song |  |
| dragonball | 20 | 80 | 80 | 100 | 80 | 80 | 0 | 0 | 4 | 0 | 9 | 0 | 10 | 20 | Character Infobox, Infobox Technique, EpisodeInfobox |  |
| starwars | 20 | 75 | 75 | 100 | 75 | 75 | 0 | 0 | 0 | 0 | 9 | 0 | 5 | 25 | Character, Battle, CelestialBody |  |
| marvel | 20 | 95 | 95 | 100 | 95 | 65 | 30 | 0 | 2 | 0 | 10 | 0 | 0 | 0 | Marvel Database:Character Template, Marvel Database:Comic Template, Marvel Database:Reality Template |  |
| dc | 20 | 95 | 95 | 100 | 95 | 95 | 0 | 1 | 9 | 0 | 8 | 0 | 0 | 0 | DC Database:Comic Template, DC Database:Character Template, DC Database:Organization Template |  |
| harrypotter | 20 | 80 | 80 | 100 | 80 | 80 | 0 | 0 | 1 | 0 | 9 | 0 | 5 | 20 | Individual infobox, Actor infobox, Location infobox |  |
| lotr | 20 | 35 | 35 | 100 | 35 | 35 | 0 | 0 | 3 | 0 | 7 | 0 | 25 | 65 | Infobox Person Dwarves, Infobox Person Men Gondor, Infobox Person Men Rohan |  |
| strangerthings | 20 | 95 | 85 | 89 | 80 | 85 | 0 | 0 | 8 | 0 | 10 | 0 | 40 | 15 | Actor, Character, Comic series | 2020, 2026 |
| simpsons | 20 | 40 | 40 | 100 | 40 | 40 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 60 | Character, Book2, Comics |  |
| disney | 20 | 100 | 100 | 100 | 100 | 100 | 0 | 0 | 2 | 0 | 7 | 0 | 0 | 0 | Episode, Infobox character, Infobox Disney ride |  |
| onepiece-fr | 20 | 100 | 100 | 100 | 95 | 100 | 0 | 0 | 18 | 0 | 12 | 0 | 10 | 0 | Char box, Episode Box, Chapitre Box |  |
| dragonball-es | 20 | 85 | 85 | 100 | 85 | 85 | 0 | 0 | 7 | 2 | 9 | 0 | 5 | 15 | Técnica, Episodio, Objeto |  |
| harrypotter-de | 20 | 60 | 60 | 100 | 60 | 10 | 50 | 0 | 0 | 0 | 10 | 0 | 0 | 40 | Charakterinfobox Hufflepuff, Nachfolger Box, Infobox Örtlichkeit |  |
| dragonball-ja | 20 | 40 | 40 | 100 | 40 | 15 | 25 | 0 | 0 | 0 | 6 | 0 | 5 | 60 | Infobox Character, コンピュータゲーム, Infobox animanga/Header |  |
| naruto-ru | 20 | 95 | 95 | 100 | 95 | 95 | 0 | 0 | 4 | 0 | 6 | 0 | 5 | 5 | Персонаж, Инфобокс/Дзюцу, Инфобокс/Манга |  |

**Average** over 33 wikis: recall 99% (pages showing an infobox 79%, extracted 78%), wikitext only 75%, portable 66%, numeric 13%, leak 0%.

## Known limits

- Fandom truncates the infobox page property at 64 KB; such pages fall back to the wikitext guess.
- Portable infoboxes drawn by sub-templates match no template call: they land in a generic `infobox` table (`unnamed`).
- XML dumps carry no page properties: `kb import` always uses the wikitext guess.
- Infoboxes built from data stored elsewhere, without a portable infobox (Naruto: `{{Infobox}}` with no parameters), are missed: reading the rendered HTML would catch them.
- `bare` pages are often stubs, lists or disambiguations; `wikitable` and `invoke` show data not yet in SQL.

## Columns

| column | meaning |
|---|---|
| pages | random articles fetched |
| has_box | % of pages that show an infobox: extracted ones + missed ones (the wiki's rendered HTML has an infobox) |
| infobox | % of pages with at least one infobox extracted |
| recall | extracted / pages that show an infobox: **the number that matters** (the rest of the pages have no infobox to find) |
| wikitext_only | same, if the infobox were only guessed from wikitext (what fandom-kb did before reading portable infoboxes) |
| portable | % of pages whose infobox came from Fandom's rendered portable infobox (page property) |
| guessed | % of pages whose infobox was guessed from wikitext (no portable infobox on the page) |
| unnamed | portable infoboxes that matched no template call (table falls back to `infobox`) |
| numeric | % of infobox values that parse as numbers |
| leak | % of infobox values still containing markup (`{{`, `[[`, `<`, table syntax): should be ~0 |
| tables | SQL tables built from this sample |
| invoke | % of pages calling a Lua module (`#invoke`): data may live in `Module:` pages |
| wikitable | % of pages with a wikitable: data the SQL tables don't capture yet |
| bare | % of pages with no infobox and no data template (prose, lists, stubs) |
| top | most common infobox templates |
| missed | a few pages that show an infobox we didn't extract |
