from .abstract_ordering import Ordering
from ..player.player_color import PlayerColor
from ..twixt_board.twixt_board_data_structures import position_set


class NoOrdering(Ordering):
    """
    Defines a sorting order for free pegs to improve the alpha-beta cutoff of minmax tree search
    """
    @property
    def name(self):
        return "No Ordering"

    def sort(self, free_list: position_set, color: PlayerColor | None = None, last_move: tuple[int, int] | None = None, net = None) -> list[tuple[int, int]]:
        """ gets a list of free peg positions and returns an ordered copy"""
        return list(free_list)