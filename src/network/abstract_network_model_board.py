from abc import ABC, abstractmethod

from ..twixt_board.twixt_board_data_structures import nets, peg_sets


class NetworkModelBoard(ABC):
    """
    Additional interface for a network based model board.
    allows copying the additional network data structures
    """

    @abstractmethod
    def copy_networks(self) -> nets:
        """ returns a copy of the link networks"""
        pass

    @abstractmethod
    def copy_sources(self) -> peg_sets:
        """ returns a copy of the network sources"""
        pass

    @abstractmethod
    def copy_targets(self) -> peg_sets:
        """ returns a copy of the network targets"""
        pass
