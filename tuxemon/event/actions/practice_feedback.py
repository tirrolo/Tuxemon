# SPDX-License-Identifier: GPL-3.0
# Copyright (c) 2014-2026 William Edwards <shadowapex@gmail.com>, Benjamin Bean <superman2k5@gmail.com>
from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tuxemon.event.eventaction import EventAction
from tuxemon.locale.locale import T
from tuxemon.session import Session
from tuxemon.tools import open_dialog
from tuxemon.ui.text_formatter import TextFormatter


@final
@dataclass
class PracticeFeedbackAction(EventAction):
    """Finish an optional choice exercise in the same talk event.

    Use after ``translated_dialog_choice``. The question's translation prefix
    must have ``_correct`` and ``_wrong`` entries. ``Weiter`` and an escaped
    choice leave without feedback or money changes. A first correct answer
    earns the reward; a wrong answer costs the penalty if the wallet can pay.

    Script usage::

        practice_feedback <prefix>,<answer_variable>,<correct>,<claim_variable>[,<reward>,<penalty>]
    """

    name = "practice_feedback"
    prefix: str
    answer_variable: str
    correct: str
    claim_variable: str
    reward: int = 2
    penalty: int = 1

    def start(self, session: Session) -> None:
        player = session.player
        answer = player.game_variables.get(self.answer_variable, "pending")
        if answer in ("pending", "Weiter", "done"):
            self.stop()
            return

        player.game_variables.set(self.answer_variable, "done")
        money_key = None
        if answer == self.correct:
            feedback_key = f"{self.prefix}_correct"
            if not player.game_variables.has(self.claim_variable):
                if self.reward > 0:
                    session.client.event_engine.execute_action(
                        "modify_money", ["player", str(self.reward)], True
                    )
                    money_key = "gram_npc_reward"
                player.game_variables.set(self.claim_variable, "yes")
            else:
                money_key = "gram_npc_repeat"
        else:
            feedback_key = f"{self.prefix}_wrong"
            wallet = player.money_controller.money_manager.get_money()
            if self.penalty > 0 and wallet >= self.penalty:
                session.client.event_engine.execute_action(
                    "modify_money", ["player", str(-self.penalty)], True
                )
                money_key = "gram_npc_penalty"
            else:
                money_key = "gram_npc_no_money"

        formatter = TextFormatter(session, T)
        pages = list(formatter.paginate_translation(feedback_key))
        if money_key:
            pages.extend(formatter.paginate_translation(money_key))
        open_dialog(client=session.client, text=pages)

    def update(self, session: Session, dt: float) -> None:
        if "DialogState" not in session.client.active_state_names:
            self.stop()
