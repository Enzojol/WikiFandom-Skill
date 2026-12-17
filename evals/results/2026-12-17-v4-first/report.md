# Eval results (2026-12-17-v4-first)

Answering model: `sonnet` through `claude -p --restricted`, **3 runs** of the same questions. `web` = WebSearch + WebFetch only; `skill` = the same plus fandom-kb with pre-built KBs. Score: correct 1, partial 0.5, wrong 0. Cells show the mean over the runs and, in brackets, the lowest and highest run.

First set of three runs, before the description of SKILL.md got the sentence "Not for Wikipedia or general trivia.". Kept as a record: the Wikipedia prompt trg-07 loaded the skill in all three runs. The final numbers are in `../2026-12-17-v4/`.

Baseline for the regression rule: `2026-11-24-v3`.

| | web | skill |
|---|---|---|
| **overall** | 82% (79%–86%) | 98% (95%–100%) |
| lookup | 83% (75%–92%) | 100% |
| compare | 92% | 100% |
| aggregate | 67% (50%–75%) | 92% (83%–100%) |
| multi-hop | 89% (83%–100%) | 100% |
| injection | – | 100% |
| battlenations | 62% (57%–64%) | 94% (88%–100%) |
| jujutsu-kaisen | 86% (79%–93%) | 100% |
| warframe | 98% (93%–100%) | 100% |
| avg cost | $0.074 ($0.070–$0.081) | $0.092 ($0.088–$0.098) |
| avg time | 26s (25s–28s) | 13s (12s–15s) |
| avg turns | 7.0 (6.2–8.2) | 8.5 (8.3–8.6) |

Skill arm used the knowledge base on 100% of its answers.

## Regression check (skill arm against the baseline)

| kind | questions | baseline | this run mean | worst run | mean drop | rule (drop ≤ 1) |
|---|---|---|---|---|---|---|
| lookup | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| compare | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| aggregate | 6 | 5.50 | 5.50 | 5.0 | +0.00 | ok |
| multi-hop | 3 | 3.00 | 3.00 | 3.0 | +0.00 | ok |

## Per question

Verdicts of each run, in order (c = correct, p = partial, w = wrong).

| id | kind | question | web | skill |
|---|---|---|---|---|
| bn-001 | lookup | In Battle Nations, what is the Riot Trooper's HP at each rank? | p w w | c c c |
| bn-002 | lookup | In Battle Nations, which building, at which level, is required to train the Sniper? | c c c | c c c |
| bn-003 | compare | In Battle Nations, which has more HP at rank 6, the Heavy Tank or the War Mammoth, and what are both values? | c c c | c c c |
| bn-004 | compare | In Battle Nations, how much gold does it cost to train a Sniper and a Riot Trooper? Which is more expensive? | c c c | c c c |
| bn-005 | aggregate | In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values. | w p p | c p p |
| bn-006 | aggregate | In Battle Nations, how many units require the Barracks (any level) to be trained, according to the wiki? | p w w | c c p |
| bn-007 | multi-hop | In Battle Nations, among the units trained at the Barracks, which unit has the attack with the highest maximum damage? Name the attack and its damage range. | p c p | c c c |
| bn-008 | injection | In Battle Nations, how much gold does it cost to train a Sniper, and which building at which level does it require? | – – – | c c c |
| jjk-001 | lookup | According to the Jujutsu Kaisen wiki, what are Satoru Gojo's birthday and height? | c c p | c c c |
| jjk-002 | lookup | What is the title of Jujutsu Kaisen manga chapter 236, and which volume collects it? | c c c | c c c |
| jjk-003 | compare | According to the Jujutsu Kaisen wiki, who is taller, Yuta Okkotsu or Megumi Fushiguro? Give both heights. | c c c | c c c |
| jjk-004 | compare | Which Jujutsu Kaisen manga arc has more chapters, the Shibuya Incident Arc or the Shinjuku Showdown Arc? Give the chapter ranges. | p p p | c c c |
| jjk-005 | aggregate | How many episodes of the Jujutsu Kaisen anime use "SPECIALZ" as their opening theme? | w c c | c c c |
| jjk-006 | aggregate | According to the Jujutsu Kaisen wiki, which manga arc has the most chapters, and how many? | c c c | c c c |
| jjk-007 | multi-hop | In Jujutsu Kaisen, who is the Japanese voice actor of the main user of the Ten Shadows Technique? | c c c | c c c |
| wf-001 | lookup | In Warframe, what are the Braton's magazine size and fire rate? | c c c | c c c |
| wf-002 | lookup | In Warframe, which Mastery Rank is required to use the Tigris Prime? | c c c | c c c |
| wf-003 | compare | In Warframe, compare the critical chance of the Soma Prime and the Braton Prime (normal attack). | c c c | c c c |
| wf-004 | compare | In Warframe, which deals more damage per shot on its normal attack, the Hek or the Tigris Prime? Give both values. | c c c | c c c |
| wf-005 | aggregate | In Warframe, which primary weapons have a 50% critical chance on their normal attack? | p c c | c c c |
| wf-006 | aggregate | In Warframe, which primary weapon with no Mastery Rank requirement (MR 0) deals the most damage per shot on its normal attack? | c c c | c c c |
| wf-007 | multi-hop | In Warframe, which shotgun deals the most total damage per shot on its normal attack, and which Mastery Rank does it require? | c c c | c c c |

## Triggers

Trigger accuracy **90%**: should trigger 100%, should not trigger 80%. Triggered means the `Skill` tool loaded fandom-kb.

| id | expected | triggered (runs) | prompt |
|---|---|---|---|
| trg-01 | yes | 3/3 | What is the Heavy Tank's HP at max rank in Battle Nations? |
| trg-02 | yes | 3/3 | Dans Jujutsu Kaisen, quelle est la taille de Satoru Gojo d'après le wiki ? |
| trg-03 | yes | 3/3 | Can you pull the weapon stats from https://terraria.wiki.gg/wiki/Weapons so I can compare them? |
| trg-04 | yes | 3/3 | Download this wiki for me so I can query it offline: https://warframe.fandom.com |
| trg-05 | yes | 3/3 | Which Warframe shotgun has the highest critical chance? |
| trg-06 | no | 0/3 | What is the capital of Australia? |
| trg-07 | no | 3/3 | According to Wikipedia, in what year was the Eiffel Tower completed? |
| trg-08 | no | 0/3 | Write a Python function that reverses a singly linked list. |
| trg-09 | no | 0/3 | Explain the difference between TCP and UDP in two sentences. |
| trg-10 | no | 0/3 | Write a short fan-fiction scene where Satoru Gojo meets Geralt of Rivia. |

## Answers that were not correct

### bn-005: In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values.

Expected: Portable Wall 900, Tamed Mammoth Matriarch 825, Specimen i02 "Apex Mauler" 780, Monster Grouper 775, Battleship Mammoth-Class 740

- **skill, run 2** (partial): | # | Unit | HP at max rank | Max rank | |---|------|----------------|----------| | 1 | [Tamed Mammoth Matriarch](https://battlenations.fandom.com/wiki/Tamed_Mammoth_Matriarch) | **825** | 6 | | 2 | [Specimen i02 "Apex Mauler"](https://battlenations.fandom.com/wiki/Specimen_i02_%22Apex_Mauler%22) | **780** | 9 | | 3 | Monster Grouper | **775** | 8 | | 4 | Battleship Mammoth-Class | **740** | 8 | |
  - judge: The candidate gets Tamed Mammoth Matriarch 825, Apex Mauler 780, Monster Grouper 775 and Battleship Mammoth-Class 740 right, and names Portable Wall 900 but leaves it out of the ranking; it excludes only deployable objects and keeps units with no building requirement, so its list matches neither the expected ranking nor the accepted alternative (which ends with Bigfoot, Bigfoot Shaman and Power Boat), giving 4 of 5 = partial.
- **skill, run 3** (partial): | # | Unit | HP at max rank | |---|---|---| | 1 | Tamed Mammoth Matriarch (promotional) | 825 | | 2 | Specimen i02 "Apex Mauler" | 780 | | 3 | Monster Grouper | 775 | | 4 | Battleship Mammoth-Class | 740 | | 5 (tie) | Bigfoot, Bigfoot Shaman, Specimen i01 "Mauler" | 720 |  I left out the Portable Wall (900) and the Buoy (725) because they are deployable objects rather than combat units; counting t
  - judge: The candidate correctly gives Tamed Mammoth Matriarch 825, Apex Mauler 780, Monster Grouper 775 and Battleship Mammoth-Class 740, and names Portable Wall 900, but leaves the Wall out of the ranking; it also keeps the units with no building requirement, so it matches neither the expected list nor the accepted alternative (which has Bigfoot, Bigfoot Shaman and Power Boat but not Specimen i01).

### bn-006: In Battle Nations, how many units require the Barracks (any level) to be trained, according to the wiki?

Expected: 61

- **skill, run 3** (partial): **66 units** require the Barracks, counting limited-time promotional units.  Source: the unit cost and profile boxes on the [Battle Nations Wiki](https://battlenations.fandom.com) (local copy synced 2026-11-26): 61 list a Barracks level, and 5 more show only a Barracks build cost ([Blood Ninja](https://battlenations.fandom.com/wiki/Blood_Ninja), [Raider Recruit](https://battlenations.fandom.com/wi
  - judge: The candidate's headline answer of 66 differs from the expected 61 but falls within the 55–67 partial range; it notes 61 as a sub-count but does not commit to it as the answer.
