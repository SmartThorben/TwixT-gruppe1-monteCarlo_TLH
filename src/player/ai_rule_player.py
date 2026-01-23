from .abstract_AI_player import AIPlayer
from .move import Move


class AIRulePlayer(AIPlayer):
    """Implements the min-max algorithm with alpha-beta pruning"""

    def get_move(self) -> Move:
        pass

"""Todo"""