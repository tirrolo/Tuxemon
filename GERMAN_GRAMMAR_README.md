# German practice in Tuxemon's Spyder scenario

Base commit: `30b0514c9d451343e23980ba5baef4fd4d7545e9`.

The Spyder scenario's 1,502 `spyder_` dialogue entries have German text. Shared keys used by the maps, NPC profiles, and story choices are covered too. Tuxemon, Tuxeball, Shaft, and Paper Town remain game names.

## Where to practise

**357 Spyder characters have an optional German grammar exercise.** The 72 earlier lesson characters retain their conversations. Another **283 characters** now each teach one focused choice question; their alternate story and battle dialogue states use the same question. The 40 question patterns formerly chained together at the Paper Town homemaker are spread across these characters and repeated with different speakers throughout 71 edited maps. Princeton and the Candy Inn professor each teach one of the existing format pairs. The 28 item pickups that use the engine's `talk` behavior are excluded. There are now grammar conversations in **83 Spyder maps**.

Each new question gives a rule, worked example, prompt, and two answer choices. `Weiter` or Back/Escape skips it. A correct answer gives an explanation and **2 coins the first time for that character**. A wrong answer gives the correct form and explanation and costs **1 coin when available**. Talking to the character again lets you review or retry; the first-correct reward cannot be collected twice. The original conversation actions stay in order, and practice never gates battles, travel, inventory, or story progress. Trainers ask before combat.

The homemaker still teaches her original adjective-ending lesson, then offers two **Freitext** questions about irregular verb forms using the on-screen keyboard. Princeton in Paper Manor offers two **Baukasten** questions to assemble a subordinate clause and its main clause. The professor in Candy Inn offers two **Fehlersuche** questions to identify and fix a wrong phrase. Each character keeps one format. These use the existing event branches, with **10 coins** for a first correct solution and a **5-coin** penalty for a wrong answer when affordable. Answer only the requested word in Freitext, without punctuation; capitalization and outer spaces are ignored. Return to the same character to practise again.

The repeated choice topics follow `../grammatik.txt`: irregular verbs and Perfekt (about lines 123–254 and 1600–1750), Konjunktiv II (256 and 613), adjective declension (311–383), relative clauses (455 onward), verbs with prepositions (562 onward), infinitive clauses (694–749), temporal and concessive connectors (753, 832, 922), genitive and n-declension (896–901 and 1249), `je ... desto` (1306), passive (1322–1361), double connectors (1410), Plusquamperfekt (1453), Partizip I (1498), and nominalization (1570). The B2.1 sections of `../lectures.txt` reinforce Ersatzinfinitiv (about 19106), passive (19305–19483), nominalization (19701), relative clauses and prepositions (19800), and mixed case exercises (20544–20595). The game text corrects two errors in the learner notes: the Perfekt of `essen` is `hat gegessen` (`gesessen` belongs to `sitzen`), and a `je ... desto` sentence starts with the `je` clause. Neither notes file was changed.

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

Select **Deutsch (`de_DE`)** and **Spyder**. The game config recompiles translations at launch (`recompile_translations: true`). If a dialogue displays a key such as `gram_hub_ging_rule`, restart after updating the checkout so the new `.po` file is compiled. To discard an older compiled German catalogue without touching saves, run this from `Tuxemon` before restarting:

```sh
.venv/bin/python -c 'from tuxemon.constants.paths import L18N_MO_FILES; (L18N_MO_FILES / "de_DE/LC_MESSAGES/base.mo").unlink(missing_ok=True)'
```

## Checks and limits

The German catalogue passes `msgfmt --check`; all Spyder TMX and YAML maps parse. All 71 edited maps loaded through the headless game loader. A comparison with the previous commit confirmed that original story actions remain in order. Resource tests check that all 357 characters have practice, every new choice character has one question across dialogue states, all 40 patterns and feedback keys exist, choice answers are valid, and the six format branches remain intact in their new locations. The installed action parser accepted all 926 new choice/feedback calls. Focused action tests cover a first reward, repeat answers, penalty at the money floor, and skip/escape. The full English catalogue has four pre-existing `msgfmt` errors; the added fallback text is separate. Saves were not modified.

An in-game visual playtest was not available in this workspace. In Spyder, speak to several characters in different towns and to a trainer; try a correct answer, wrong answer, `Weiter`, and repeat visit. Check German glyphs, wrapping, battle flow, and the three format lessons with the homemaker, Princeton, and the Candy Inn professor.
