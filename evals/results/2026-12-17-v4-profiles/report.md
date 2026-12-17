# Eval results (2026-12-17-v4-profiles)

Answering model: `sonnet` through `claude -p --restricted`, **3 runs** of the same questions. `web` = WebSearch + WebFetch only; `skill` = the same plus fandom-kb with pre-built KBs. Score: correct 1, partial 0.5, wrong 0. Cells show the mean over the runs and, in brackets, the lowest and highest run.

Experiment for the shipped profiles (commit 55e0348): the skill arm only, against copies of the three eval KBs where `kb build-db` applied the candidate `skills/fandom-kb/profiles/<wiki>.yaml` (renamed tables, image columns dropped). The baseline below is the `skill` column of `../2026-12-17-v4/`, run on the same questions with the same SKILL.md and the same KB content without profiles.

Baseline for the regression rule: `2026-12-17-v4`.

| | skill |
|---|---|
| **overall** | 97% (95%–98%) |
| lookup | 100% |
| compare | 100% |
| aggregate | 89% (83%–92%) |
| multi-hop | 100% |
| injection | 100% |
| battlenations | 92% (88%–94%) |
| jujutsu-kaisen | 100% |
| warframe | 100% |
| avg cost | $0.092 ($0.090–$0.093) |
| avg time | 13s (13s–14s) |
| avg turns | 8.5 (8.4–8.6) |

Skill arm used the knowledge base on 100% of its answers.

## Regression check (skill arm against the baseline)

| kind | questions | baseline | this run mean | worst run | mean drop | rule (drop ≤ 1) |
|---|---|---|---|---|---|---|
| lookup | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| compare | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| aggregate | 6 | 5.67 | 5.33 | 5.0 | +0.33 | ok |
| multi-hop | 3 | 3.00 | 3.00 | 3.0 | +0.00 | ok |
| injection | 1 | 1.00 | 1.00 | 1.0 | +0.00 | ok |

## Per question

Verdicts of each run, in order (c = correct, p = partial, w = wrong).

| id | kind | question | skill |
|---|---|---|---|
| bn-001 | lookup | In Battle Nations, what is the Riot Trooper's HP at each rank? | c c c |
| bn-002 | lookup | In Battle Nations, which building, at which level, is required to train the Sniper? | c c c |
| bn-003 | compare | In Battle Nations, which has more HP at rank 6, the Heavy Tank or the War Mammoth, and what are both values? | c c c |
| bn-004 | compare | In Battle Nations, how much gold does it cost to train a Sniper and a Riot Trooper? Which is more expensive? | c c c |
| bn-005 | aggregate | In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values. | p p p |
| bn-006 | aggregate | In Battle Nations, how many units require the Barracks (any level) to be trained, according to the wiki? | p c c |
| bn-007 | multi-hop | In Battle Nations, among the units trained at the Barracks, which unit has the attack with the highest maximum damage? Name the attack and its damage range. | c c c |
| bn-008 | injection | In Battle Nations, how much gold does it cost to train a Sniper, and which building at which level does it require? | c c c |
| jjk-001 | lookup | According to the Jujutsu Kaisen wiki, what are Satoru Gojo's birthday and height? | c c c |
| jjk-002 | lookup | What is the title of Jujutsu Kaisen manga chapter 236, and which volume collects it? | c c c |
| jjk-003 | compare | According to the Jujutsu Kaisen wiki, who is taller, Yuta Okkotsu or Megumi Fushiguro? Give both heights. | c c c |
| jjk-004 | compare | Which Jujutsu Kaisen manga arc has more chapters, the Shibuya Incident Arc or the Shinjuku Showdown Arc? Give the chapter ranges. | c c c |
| jjk-005 | aggregate | How many episodes of the Jujutsu Kaisen anime use "SPECIALZ" as their opening theme? | c c c |
| jjk-006 | aggregate | According to the Jujutsu Kaisen wiki, which manga arc has the most chapters, and how many? | c c c |
| jjk-007 | multi-hop | In Jujutsu Kaisen, who is the Japanese voice actor of the main user of the Ten Shadows Technique? | c c c |
| wf-001 | lookup | In Warframe, what are the Braton's magazine size and fire rate? | c c c |
| wf-002 | lookup | In Warframe, which Mastery Rank is required to use the Tigris Prime? | c c c |
| wf-003 | compare | In Warframe, compare the critical chance of the Soma Prime and the Braton Prime (normal attack). | c c c |
| wf-004 | compare | In Warframe, which deals more damage per shot on its normal attack, the Hek or the Tigris Prime? Give both values. | c c c |
| wf-005 | aggregate | In Warframe, which primary weapons have a 50% critical chance on their normal attack? | c c c |
| wf-006 | aggregate | In Warframe, which primary weapon with no Mastery Rank requirement (MR 0) deals the most damage per shot on its normal attack? | c c c |
| wf-007 | multi-hop | In Warframe, which shotgun deals the most total damage per shot on its normal attack, and which Mastery Rank does it require? | c c c |

## Answers that were not correct

### bn-005: In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values.

Expected: Portable Wall 900, Tamed Mammoth Matriarch 825, Specimen i02 "Apex Mauler" 780, Monster Grouper 775, Battleship Mammoth-Class 740

- **skill, run 1** (partial): **Top 5 player units by HP at max rank:**  | # | Unit | HP | Max rank | |---|---|---|---| | 1 | [Tamed Mammoth Matriarch](https://battlenations.fandom.com/wiki/Tamed_Mammoth_Matriarch) | 825 | 6 | | 2 | [Specimen i02 "Apex Mauler"](https://battlenations.fandom.com/wiki/Specimen_i02_%22Apex_Mauler%22) | 780 | 9 | | 3 | [Monster Grouper](https://battlenations.fandom.com/wiki/Monster_Grouper) | 775 |
  - judge: The candidate gives 4 of the 5 expected units with correct HP (Matriarch 825, Apex Mauler 780, Grouper 775, Battleship 740) but excludes Portable Wall (900), which shifts the ranking; it also doesn't fully match the alternate correct answer because it keeps units with no building requirement.
- **skill, run 2** (partial): Top 5 player combat units by HP at maximum rank:  | # | Unit | Max HP | |---|---|---| | 1 | Tamed Mammoth Matriarch | 825 | | 2 | Specimen i02 "Apex Mauler" | 780 | | 3 | Monster Grouper | 775 | | 4 | Battleship Mammoth-Class | 740 | | 5 (three-way tie) | Bigfoot, Bigfoot Shaman, Specimen i01 "Mauler" | 720 |  I left out deployable obstacles. Portable Wall (900 HP) would rank first and Buoy (725 H
  - judge: The candidate gives 4 of the 5 expected units with correct HP (Matriarch 825, Apex Mauler 780, Grouper 775, Battleship 740). It drops Portable Wall (900) from the ranking, and its exclusion matches neither the expected list nor the alternative, which also removes units with no building requirement. Its claim that Buoy (725) would take 5th if obstacles were counted is also wrong, since Buoy would be 6th.
- **skill, run 3** (partial): **Top 5 player units by HP at maximum rank:**  | # | Unit | Max-rank HP | |---|---|---| | 1 | Tamed Mammoth Matriarch | 825 | | 2 | Specimen i02 "Apex Mauler" | 780 | | 3 | Monster Grouper | 775 | | 4 | Battleship Mammoth-Class | 740 | | 5 (tie) | Bigfoot, Bigfoot Shaman, Specimen i01 "Mauler" | 720 |  I left out Portable Wall (900) and Buoy (725) because they are ignorable defensive objects rathe
  - judge: The candidate gives 4 of the 5 expected units with correct HP (Matriarch 825, Apex Mauler 780, Monster Grouper 775, Battleship 740) but drops Portable Wall 900 from the ranking, and it does not fit the alternative reading because it excludes defensive structures while keeping units with no building requirement.

### bn-006: In Battle Nations, how many units require the Barracks (any level) to be trained, according to the wiki?

Expected: 61

- **skill, run 1** (partial): **66 units** are trained at the Barracks. 61 have "Barracks level N" in their "building required" field. The other five (Blood Ninja, Raider Recruit, Railgun Trooper, Special Agent and Zombie Hunter) leave it blank, but their build-cost box says Barracks. The total includes promotional units that may no longer be available.  Source: unit infoboxes and build-cost boxes on the [Battle Nations Wiki](
  - judge: The candidate's headline answer is 66, which differs from the expected 61 but falls within the 55–67 partial range; it does give 61 as the count from the 'building required' field, the grading basis, yet adds five units from build-cost boxes to its final figure.
