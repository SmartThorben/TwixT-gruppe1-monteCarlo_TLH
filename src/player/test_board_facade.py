from src.board.test_board import TestBoard
from src.player.player_color import PlayerColor


class TestBoardFacade:
    """ Compatibility between Player and TestBoard Syntax"""

    def __init__(self, player_color: PlayerColor, board: TestBoard):
        self._is_red: bool = player_color.as_bool
        self._test_board: TestBoard = board

    @property
    def size(self):
        return self._test_board.size

    def remove_link(self, link: tuple[tuple[int, int], tuple[int, int]]) -> bool:
        ((x1, y1), (x2, y2)) = link

        return self._test_board.remove_link(x1, y1, x2, y2, self._is_red)

    def add_link(self, link: tuple[tuple[int, int], tuple[int, int]]) -> bool:
        ((x1, y1), (x2, y2)) = link

        return self._test_board.add_link(x1, y1, x2, y2, self._is_red)

    def set_peg(self, position: tuple[int, int]) -> bool:
        x, y = position
        return self._test_board.set_peg(x, y, self._is_red)

    def sync(self):
        self._test_board.sync()

    def move_possible(self):
        return self._test_board.move_possible(self._is_red)
