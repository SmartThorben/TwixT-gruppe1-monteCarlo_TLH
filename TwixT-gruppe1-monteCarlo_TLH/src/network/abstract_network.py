from abc import abstractmethod, ABC

from ..twixt_board.twixt_board_data_structures import nets, peg_sets


class Network(ABC):
    """
    Interface for networks

    Exposes:
    - Network data: networks, sources and targets and named link weights (POSSIBLE, LINKED for network algorithms
    - methods to set and remove pegs and links
    - sets of set and possible pegs and set links
    """

    # Values for link weights: we want to count the possible links, set links are for free

    POSSIBLE: int = 1
    LINKED: int = 0

    @property
    @abstractmethod
    def networks(self) -> nets:
        """ links and peg network"""
        pass

    @property
    @abstractmethod
    def sources(self) -> peg_sets:
        """ pegs directly reachable from the source of the network"""
        pass

    @property
    @abstractmethod
    def targets(self) -> peg_sets:
        """ pegs directly reachable from the target of the network"""
        pass



