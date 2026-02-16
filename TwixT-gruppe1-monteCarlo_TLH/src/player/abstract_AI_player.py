from abc import ABC

from .abstract_player import Player
from .player_color import PlayerColor
from .player_type import PlayerType
from ..evaluation.abstract_evaluation_function import EvaluationFunction
from ..evaluation.abstract_ordering import Ordering
from ..evaluation.no_evaluation import NoEvaluation
from ..evaluation.no_ordering import NoOrdering
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class AIPlayer(Player, ABC):
    def __init__(self, color: PlayerColor, player_type: PlayerType, board: TwixtTestBoard,
                 eval_function: EvaluationFunction = None, ordering: Ordering = None, params: dict = {}):

        super().__init__(color, player_type, board)

        self._eval_function: EvaluationFunction = eval_function if eval_function else NoEvaluation()

        # initialize the evaluation with the players test_board
        self._eval_function.test_board = self._twixt_test_board

        self._ordering: Ordering = ordering if ordering else NoOrdering()
        self._parameters = params if params else dict()

        self._parameters["evaluation function"] = self._eval_function.name
        if self._eval_function.eval_params:
            self._parameters["evaluation function parameters"] = self._eval_function.eval_params

    @property
    def parameters(self):
        return self._parameters

    @property
    def twixt_test_board(self):
        return self._twixt_test_board

    @property
    def eval_function(self):
        return self._eval_function

    @property
    def color(self):
        return self._color
