from src.evaluation.abstract_ordering import Ordering
from src.twixt_board.twixt_board_data_structures import position_set


class RingOrdering(Ordering):
    def __init__(self, board_size):
        self.center = (board_size - 1) / 2

    @property
    def name(self):
        return "Ring Ordering"

    def sort(self, free_list:position_set, color=None, last_move: tuple[int, int] | None = None, net = None):
        def ring(x, y):
            dx = abs(x - self.center)
            dy = abs(y - self.center)
            return int(max(dx, dy))  

        return sorted(free_list, key=lambda p: ring(*p))