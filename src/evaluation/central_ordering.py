from .abstract_ordering import Ordering
from ..twixt_board.twixt_board_data_structures import position_set, position


class CentralOrdering(Ordering):
    """
    Defines a sorting order for free pegs to improve the alpha-beta cutoff of minmax tree search
    """

    def __init__(self, board_size: int):
        self._sort_order = self._create_sort_order(board_size)

    def sort(self, free_set: position_set, color=None, last_move: position | None = None, net = None) -> list[position]:
        """ gets a list of free peg positions and returns an ordered copy"""
        #free_set = set(free_list)
        return [p for p in self._sort_order if p in free_set]

    @property
    def name(self):
        return "Central Ordering"

    def _create_sort_order(self, board_size: int):
        """
        sorts all potential peg positions according to distance to board center
        """

        def _get_center_distance_measure(x: int, y: int):
            """calculates central distance squared of peg position (x,y)"""
            dx = x - center
            dy = y - center
            return dx * dx + dy * dy

        center = (board_size - 1) / 2
        score = dict()

        for i in range(board_size):
            for j in range(board_size):
                score[(i, j)] = _get_center_distance_measure(i, j)

        sort_order = sorted(score, key=lambda k: score[k])

        for i in [0, board_size - 1]:
            for j in [0, board_size - 1]:
                sort_order.remove((i, j))

        return sort_order
