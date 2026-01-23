from abc import ABC, abstractmethod

from ..player.player_color import PlayerColor
from .abstract_twixt_board_state import TwixtBoardState
from .twixt_board_data_structures import peg_sets, position


class TwixtBasicBoard(TwixtBoardState, ABC):
    """
    Interface for basic, atomic board operations and state of the Twixt board, as far as it
    is exposed.
    """
    @property
    @abstractmethod
    def empty_holes(self) -> peg_sets:
        """allowed peg positions that are empty for both players"""
        pass

    @abstractmethod
    def set_peg(self, peg: position, color: PlayerColor) -> bool:
        """
        set a peg on the board if the rules of Twixt are satisfied and
        return true if this is successful else false and leave the board unchanged.
        """
        pass

    @abstractmethod
    def remove_peg(self, peg: position, color: PlayerColor) -> bool:
        """
        remove peg if the rules of Twixt are satisfied and
        return true if this is successful else false and leave the board unchanged.
        """
        pass

    @abstractmethod
    def add_link(self, peg1: position, peg2: position, color: PlayerColor) -> bool:
        """
        adds a link from peg1 to peg2 if the rules of Twixt are satisfied and
        return true if this is successful else false and leave the board unchanged.
        """
        pass

    @abstractmethod
    def remove_link(self, peg1: position, peg2: position, color: PlayerColor)->bool:
        """
        removes a link from peg1 and peg2 if the rules of Twixt are satisfied and
        return true if this is successful else false and leave the board unchanged.
        """
        pass
