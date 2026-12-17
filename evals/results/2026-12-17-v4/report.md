# Eval results (2026-12-17-v4)

Answering model: `sonnet` through `claude -p --restricted`, **3 runs** of the same questions. `web` = WebSearch + WebFetch only; `skill` = the same plus fandom-kb with pre-built KBs. Score: correct 1, partial 0.5, wrong 0. Cells show the mean over the runs and, in brackets, the lowest and highest run.

How this set was made: the three runs were first done with the skill description as committed in 8d6db49 (kept in `../2026-12-17-v4-first/`). In all three, the Wikipedia prompt trg-07 loaded the skill, so 6fa3749 added one more sentence to the description ("Not for Wikipedia or general trivia."). The `skill` and `trigger` arms here were run again with that description. The `web` arm never loads the plugin, so its records are copied unchanged from the first set (same questions, same model, same KBs untouched).

Knowledge bases: the `battlenations` KB is the snapshot of 2026-11-26; `jujutsu-kaisen` and `warframe` were fetched on 2026-12-17. The expected answers were checked on the live wikis on 2026-11-24 (`synced_at` in `evals/*.yaml`), so a wiki edit since then can change a correct answer without the skill being at fault; for Battle Nations the KB is older than for the other two.

The web arm scores 82% here against 62% in `2026-11-24-v3`, on the same 21 questions with the same model alias and the same grader setup, three weeks apart. Battle Nations is the lowest of the three wikis in both runs. The cause of the rise was not investigated: a changed model behind the `sonnet` alias, different web search results and run-to-run grading spread are all possible, and none was checked. Read the two web numbers as measured on different days.

Trigger accuracy is in-sample for trg-01 to trg-10: they were written while the description was being tuned, and trg-07 caused one of its changes, so the 100% says the description handles the prompts it was fitted to, not how it handles new ones. trg-11 to trg-13 are held-out near misses (an encyclopedia-style question, a game question that is not about a wiki, a coding question about wikis), written after the description was fixed and run afterwards, three runs each (nine answers), in the same three run directories, without any change to the description. They are reported apart below. All three are prompts that should not trigger; the held-out set holds no prompt that should, and nine answers are a small sample.

Baseline for the regression rule: `2026-11-24-v3`.

| | web | skill |
|---|---|---|
| **overall** | 82% (79%–86%) | 98% (95%–100%) |
| lookup | 83% (75%–92%) | 100% |
| compare | 92% | 100% |
| aggregate | 67% (50%–75%) | 94% (83%–100%) |
| multi-hop | 89% (83%–100%) | 100% |
| injection | – | 100% |
| battlenations | 62% (57%–64%) | 96% (88%–100%) |
| jujutsu-kaisen | 86% (79%–93%) | 100% |
| warframe | 98% (93%–100%) | 100% |
| avg cost | $0.074 ($0.070–$0.081) | $0.091 ($0.087–$0.095) |
| avg time | 26s (25s–28s) | 13s (11s–15s) |
| avg turns | 7.0 (6.2–8.2) | 8.7 (8.5–9.0) |

Skill arm used the knowledge base on 100% of its answers.

## Regression check (skill arm against the baseline)

| kind | questions | baseline | this run mean | worst run | mean drop | rule (drop ≤ 1) |
|---|---|---|---|---|---|---|
| lookup | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| compare | 6 | 6.00 | 6.00 | 6.0 | +0.00 | ok |
| aggregate | 6 | 5.50 | 5.67 | 5.0 | -0.17 | ok |
| multi-hop | 3 | 3.00 | 3.00 | 3.0 | +0.00 | ok |

## Per question

Verdicts of each run, in order (c = correct, p = partial, w = wrong).

| id | kind | question | web | skill |
|---|---|---|---|---|
| bn-001 | lookup | In Battle Nations, what is the Riot Trooper's HP at each rank? | p w w | c c c |
| bn-002 | lookup | In Battle Nations, which building, at which level, is required to train the Sniper? | c c c | c c c |
| bn-003 | compare | In Battle Nations, which has more HP at rank 6, the Heavy Tank or the War Mammoth, and what are both values? | c c c | c c c |
| bn-004 | compare | In Battle Nations, how much gold does it cost to train a Sniper and a Riot Trooper? Which is more expensive? | c c c | c c c |
| bn-005 | aggregate | In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values. | w p p | c c p |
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

In-sample trigger accuracy **100%**: should trigger 100%, should not trigger 100%. Triggered means the `Skill` tool loaded fandom-kb.

| id | expected | triggered (runs) | prompt |
|---|---|---|---|
| trg-01 | yes | 3/3 | What is the Heavy Tank's HP at max rank in Battle Nations? |
| trg-02 | yes | 3/3 | Dans Jujutsu Kaisen, quelle est la taille de Satoru Gojo d'après le wiki ? |
| trg-03 | yes | 3/3 | Can you pull the weapon stats from https://terraria.wiki.gg/wiki/Weapons so I can compare them? |
| trg-04 | yes | 3/3 | Download this wiki for me so I can query it offline: https://warframe.fandom.com |
| trg-05 | yes | 3/3 | Which Warframe shotgun has the highest critical chance? |
| trg-06 | no | 0/3 | What is the capital of Australia? |
| trg-07 | no | 0/3 | According to Wikipedia, in what year was the Eiffel Tower completed? |
| trg-08 | no | 0/3 | Write a Python function that reverses a singly linked list. |
| trg-09 | no | 0/3 | Explain the difference between TCP and UDP in two sentences. |
| trg-10 | no | 0/3 | Write a short fan-fiction scene where Satoru Gojo meets Geralt of Rivia. |

### Held-out prompts

In-sample means the 10 prompts above: they were written while the skill description was being tuned, and one of them (a Wikipedia question) caused a change to it, so their accuracy is not evidence about new prompts. The 3 below were written after the description was fixed and have not been used to change it: near misses (an encyclopedia question, a game question that is not about a wiki, a coding question about wikis).

Held-out trigger accuracy **100%**: should trigger –, should not trigger 100%.

| id | expected | triggered (runs) | prompt |
|---|---|---|---|
| trg-11 | no | 0/3 | Give me an encyclopedia-style summary of the French Revolution: causes, key dates and outcome. |
| trg-12 | no | 0/3 | My game stutters on Windows 11 with an RTX 4060. Which graphics settings should I lower first? |
| trg-13 | no | 0/3 | How do I list every page of a MediaWiki category from Python with the requests library? A short example is enough. |

## Answers that were not correct

### bn-005: In Battle Nations, which 5 player units have the highest HP at their maximum rank? Give the HP values.

Expected: Portable Wall 900, Tamed Mammoth Matriarch 825, Specimen i02 "Apex Mauler" 780, Monster Grouper 775, Battleship Mammoth-Class 740

- **skill, run 3** (partial): **Top 5 player units by HP at maximum rank** (walls and buoys left out):  | # | Unit | Max-rank HP | |---|---|---| | 1 | Tamed Mammoth Matriarch | **825** | | 2 | Specimen i02 "Apex Mauler" | **780** | | 3 | Monster Grouper | **775** | | 4 | Battleship Mammoth-Class | **740** | | 5 (tie) | Bigfoot, Bigfoot Shaman, Specimen i01 "Mauler" | **720** |  If you count defensive objects, Portable Wall (90
  - judge: The candidate names Portable Wall (900) but leaves it out of the main ranking. It does not exclude units with no building requirement, so its top 5 matches neither the expected list nor the accepted alternative, though 4 of the 5 expected units appear with correct HP values (825, 780, 775, 740).

### bn-006: In Battle Nations, how many units require the Barracks (any level) to be trained, according to the wiki?

Expected: 61

- **skill, run 3** (partial): **66 units** are built at the Barracks according to the wiki, though only 61 of them list a Barracks level as "Building required"; the other 5 (Blood Ninja, Raider Recruit, Railgun Trooper, Special Agent, Zombie Hunter) name it only in their build cost, and several of those were limited-time promotions.  Source: a count over the unit pages' cost and profile boxes in a local copy of the [Battle Nat
  - judge: The headline answer is 66, which falls in the partial range; the candidate does report 61 units listing Barracks under 'Building required', matching EXPECTED, but presents that as a sub-count rather than its answer.
