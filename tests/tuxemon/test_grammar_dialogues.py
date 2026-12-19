"""Check the optional answers in the three early Spyder grammar lessons."""

from pathlib import Path
from xml.etree import ElementTree


MAPS = Path(__file__).resolve().parents[2] / "mods" / "tuxemon" / "maps"
CASES = (
    ("spyder_paper_town.tmx", 163, "gram_homemaker_adj", "ruhigen", "ruhiger"),
    (
        "spyder_citypark.tmx",
        48,
        "gram_maniac_obwohl",
        "Obwohl ich müde bin",
        "Obwohl ich bin müde",
    ),
    (
        "spyder_citypark.tmx",
        51,
        "gram_florist_passiv",
        "müssen gegossen werden",
        "müssen gegossen",
    ),
)


def actions_and_conditions(event):
    properties = {
        property_.get("name"): property_.get("value")
        for property_ in event.findall("./properties/property")
    }
    actions = [
        value
        for name, value in sorted(properties.items())
        if name.startswith("act")
    ]
    conditions = [
        value for name, value in properties.items() if name.startswith("cond")
    ]
    return actions, conditions


def test_each_choice_has_exactly_one_feedback_branch_and_a_skip():
    for map_name, talk_id, variable, correct, wrong in CASES:
        root = ElementTree.parse(MAPS / map_name).getroot()
        events = root.findall(".//object[@type='event']")
        talk = next(event for event in events if int(event.get("id")) == talk_id)
        actions, _ = actions_and_conditions(talk)

        assert actions[1] == f"set_variable {variable}:pending"
        assert actions[-1] == (
            f"translated_dialog_choice {correct}:{wrong}:Weiter,{variable}"
        )
        assert all(action.startswith("translated_dialog ") for action in actions[2:-1])

        for answer, feedback in ((correct, "correct"), (wrong, "wrong")):
            matching = []
            for event in events:
                branch_actions, conditions = actions_and_conditions(event)
                if f"is variable_set {variable}:{answer}" in conditions:
                    matching.append(branch_actions)
            assert len(matching) == 1
            assert matching[0] == [
                f"translated_dialog gram_{variable.split('_')[1]}_{feedback}",
                f"set_variable {variable}:done",
            ]

        skip_events = [
            event for event in events
            if f"is variable_set {variable}:Weiter"
            in actions_and_conditions(event)[1]
        ]
        if variable == "gram_homemaker_adj":
            assert len(skip_events) == 1
            assert actions_and_conditions(skip_events[0])[0] == [
                "set_variable gram_homemaker_adj:done"
            ]
        else:
            assert not skip_events
