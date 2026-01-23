""" Test AI player from Random Player and dummy evaluation function"""
from .abstract_AI_player import AIPlayer
from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType
from .random_player import RandomPlayer
from ..evaluation.no_evaluation import NoEvaluation
from ..evaluation.no_ordering import NoOrdering
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class AIRandomPlayer(AIPlayer):
    def __init__(self, color: PlayerColor, test_board: TwixtTestBoard):
        super().__init__(color, PlayerType.RANDOM, test_board,NoEvaluation(), NoOrdering(),{"my_param": "nix"})
        self._random_player = RandomPlayer(color, test_board)

    def get_move(self) -> Move:
        return self._random_player.get_move()
