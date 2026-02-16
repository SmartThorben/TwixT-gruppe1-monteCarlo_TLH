from abc import abstractmethod

from ..player.player_color import PlayerColor
from .abstract_twixt_basic_board import TwixtBasicBoard
from .abstract_twixt_game_state import TwixtGameState
from .twixt_board_data_structures import position


class TwixtTestBoard(TwixtBasicBoard,TwixtGameState):
    """
    This is a board that allows all basic operations directly and exposes the state of this board
    and the game. After every move in the game it needs to be synchronised with the model, the TwixtModelBoard
    of the game. Therefore, it has a ModelBoard it is attached to.
    """

    @abstractmethod
    def sync(self) -> None:
        """
        gets a fresh copy of all data structures from the current model board
        """
        pass

    @abstractmethod
    def link_partner_candidates(self, peg:position, color: PlayerColor) -> set[position]:
        """
        get a set of all possible link partners positions for the given peg from the
        set pegs in given color.
        """
        pass
