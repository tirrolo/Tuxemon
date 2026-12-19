"""Resource checks for German dialogue and optional practice in Spyder."""

import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from babel.messages.pofile import read_po
import yaml


ROOT = Path(__file__).resolve().parents[2] / "mods" / "tuxemon"
MAPS = ROOT / "maps"
PLACEHOLDER = re.compile(r"\$\{\{[^}]+\}\}|<[^>]+>")


def catalog(locale):
    path = ROOT / "l18n" / locale / "LC_MESSAGES" / "base.po"
    with path.open("rb") as source:
        return {
            message.id: message.string
            for message in read_po(source)
            if isinstance(message.id, str)
        }


def spyder_dialogue_keys():
    keys = set()
    for path in MAPS.glob("spyder*"):
        if path.suffix == ".tmx":
            values = [
                prop.get("value", "")
                for prop in ElementTree.parse(path).findall(".//property")
            ]
        elif path.suffix == ".yaml":
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            values = [
                action
                for event in (data.get("events") or {}).values()
                if isinstance(event, dict)
                for action in event.get("actions", [])
            ]
        else:
            continue
        for value in values:
            match = re.search(r"translated_dialog\s+([^\s,]+)", value)
            if match:
                keys.add(match.group(1))
    return keys


def event_properties(event):
    return {
        prop.get("name"): prop.get("value", "")
        for prop in event.findall("./properties/property")
    }


def test_every_spyder_dialogue_has_german_text():
    english = catalog("en_US")
    german = catalog("de_DE")
    keys = {key for key in english if key.startswith("spyder_")}
    keys.update(spyder_dialogue_keys())
    missing = sorted(key for key in keys if not german.get(key))
    assert not missing


def test_spyder_dialogue_placeholders_are_preserved():
    english = catalog("en_US")
    german = catalog("de_DE")
    keys = {key for key in english if key.startswith("spyder_")}
    keys.update(spyder_dialogue_keys())
    for key in keys.intersection(english):
        assert Counter(PLACEHOLDER.findall(german[key])) == Counter(
            PLACEHOLDER.findall(english[key])
        ), key
        # A trailing page break in one upstream English value cannot be copied
        # into a keyed msgstr: msgfmt requires the msgid/msgstr endings to match.
        if key.startswith("spyder_"):
            assert german[key].rstrip("\n").count("\n") == english[
                key
            ].rstrip("\n").count("\n"), key


def test_existing_spyder_choice_labels_have_german_translations():
    german = catalog("de_DE")
    for path in MAPS.glob("spyder*.tmx"):
        root = ElementTree.parse(path).getroot()
        for prop in root.findall(".//object[@type='event']/properties/property"):
            value = prop.get("value", "")
            if not value.startswith("translated_dialog_choice ") or ",gram_" in value:
                continue
            options = value.split(" ", 1)[1].rsplit(",", 1)[0].split(":")
            for option in options:
                # Numeric and encoded puzzle answers are shown as written.
                if option.isalpha() and option.isascii() and option.islower():
                    assert german.get(option), (path.name, option)


def test_spyder_grammar_choices_have_feedback_and_skip():
    german = catalog("de_DE")
    exercise_count = 0
    for path in MAPS.glob("spyder*.tmx"):
        root = ElementTree.parse(path).getroot()
        events = root.findall(".//object[@type='event']")
        ids = [int(event.get("id")) for event in root.findall(".//object")]
        assert len(ids) == len(set(ids)), path.name

        for event in events:
            props = event_properties(event)
            actions = [
                value
                for name, value in sorted(props.items())
                if name.startswith("act")
            ]
            choices = [
                action for action in actions
                if action.startswith("translated_dialog_choice ")
                and ",gram_" in action
            ]
            if not choices:
                continue
            options, variable = choices[0].removeprefix(
                "translated_dialog_choice "
            ).rsplit(",", 1)
            if variable.startswith(("gram_hub_", "gram_formats_", "gram_npc_")):
                continue  # Repeatable and distributed practice has separate checks.
            exercise_count += 1
            correct, wrong, skip = options.split(":")
            assert skip == "Weiter"
            assert len({correct, wrong, skip}) == 3
            assert f"set_variable {variable}:pending" in actions
            for action in actions:
                if action.startswith("translated_dialog gram_"):
                    assert german.get(action.split(" ", 1)[1]), (path.name, action)

            for answer in (correct, wrong):
                feedback = []
                for other in events:
                    other_props = event_properties(other)
                    if f"is variable_set {variable}:{answer}" in other_props.values():
                        feedback.append(other_props)
                assert len(feedback) == 1, (path.name, variable, answer)
                assert f"set_variable {variable}:done" in feedback[0].values()
                for value in feedback[0].values():
                    if value.startswith("translated_dialog gram_"):
                        assert german.get(value.split(" ", 1)[1]), (path.name, value)

            if variable != "gram_homemaker_adj":
                assert not any(
                    f"is variable_set {variable}:{skip}"
                    in event_properties(other).values()
                    for other in events
                )
    assert exercise_count == 72
