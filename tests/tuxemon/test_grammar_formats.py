"""Check the optional typed, sentence-building, and error-finding drills."""

from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

from babel.messages.pofile import read_po
import yaml

from tuxemon.event.actions.input_variable import InputVariableAction
from tuxemon.db import BoundingBox, Operator, SpatialCondition
from tuxemon.event.eventcondition import ConditionManager
from tuxemon.event.conditions.money_is import MoneyIsCondition
from tuxemon.event.running import ConditionEvaluator
from tuxemon.script.parser import parse_condition_string


ROOT = Path(__file__).resolve().parents[2] / "mods" / "tuxemon"
MAP = ROOT / "maps" / "spyder_paper_town.tmx"
TOPICS = {
    "Freitext": ("schrieb", "gebissen"),
    "Baukasten": ("obwohl_bau", "nachdem_bau"),
    "Fehlersuche": ("helfen_fehler", "passiv_fehler"),
}


def props(event):
    return {
        child.get("name"): child.get("value")
        for child in event.findall("./properties/property")
    }


def acts(event):
    return [value for name, value in sorted(event.items()) if name.startswith("act")]


def conds(event):
    return [value for name, value in sorted(event.items()) if name.startswith("cond")]


def format_events():
    root = ElementTree.parse(MAP).getroot()
    events = {
        event.get("name"): props(event)
        for event in root.findall(".//object[@type='event']")
        if 460 <= int(event.get("id")) <= 468
    }
    for filename in ("spyder_paper_manor.yaml", "spyder_candy_inn1.yaml"):
        path = ROOT / "maps" / filename
        source = yaml.safe_load(path.read_text(encoding="utf-8"))
        for name, event in source["events"].items():
            if not name.startswith(("Grammar formats ", "gram_formats_")):
                continue
            data = {
                f"act{i}": value
                for i, value in enumerate(event.get("actions", []), 1)
            }
            data.update(
                (f"cond{i}", value)
                for i, value in enumerate(event.get("conditions", []), 1)
            )
            events[name] = data
    return root, events


def test_formats_menu_and_two_question_paths():
    root, events = format_events()
    assert len(events) == 39
    assert root.get("nextobjectid") == "499"
    menu = next(
        props(event)
        for event in root.findall(".//object[@type='event']")
        if event.get("name") == "Grammar hub menu"
    )
    assert "set_variable gram_formats_topic:pending" in acts(menu)
    assert "translated_dialog_choice Freitext:Weiter,gram_formats_topic" in acts(menu)

    for filename, character, trigger in (
        ("spyder_paper_manor.yaml", "spyder_papermanor_princeton", "Baukasten"),
        ("spyder_candy_inn1.yaml", "spyder_candyinn_prof", "Fehlersuche"),
    ):
        path = ROOT / "maps" / filename
        source = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert any(
            f"set_variable gram_formats_topic:{trigger}" in event.get("actions", [])
            and f"talk {character}" in event.get("behav", [])
            for event in source["events"].values()
        )
    for topic, slugs in TOPICS.items():
        start = events[f"Grammar formats {topic} start"]
        assert f"is variable_set gram_formats_topic:{topic}" in conds(start)
        assert f"set_variable gram_formats_topic:done" in acts(start)
        assert any(f"gram_formats_{slugs[0]}_rule" in action for action in acts(start))
        for slug in slugs:
            key = f"gram_formats_{slug}"
            first = events[f"{key} first correct"]
            repeated = events[f"{key} repeated correct"]
            assert "modify_money player,10" in acts(first)
            assert f"set_variable {key}_claimed:yes" in acts(first)
            assert "modify_money player,10" not in acts(repeated)
            assert f"not variable_set {key}_claimed:yes" in conds(first)
            assert f"is variable_set {key}_claimed:yes" in conds(repeated)
            for label in ("wrong with penalty", "wrong at money floor"):
                branch = events[f"{key} {label}"] if topic == "Freitext" else events[f"{key} second step {label}"]
                assert ("modify_money player,-5" in acts(branch)) == (label == "wrong with penalty")
                money_cond = "greater_or_equal" if label == "wrong with penalty" else "less_than"
                assert f"is money_is player,{money_cond},5" in conds(branch)
            if topic != "Freitext":
                stage1 = events[f"{key} first step correct"]
                assert f"set_variable {key}_part2:pending" in acts(stage1)
                assert any(action.startswith("translated_dialog_choice ") for action in acts(stage1))
                for label in ("with penalty", "at money floor"):
                    wrong1 = events[f"{key} first step wrong {label}"]
                    assert ("modify_money player,-5" in acts(wrong1)) == (label == "with penalty")
                    assert f"set_variable {key}_part1:done" in acts(wrong1)
            if slug == slugs[0]:
                # Correct or wrong feedback both continue to the second drill.
                next_rule = f"translated_dialog gram_formats_{slugs[1]}_rule"
                terminals = [
                    event for name, event in events.items()
                    if name.startswith(key + " ") and name != key + " first step correct"
                ]
                assert all(next_rule in acts(event) for event in terminals)
    # Escape and Weiter leave the current input pending; there is no skip branch.
    for event in events.values():
        assert not any(condition.endswith(":Weiter") for condition in conds(event))


def test_typed_answers_do_not_trigger_before_entry_or_after_feedback():
    _, events = format_events()
    for slug, correct in (("schrieb", "schrieb"), ("gebissen", "gebissen")):
        key = f"gram_formats_{slug}"
        var = key + "_answer"
        inputs = [
            action for event in events.values() for action in acts(event)
            if action == f"input_variable {key}_prompt1,{var},true"
        ]
        assert inputs
        for label in ("wrong with penalty", "wrong at money floor"):
            branch = events[f"{key} {label}"]
            assert f"is variable_set {var}" in conds(branch)
            assert f"not variable_set {var}:{correct}" in conds(branch)
            assert f"not variable_set {var}:pending" in conds(branch)
            assert f"not variable_set {var}:done" in conds(branch)
        for label in ("first correct", "repeated correct", "wrong with penalty", "wrong at money floor"):
            assert f"set_variable {var}:done" in acts(events[f"{key} {label}"])


def test_typed_wrong_branch_runs_only_for_a_submitted_wrong_answer():
    _, events = format_events()
    key = "gram_formats_schrieb"
    penalty = events[f"{key} wrong with penalty"]
    floor = events[f"{key} wrong at money floor"]

    class Variables(dict):
        def has(self, name):
            return name in self

    variables = Variables()
    balance = [500]
    wallet = SimpleNamespace(get_money=lambda: balance[0])
    player = SimpleNamespace(
        game_variables=variables,
        money_controller=SimpleNamespace(money_manager=wallet),
    )
    session = SimpleNamespace(
        player=player,
        client=SimpleNamespace(get_npc=lambda name: player),
        current_condition_box=None,
    )
    evaluator = ConditionEvaluator(session, ConditionManager())
    box = BoundingBox(x=0, y=0, width=1, height=1)

    def matches(event):
        for value in conds(event):
            operator, kind, args = parse_condition_string(value)
            condition = SpatialCondition(
                type=kind, parameters=args, box=box, operator=Operator(operator)
            )
            if not evaluator.evaluate(condition):
                return False
        return True

    for answer in (None, "pending", "done", "schrieb"):
        variables.clear()
        if answer is not None:
            variables[f"{key}_answer"] = answer
        assert not matches(penalty)
        assert not matches(floor)

    variables[f"{key}_answer"] = "schreibte"
    assert matches(penalty) and not matches(floor)
    balance[0] = 0
    assert matches(floor) and not matches(penalty)


def test_input_variable_ignores_outer_spaces_and_case():
    calls = []
    engine = SimpleNamespace(execute_action=lambda *args: calls.append(args))
    action = InputVariableAction("prompt", "answer", "true")
    action.client = SimpleNamespace(event_engine=engine)
    action.check_setcode("  SchrIeb  ")
    assert calls == [("set_variable", ["answer:schrieb"], True)]


def test_typed_drill_opens_the_existing_input_menu_with_an_exit():
    calls = []
    client = SimpleNamespace(
        push_state=lambda name, **kwargs: calls.append((name, kwargs))
    )
    action = InputVariableAction(
        "gram_formats_schrieb_prompt1", "gram_formats_schrieb_answer", "true"
    )
    action.start(SimpleNamespace(client=client))
    assert calls[0][0] == "InputMenu"
    assert "Präteritum von schreiben" in calls[0][1]["prompt"]
    assert calls[0][1]["escape_key_exits"] is True


def test_money_condition_keeps_variable_amounts_working():
    variables = SimpleNamespace(
        has=lambda name: name == "cost",
        get=lambda name, default=0: "5" if name == "cost" else default,
    )
    balance = [5]
    player = SimpleNamespace(
        game_variables=variables,
        money_controller=SimpleNamespace(
            money_manager=SimpleNamespace(get_money=lambda: balance[0])
        ),
    )
    session = SimpleNamespace(
        player=player,
        client=SimpleNamespace(get_npc=lambda name: player),
    )
    condition = MoneyIsCondition("player", "greater_or_equal", "cost")
    assert condition.test(session)
    balance[0] = 4
    assert not condition.test(session)


def test_new_format_text_exists_in_both_catalogs():
    _, events = format_events()
    keys = set()
    for event in events.values():
        for value in acts(event):
            if value.startswith("translated_dialog gram_formats_"):
                keys.add(value.split(" ", 1)[1])
            elif value.startswith("input_variable gram_formats_"):
                keys.add(value.split(" ", 1)[1].split(",", 1)[0])
    assert len(keys) == 38
    for locale in ("de_DE", "en_US"):
        path = ROOT / "l18n" / locale / "LC_MESSAGES" / "base.po"
        with path.open("rb") as source:
            catalog = {
                msg.id: msg.string for msg in read_po(source)
                if isinstance(msg.id, str)
            }
        assert all(catalog.get(key) for key in keys)
