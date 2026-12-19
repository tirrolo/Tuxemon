# German practice in Tuxemon's Spyder scenario

Base commit: `30b0514c9d451343e23980ba5baef4fd4d7545e9`.

The Spyder scenario's 1,502 `spyder_` dialogue entries now have German text. Shared dialogue keys used by Spyder maps, NPC profile conversations, and existing choice labels are covered as well. This includes story directions, battle dialogue, signs, and repeat visits, so the scenario can be played in German without English dialogue fallback. Names such as Tuxemon, Tuxeball, Shaft, and Paper Town remain game names.

There are **118 optional grammar exercises in 49 Spyder maps**. The original 72 remain in their NPC conversations. They include the homemaker in Paper Town (adjective ending), the tired visitor in City Park (`obwohl` word order), and the florist in City Park (passive with a modal verb), plus later encounters with relative clauses, adjective endings, Konjunktiv II, passive, prepositions and Perfekt. Each gives a rule, an example, an exercise, and answer specific feedback. `Weiter` skips it; talking again allows review or retry.

The Paper Town homemaker now opens a **repeatable practice menu** after her original adjective exercise, including when you choose `Weiter`. It offers four sets of ten questions: **Verben** (irregular Präteritum and Perfekt, mixed verbs, Konjunktiv II, Plusquamperfekt and Ersatzinfinitiv), **Kasus** (adjective endings, relative pronouns, genitive, n-declension and verb-preposition questions), **Passiv** (process and state passive, modal passive, subordinate clauses, nominalization and Partizip I), and **Satzbau** (`obwohl`, `während`, `als`/`wenn`, `bevor`, `um ... zu`, `je ... desto`, `als ob` and paired connectors). The last two questions in each set use full-sentence comparisons or transformations. Every question has a rule, a worked example, an optional answer choice and answer-specific explanation. After any answer, the next question follows; `Weiter` ends the set. Talking to her again restarts the menu, so missed questions can be practiced again.

The **Formate** entry adds six exercises in three further formats, two per format: **Freitext** asks you to type an irregular verb form with the game's existing on-screen keyboard; **Baukasten** asks you to assemble a subordinate clause and then its main clause; **Fehlersuche** asks you to identify a faulty phrase and replace it. The typed answers ignore capitalization and outer spaces; enter only the requested word without punctuation. `Weiter` or the Back/Escape key exits the current exercise. The next exercise follows after an answer, and talking to the homemaker again lets you retry the set. The new forms practice irregular verbs, clause order, dative after `helfen`, and modal passive, using `../grammatik.txt` around lines 123–254, 455–523, 832, 1249, and 1322–1361.

The first correct solution to each of the 46 Paper Town practice questions awards **10 coins**. A wrong answer removes **5 coins** when at least 5 remain; money never goes below zero. In a two-step exercise, both steps must be right for the reward; a wrong step gets specific feedback and ends that question. Repeating a correct answer gives the explanation again without another payment. These exercises do not change battles, inventory or story access. The original 72 exercises have no money effect.

Topic selection follows `../grammatik.txt`: irregular verbs and Perfekt (about lines 123–254 and 1600–1750), Konjunktiv II (256 and 613), adjective declension (311–383), relative clauses (455 onward), verbs with prepositions (562 onward), infinitive clauses (694–749), temporal and concessive connectors (753, 832, 922), genitive and n-declension (896–901 and 1249), `je ... desto` (1306), passive (1322–1361), double connectors (1410), Plusquamperfekt (1453), Partizip I (1498), and nominalization (1570). The B2.1 sections of `../lectures.txt` reinforce Ersatzinfinitiv (about 19106), passive (19305–19483), nominalization (19701), relative clauses and prepositions (19800), and mixed case exercises (20544–20595). The new practice corrects two errors in the learner notes: the Perfekt of `essen` is `hat gegessen` (`gesessen` belongs to `sitzen`), and in `je ... desto` the `je` clause comes first, with `desto` in the main clause. Additional game-specific example sentences support repetition without changing either notes file.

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

If a dialogue shows a key such as `gram_hub_intro`, quit the game and restart it after updating this checkout. The game reads compiled translations from a cache and keeps them in memory while running. This checkout now recompiles a changed `.po` file as soon as it is newer than its cached `.mo`, even when forced recompilation is disabled. To discard an older compiled German catalog without touching saves, run this from the `Tuxemon` directory before restarting:

```sh
.venv/bin/python -c 'from tuxemon.constants.paths import L18N_MO_FILES; (L18N_MO_FILES / "de_DE/LC_MESSAGES/base.mo").unlink(missing_ok=True)'
```

## Checks and limits

The German catalog compiles with `msgfmt --check`; all Spyder maps parse; coverage checks confirm German text, placeholders, page breaks, existing choice labels, unique object IDs, the original 72 answer branches, the 40 question chains, and the six new exercises with typed-input and two-step branches. The installed Tuxemon parser accepts the 40 added format events, and a headless game load opens the edited Paper Town map. A compiled-catalog check confirms that all 240 Paper Town practice dialogue keys resolve to text; a cache regression check covers a `.po` updated only seconds after its `.mo`. The full English catalog has four pre-existing `msgfmt` errors; the added fallback entries are separate and do not change those entries. The newer exercise text is German in both catalogues so the practice remains in German even when the interface is set to English. No save file was changed.

The broad dialogue translation was machine assisted, with manual corrections to the lesson NPCs, key story lines, names, and inconsistent forms of address. A full human copy edit of the complete scenario remains useful. The expanded scenario has not received an in-game visual playtest in this workspace. In a running Spyder game, speak to the Paper Town homemaker, finish or skip her adjective question, choose **Formate**, try each of the three formats with a correct answer, a wrong answer and an exit, then return and confirm that the first-time reward is not paid twice. Check text wrapping, typed input and umlauts, and that the original battle and story flow still works.
