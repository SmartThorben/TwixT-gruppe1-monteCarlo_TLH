import random

from .abstract_ordering import Ordering
from ..twixt_board.twixt_board_data_structures import position_set


class RandomOrdering(Ordering):
    @property
    def name(self):
        return "Random Ordering"

    def sort(self, free_list: position_set, color=None, last_move: tuple[int, int] | None = None,net = None) -> list[tuple[int, int]]:
        result = list(free_list)
        random.shuffle(result)
        return result