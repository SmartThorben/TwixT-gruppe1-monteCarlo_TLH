from abc import ABC, abstractmethod

from src.board.test_board import TestBoard
from src.player.move import Move
from src.player.player_color import PlayerColor
from src.player.test_board_facade import TestBoardFacade


class Player(ABC):
    """
    Abstract class for all players.

    Defines the external interface for all players. get_move returns the player's next move, and sync_test_board
    gives the player the necessary information to bring its testboard upto date before the next move.

    In addition, the players color (color) and the board (board), that
    is necessary to test the  validity of the next move are common to all players.
    """

    def __init__(self, color: PlayerColor, board: TestBoard) -> None:
        self._color: PlayerColor = color
        self._test_board: TestBoardFacade = TestBoardFacade(color, board)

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
        self._test_board.sync()

    @classmethod
    def _position_tupel_to_tupel(cls, pos_tupel: tuple[tuple[int, int], tuple[int, int]]) -> tuple[int, int, int, int]:
        (x1, y1), (x2, y2) = pos_tupel
        return (x1, y1, x2, y2)
