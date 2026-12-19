# German practice in Tuxemon's Spyder scenario

Base commit: `30b0514c9d451343e23980ba5baef4fd4d7545e9`.

The Spyder scenario's 1,502 `spyder_` dialogue entries now have German text. Shared dialogue keys used by Spyder maps, NPC profile conversations, and existing choice labels are covered as well. This includes story directions, battle dialogue, signs, and repeat visits, so the scenario can be played in German without English dialogue fallback. Names such as Tuxemon, Tuxeball, Shaft, and Paper Town remain game names.

There are **72 optional, choice based grammar conversations in 49 Spyder maps**. The first three are the homemaker in Paper Town (adjective ending), the tired visitor in City Park (`obwohl` word order), and the florist in City Park (passive with a modal verb). Another 48 repeatable NPC conversations across the scenario teach and revisit adjective endings, relative pronouns and case, `obwohl` and `während`, `um ... zu`, Konjunktiv II wishes, modal passive, nominalization, and preposition questions. The 21 newer exercises are attached to existing talk events in City Park, Cotton Town and its houses and art shop, Flower City, Bazaar Mansion, Route 3, Leather Town, and the Wayfarer Inn. They add distinct practice with relative clauses, purpose and result clauses, adjective endings, Konjunktiv II, passive, preposition combinations and Perfekt. Each gives a rule, an example, a two answer exercise, and answer specific feedback. `Weiter` skips it; talking again allows review or retry. Choices only set a local exercise variable and do not gate battles, items, or story progress.

Topic selection follows `../grammatik.txt` (especially lines 256, 314–355, 492–523, 694–749, 832–858, 1329–1361, and 1476–1483) and `../lectures.txt` (B1 work near lines 9033, 15970–16130, 16871–16910, and 18056–18068; B2.1 near lines 19305–19483 and 20544–20551). The lessons correct the notes' occasional learner errors, such as first person agreement after `obwohl`, and add new examples to practice the same rules. The newer exercises also include `damit`, `statt ... zu`, `sodass` and Perfekt as short reinforcement; the first three are covered in the notes, and Perfekt is a B1 prerequisite.

## Run

From the `Tuxemon` directory, using the existing virtual environment:

```sh
.venv/bin/python run_tuxemon.py
```

If the environment is absent, create it and install the project first:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python run_tuxemon.py
```

Select **Deutsch (`de_DE`)** and **Spyder**. The current game config recompiles translations at launch (`recompile_translations: true`). If you have disabled that setting, enable it or rebuild the German catalog with `msgfmt --check -o "$HOME/.tuxemon/cache/l18n/de_DE/LC_MESSAGES/base.mo" mods/tuxemon/l18n/de_DE/LC_MESSAGES/base.po`. Keep `.venv`, caches, and save files outside commits.

## Checks and limits

The German catalog compiles with `msgfmt --check`; all Spyder maps parse; coverage checks confirm German text, placeholders, page breaks, existing choice labels, unique object IDs, and all 72 answer and skip branches. The full English catalog has four pre-existing `msgfmt` errors; the added fallback entries are separate and do not change those entries. The newer exercise text is German in both catalogues so the practice remains in German even when the interface is set to English. No engine subsystem or save file was changed.

The broad dialogue translation was machine assisted, with manual corrections to the lesson NPCs, key story lines, names, and inconsistent forms of address. A full human copy edit of the complete scenario remains useful. The expanded scenario has not received an in-game visual playtest in this workspace. Check the first three lessons, later NPCs, each answer and `Weiter`, repeated conversations, text wrapping and umlauts, and the original battle and reward flow in your running game.
