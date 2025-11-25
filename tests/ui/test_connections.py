import unittest
from unittest.mock import MagicMock
from matplotlib import pyplot as plt
import matplotlib.testing.compare

from src.ui import UI

class test_connections(unittest.TestCase):
    def test_one_connection(self):
        m = [[None for _ in range(23)] for _ in range(23)]
        m[2][2] = False
        m[4][3] = False
        c = MagicMock()
        c._board.size = 23
        c._board.pegs = m
        c._board.links = [(2,2,4,3, False)]
        ui = UI(c)
        ui.update_view(c._board)
        plt.savefig("./tests/ui/output/test_compare_empty_board_23_one_con.png")
        self.assertIsNone(matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_23_one_con.png", "./tests/ui/output/test_compare_empty_board_23_one_con.png", 0))

    def test_two_connection(self):
        m = [[None for _ in range(23)] for _ in range(23)]
        m[2][2] = False
        m[4][3] = False
        m[8][8] = True
        m[10][9] = True
        c = MagicMock()
        c._board.size = 23
        c._board.pegs = m
        c._board.links = [(2, 2, 4, 3, False),(8, 8, 10, 9, True)]
        ui = UI(c)
        ui.update_view(c._board)
        plt.savefig("./tests/ui/output/test_compare_empty_board_23_two_con.png")
        self.assertIsNone(
            matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_23_two_con.png",
                                                      "./tests/ui/output/test_compare_empty_board_23_two_con.png", 0))

