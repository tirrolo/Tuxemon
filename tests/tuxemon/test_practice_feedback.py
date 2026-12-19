"""The shared choice feedback keeps practice optional and money bounded."""

from types import SimpleNamespace
from unittest.mock import patch

from tuxemon.event.actions.practice_feedback import PracticeFeedbackAction
from tuxemon.event.eventaction import ActionManager


class Variables(dict):
    def has(self, key):
        return key in self

    def set(self, key, value):
        self[key] = value


class Wallet:
    def __init__(self, money=4):
        self.money = money

    def get_money(self):
        return self.money


def make_session(answer="richtig", money=4):
    variables = Variables({"practice_answer": answer})
    wallet = Wallet(money)
    calls = []

    def execute_action(name, parameters, skip):
        calls.append((name, parameters, skip))
        wallet.money += int(parameters[1])

    player = SimpleNamespace(
        game_variables=variables,
        money_controller=SimpleNamespace(money_manager=wallet),
    )
    client = SimpleNamespace(
        event_engine=SimpleNamespace(execute_action=execute_action),
        active_state_names=["DialogState"],
    )
    return SimpleNamespace(player=player, client=client), calls, wallet


def exercise():
    return PracticeFeedbackAction(
        "gram_hub_ging", "practice_answer", "richtig", "practice_claimed", 2, 1
    )


def start_with_fake_dialog(action, session):
    seen = []
    with patch(
        "tuxemon.event.actions.practice_feedback.TextFormatter"
    ) as formatter, patch(
        "tuxemon.event.actions.practice_feedback.open_dialog"
    ) as open_dialog:
        formatter.return_value.paginate_translation.side_effect = lambda key: [key]
        action.start(session)
        seen.extend(open_dialog.call_args_list)
    return seen


def test_first_correct_answer_pays_once_and_shows_explanation():
    session, calls, wallet = make_session()
    dialogs = start_with_fake_dialog(exercise(), session)
    assert calls == [("modify_money", ["player", "2"], True)]
    assert wallet.money == 6
    assert session.player.game_variables["practice_claimed"] == "yes"
    assert session.player.game_variables["practice_answer"] == "done"
    assert dialogs[0].kwargs["text"] == ["gram_hub_ging_correct", "gram_npc_reward"]

    session.player.game_variables["practice_answer"] = "richtig"
    dialogs = start_with_fake_dialog(exercise(), session)
    assert len(calls) == 1
    assert dialogs[0].kwargs["text"] == ["gram_hub_ging_correct", "gram_npc_repeat"]


def test_wrong_answer_costs_only_available_money():
    session, calls, wallet = make_session("falsch", money=1)
    dialogs = start_with_fake_dialog(exercise(), session)
    assert wallet.money == 0
    assert calls == [("modify_money", ["player", "-1"], True)]
    assert dialogs[0].kwargs["text"] == ["gram_hub_ging_wrong", "gram_npc_penalty"]

    session.player.game_variables["practice_answer"] = "falsch"
    dialogs = start_with_fake_dialog(exercise(), session)
    assert wallet.money == 0 and len(calls) == 1
    assert dialogs[0].kwargs["text"] == ["gram_hub_ging_wrong", "gram_npc_no_money"]


def test_skip_or_escape_has_no_feedback_or_money_change():
    for answer in ("Weiter", "pending"):
        session, calls, wallet = make_session(answer)
        dialogs = start_with_fake_dialog(exercise(), session)
        assert not dialogs and not calls and wallet.money == 4
        assert session.player.game_variables["practice_answer"] == answer


def test_action_is_available_to_installed_event_parser():
    action = ActionManager().get_action(
        "practice_feedback",
        ["gram_hub_ging", "practice_answer", "ging", "practice_claimed", "2", "1"],
    )
    assert isinstance(action, PracticeFeedbackAction)
    assert (action.reward, action.penalty) == (2, 1)
