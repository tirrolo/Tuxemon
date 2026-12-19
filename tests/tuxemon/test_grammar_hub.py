"""Check the repeatable Paper Town practice flow and money boundaries."""

from pathlib import Path
from xml.etree import ElementTree

from babel.messages.pofile import read_po


ROOT = Path(__file__).resolve().parents[2] / "mods" / "tuxemon"
MAP = ROOT / "maps" / "spyder_paper_town.tmx"
TOPICS = ("Verben", "Kasus", "Passiv", "Satzbau")


def properties(event):
    return {
        child.get("name"): child.get("value")
        for child in event.findall("./properties/property")
    }


def actions(props):
    return [
        value for name, value in sorted(props.items()) if name.startswith("act")
    ]


def conditions(props):
    return [
        value for name, value in sorted(props.items()) if name.startswith("cond")
    ]


def test_hub_has_40_distinct_repeatable_questions_with_safe_money_branches():
    root = ElementTree.parse(MAP).getroot()
    events = [properties(event) for event in root.findall(".//object[@type='event']")]
    ids = [int(event.get("id")) for event in root.findall(".//object")]
    assert len(ids) == len(set(ids))
    assert int(root.get("nextobjectid")) > max(ids)

    menu = [
        props for props in events
        if "translated_dialog_choice Verben:Kasus:Passiv:Satzbau:Formate:Weiter,gram_hub_topic"
        in actions(props)
    ]
    assert len(menu) == 1
    assert "set_variable gram_hub_topic:pending" in actions(menu[0])
    for topic in TOPICS:
        starts = [
            props for props in events
            if f"is variable_set gram_hub_topic:{topic}" in conditions(props)
        ]
        assert len(starts) == 1
        assert any(action.startswith("translated_dialog_choice ") for action in actions(starts[0]))

    choices = {}
    for props in events:
        for action in actions(props):
            if not action.startswith("translated_dialog_choice "):
                continue
            labels, variable = action.split(" ", 1)[1].rsplit(",", 1)
            if not variable.startswith("gram_hub_") or variable == "gram_hub_topic":
                continue
            first, second, skip = labels.split(":")
            assert skip == "Weiter"
            assert len({first, second, skip}) == 3
            assert f"set_variable {variable}:pending" in actions(props)
            choices.setdefault(variable, (first, second))
            assert choices[variable] == (first, second)
    assert len(choices) == 40

    answer_keys = {}
    for variable, (first_option, second_option) in choices.items():
        # The answer key comes from the reward and penalty branches, not
        # from menu position. This catches accidental answer-order bias.
        rewarded = [
            p for p in events
            if "modify_money player,10" in actions(p)
            and any(c.startswith(f"is variable_set {variable}:") for c in conditions(p))
        ]
        penalized = [
            p for p in events
            if "modify_money player,-5" in actions(p)
            and any(c.startswith(f"is variable_set {variable}:") for c in conditions(p))
        ]
        assert len(rewarded) == len(penalized) == 1
        correct = next(c.split(":", 1)[1] for c in conditions(rewarded[0])
                       if c.startswith(f"is variable_set {variable}:"))
        wrong = next(c.split(":", 1)[1] for c in conditions(penalized[0])
                     if c.startswith(f"is variable_set {variable}:"))
        assert {correct, wrong} == {first_option, second_option}
        answer_keys[variable] = (correct, wrong)
        claimed = variable.removesuffix("_answer") + "_claimed"
        first = [
            p for p in events
            if f"is variable_set {variable}:{correct}" in conditions(p)
            and f"not variable_set {claimed}:yes" in conditions(p)
        ]
        repeated = [
            p for p in events
            if f"is variable_set {variable}:{correct}" in conditions(p)
            and f"is variable_set {claimed}:yes" in conditions(p)
        ]
        penalized_branches = [
            p for p in events
            if f"is variable_set {variable}:{wrong}" in conditions(p)
            and "is money_is player,greater_or_equal,5" in conditions(p)
        ]
        at_floor = [
            p for p in events
            if f"is variable_set {variable}:{wrong}" in conditions(p)
            and "is money_is player,less_than,5" in conditions(p)
        ]
        assert all(len(group) == 1 for group in (first, repeated, penalized_branches, at_floor))
        assert "modify_money player,10" in actions(first[0])
        assert f"set_variable {claimed}:yes" in actions(first[0])
        assert "modify_money player,-5" in actions(penalized_branches[0])
        assert not any(action.startswith("modify_money ") for action in actions(repeated[0]))
        assert not any(action.startswith("modify_money ") for action in actions(at_floor[0]))
        for branch in (first[0], repeated[0], penalized_branches[0], at_floor[0]):
            assert f"set_variable {variable}:done" in actions(branch)
            assert any(action.startswith("translated_dialog gram_hub_") for action in actions(branch))
        assert not any(
            f"is variable_set {variable}:Weiter" in conditions(p) for p in events
        )

    correct_first = sum(
        choices[variable][0] == correct
        for variable, (correct, wrong) in answer_keys.items()
    )
    assert 15 <= correct_first <= 25

    # Every topic reaches ten questions in order, and every answer follows
    # the same route. A wrong answer never blocks the next question.
    visited = set()
    for topic in TOPICS:
        start = next(
            p for p in events
            if f"is variable_set gram_hub_topic:{topic}" in conditions(p)
        )
        next_choice = next(
            action for action in actions(start)
            if action.startswith("translated_dialog_choice ")
        )
        topic_count = 0
        while next_choice:
            variable = next_choice.rsplit(",", 1)[1]
            assert variable not in visited
            visited.add(variable)
            topic_count += 1
            continuations = []
            for answer in answer_keys[variable]:
                branches = [
                    p for p in events
                    if f"is variable_set {variable}:{answer}" in conditions(p)
                ]
                assert len(branches) == 2
                for branch in branches:
                    continuations.append(next(
                        (action for action in actions(branch)
                         if action.startswith("translated_dialog_choice ")),
                        None,
                    ))
            assert len(set(continuations)) == 1
            next_choice = continuations[0]
        assert topic_count == 10
    assert visited == set(choices)


def test_hub_dialogue_keys_exist_in_both_catalogs():
    root = ElementTree.parse(MAP).getroot()
    keys = {
        prop.get("value").split(" ", 1)[1]
        for prop in root.findall(".//property")
        if prop.get("value", "").startswith("translated_dialog gram_hub_")
    }
    assert len(keys) == 201
    for locale in ("de_DE", "en_US"):
        path = ROOT / "l18n" / locale / "LC_MESSAGES" / "base.po"
        with path.open("rb") as source:
            catalog = {
                message.id: message.string for message in read_po(source)
                if isinstance(message.id, str)
            }
        assert all(catalog.get(key) for key in keys)
