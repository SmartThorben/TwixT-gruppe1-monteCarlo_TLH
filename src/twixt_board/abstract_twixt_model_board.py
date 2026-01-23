from abc import abstractmethod

from ..player.move import Move
from .abstract_twixt_board_observer import TwixtBoardObserver
from .abstract_twixt_board_state import TwixtBoardState
from .abstract_twixt_game_state import TwixtGameState
from .twixt_board_data_structures import peg_sets, link_sets


class TwixtModelBoard(TwixtGameState, TwixtBoardState):
    """ The model board has a basic board that stores the actual game position. It
    provides operations to check the games state and show the set pegs and links.
    It does not allow to change pegs and links on detail level but to send whole moves to
    the board. It is observed by the controller or other and informs the observer(s) if moves
    are done. It provides methods necessary for the testboard to copy the state to it during a sync.
    """

    @abstractmethod
    def register_observer(self, observer:TwixtBoardObserver) -> None:
        """Register an  observer"""
        pass

    @abstractmethod
    def do_move(self, move: Move) -> bool:
        """ As defined in the move, sets a peg and adds and removes links if successful remove true else false"""
        pass

    @abstractmethod
    def copy_set_pegs(self) -> peg_sets:
        """ returns a copy of the set pegs"""
        pass

    @abstractmethod
    def copy_empty_holes(self) -> peg_sets:
        """ returns a copy of the empty holes"""
        pass

    @abstractmethod
    def copy_links(self) -> link_sets:
        """ returns a copy of the links"""
        pass

