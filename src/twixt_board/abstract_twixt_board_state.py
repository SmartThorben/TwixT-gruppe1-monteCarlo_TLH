from abc import ABC, abstractmethod

from .twixt_board_data_structures import peg_sets, link_sets
from .twixt_board_type import TwixtBoardType


class TwixtBoardState(ABC):
    """
    Interface for the state of a board exposed by the TwixtModelBoard and the TwixtBasicBoard
    """

    @property
    @abstractmethod
    def board_type(self) -> TwixtBoardType:
        pass

    @property
    @abstractmethod
    def size(self) -> int:
        """ size of the board in one direction """
        pass


    @property
    @abstractmethod
    def set_pegs(self)-> peg_sets:
        """ pegs that are currently set on the board """
        pass

    @property
    @abstractmethod
    def links(self) -> link_sets:
        """ links that are currently set on the board """
        pass

