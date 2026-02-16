from abc import ABC, abstractmethod

from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class Player(ABC):
    """
    Abstract class for all players.

    Defines the external interface for all players. get_move returns the player's next move, and sync_test_board
    gives the player the necessary information to bring its testboard upto date before the next move.

    In addition, the players color (color) and the board (board), that
    is necessary to test the  validity of the next move are common to all players.
    """

    def __init__(self, color: PlayerColor, player_type:PlayerType, board: TwixtTestBoard) -> None:
        self._color: PlayerColor = color
        self._twixt_test_board: TwixtTestBoard = board
        self._player_type: PlayerType = player_type

    @property
    def  player_type(self) -> PlayerType:
        return self._player_type

    @abstractmethod
    def get_move(self) -> Move:
        """ Returns the next move of the player.

            It is the player's responsibility to make sure that the move is valid, i.e. all is done in the right order (remove links
            before placing a peg, and placing a peg before placing links) and the individual actions are allowed
            according to the test_board.
        """
        pass

    def sync_test_board(self) -> None:
        """Synchronize the player's test board with the model of the play, i.e. its original board.

        As the player might take intermediate steps, that will not be reflected in the final move, the test_board has
        to be refreshed before the next move.
        """
        self._twixt_test_board.sync()

    @classmethod
    def _position_tupel_to_tupel(cls, pos_tupel: tuple[tuple[int, int], tuple[int, int]]) -> tuple[int, int, int, int]:
        (x1, y1), (x2, y2) = pos_tupel
        return x1, y1, x2, y2
