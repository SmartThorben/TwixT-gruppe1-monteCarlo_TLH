from abc import ABC, abstractmethod

from ..network.combined_network import CombinedNetwork
from ..player.player_color import PlayerColor
from ..twixt_board.twixt_board_data_structures import position_set, position


class Ordering(ABC):
    """
    Defines a sorting order for free pegs to improve the alpha-beta cutoff of minmax tree search
    """
    @property
    @abstractmethod
    def name(self):
        pass

    @abstractmethod
    def sort(self, free_list: position_set, color: PlayerColor | None, last_move: position | None = None,
             net_board: CombinedNetwork | None = None) -> list[position]:
        pass
