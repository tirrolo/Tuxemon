"""Check that Spyder's choice practice is distributed among characters."""

from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

import yaml
from babel.messages.pofile import read_po


ROOT = Path(__file__).resolve().parents[2] / "mods" / "tuxemon"
MAPS = ROOT / "maps"


def talk_events():
    for path in sorted(MAPS.glob("spyder_*")):
        if path.suffix == ".tmx":
            root = ElementTree.parse(path).getroot()
            for event in root.findall(".//object[@type='event']"):
                props = {
                    p.get("name"): p.get("value") or ""
                    for p in event.findall("./properties/property")
                }
                slug = next((v[5:] for v in props.values() if v.startswith("talk ")), None)
                if slug:
                    actions = [
                        value
                        for name, value in sorted(
                            ((k, v) for k, v in props.items() if k.startswith("act")),
                            key=lambda item: int(item[0][3:]),
                        )
                    ]
                    yield slug, path.name, event.get("name"), actions
        elif path.suffix == ".yaml":
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            for name, event in (data.get("events") or {}).items():
                if not isinstance(event, dict):
                    continue
                slug = next(
                    (v[5:] for v in event.get("behav", []) if v.startswith("talk ")),
                    None,
                )
                if slug:
                    yield slug, path.name, name, event.get("actions", [])


def test_every_character_has_one_focus_and_a_complete_optional_exercise():
    by_slug = defaultdict(list)
    for slug, map_name, event_name, actions in talk_events():
        by_slug[slug].append((map_name, event_name, actions))

    pickups = {
        slug
        for slug, events in by_slug.items()
        if all(
            any(action.startswith("add_item ") for action in actions)
            and not name.lower().startswith(("talk ", "first visit"))
            and not any(
                action.startswith(("start_battle ", "char_talk "))
                for action in actions
            )
            for _, name, actions in events
        )
    }
    assert len(pickups) == 28
    assert len(by_slug) == 385

    spread = set()
    topics = set()
    for slug, events in by_slug.items():
        if slug in pickups:
            continue
        lessons = [
            actions for _, _, actions in events if any("gram_" in a for a in actions)
        ]
        assert lessons, f"{slug} has no grammar practice"
        new = [
            actions
            for _, _, actions in events
            if any(a.startswith("practice_feedback ") for a in actions)
        ]
        if not new:
            continue  # Existing NPC lesson, kept intact.
        assert len(new) == len(events), f"{slug} is missing practice in a story state"
        spread.add(slug)
        prefixes = set()
        for actions in new:
            feedback = next(a for a in actions if a.startswith("practice_feedback "))
            prefix, answer, correct, claimed, reward, penalty = feedback.split(
                " ", 1
            )[1].split(",")
            prefixes.add(prefix)
            topics.add(prefix)
            assert answer == f"gram_npc_{slug}_answer"
            assert claimed == f"gram_npc_{slug}_claimed"
            assert (reward, penalty) == ("2", "1")
            rule = f"translated_dialog {prefix}_rule"
            example = f"translated_dialog {prefix}_example"
            prompt = f"translated_dialog {prefix}_prompt"
            reset = f"set_variable {answer}:pending"
            choices = [
                a
                for a in actions
                if a.startswith("translated_dialog_choice ")
                and a.endswith("," + answer)
            ]
            assert len(choices) == 1
            labels = choices[0].split(" ", 1)[1].rsplit(",", 1)[0].split(":")
            assert len(labels) == 3 and labels[-1] == "Weiter"
            assert correct in labels[:2] and len(set(labels)) == 3
            positions = [
                actions.index(action)
                for action in (rule, example, prompt, reset, choices[0], feedback)
            ]
            assert positions == sorted(positions)
        assert len(prefixes) == 1, f"{slug} has several kinds of new exercise"
    assert len(spread) == 283
    assert len(topics) == 40


def test_paper_town_no_long_choice_hub_and_all_feedback_is_translated():
    root = ElementTree.parse(MAPS / "spyder_paper_town.tmx").getroot()
    events = root.findall(".//object[@type='event']")
    assert not any(295 <= int(event.get("id")) <= 459 for event in events)
    assert not any(469 <= int(event.get("id")) <= 498 for event in events)
    menu = next(event for event in events if event.get("name") == "Grammar hub menu")
    actions = [p.get("value") for p in menu.findall("./properties/property")]
    assert "translated_dialog_choice Freitext:Weiter,gram_formats_topic" in actions
    assert len([event for event in events if 460 <= int(event.get("id")) <= 468]) == 9

    with (ROOT / "l18n/de_DE/LC_MESSAGES/base.po").open("rb") as stream:
        catalog = read_po(stream)
    translated = {message.id for message in catalog if message.id and message.string}
    used = set()
    for _, _, _, actions in talk_events():
        for action in actions:
            if action.startswith("practice_feedback "):
                prefix = action.split(" ", 1)[1].split(",", 1)[0]
                used.update(
                    f"{prefix}_{part}"
                    for part in ("rule", "example", "prompt", "correct", "wrong")
                )
    assert len(used) == 200
    assert used <= translated
    assert {
        "gram_npc_reward",
        "gram_npc_repeat",
        "gram_npc_penalty",
        "gram_npc_no_money",
    } <= translated
