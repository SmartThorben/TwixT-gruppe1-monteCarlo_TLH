from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar

from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


@dataclass
class EvaluationFunction(ABC):
    _maximizing_player_color: PlayerColor
    _name: str
    _test_board: TwixtTestBoard = None
    _params: dict = field(default_factory=dict)
    _player_color: PlayerColor = None
    MAX_SCORE: ClassVar[float] = 1000
    MIN_SCORE: ClassVar[float] = -MAX_SCORE
    WON_SCORE: ClassVar[float] = MAX_SCORE+1
    DRAW_SCORE: ClassVar[float] = 0

    @property
    def name(self) -> str:
        return self._name

    @property
    def eval_params(self) -> dict:
        return self._params

    @property
    def test_board(self) -> TwixtTestBoard:
        if self._test_board is None:
            raise ValueError("set test_board before using evaluation function!")
        return self._test_board

    @test_board.setter
    def test_board(self, test_board: TwixtTestBoard):
        self._test_board = test_board

    @property
    def player_color(self) -> PlayerColor:
        if self._player_color is None:
            raise ValueError("set player_color before using evaluation function!")
        return self._player_color
    
    @player_color.setter
    def player_color(self, player_color: PlayerColor):
        self._player_color = player_color

    @abstractmethod
    def eval(self)-> float:
        """
        evaluates the current board position returns a value, the bigger, the better for the max-player,
        the smaller, the better for the min-player
        """
        pass


