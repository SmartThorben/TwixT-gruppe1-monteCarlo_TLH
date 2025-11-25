import unittest
from unittest.mock import MagicMock
from matplotlib import pyplot as plt
import matplotlib.testing.compare

from src.ui import UI

class test_only_pegs(unittest.TestCase):
    def test_one_peg(self):
        m = [[None for _ in range(23)] for _ in range(23)]
        m[2][2] = False
        c = MagicMock()
        c._board.size = 23
        c._board.pegs = m
        ui = UI(c)
        ui.update_view(c._board)
        plt.savefig("./tests/ui/output/test_compare_empty_board_23_one_peg.png")
        self.assertIsNone(matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_23_one_peg.png", "./tests/ui/output/test_compare_empty_board_23_one_peg.png", 0))

    def test_two_peg(self):
        m = [[None for _ in range(23)] for _ in range(23)]
        m[2][2] = False
        m[4][4] = True
        c = MagicMock()
        c._board.size = 23
        c._board.pegs = m
        ui = UI(c)
        ui.update_view(c._board)
        plt.savefig("./tests/ui/output/test_compare_empty_board_23_two_peg.png")
        self.assertIsNone(matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_23_two_peg.png", "./tests/ui/output/test_compare_empty_board_23_two_peg.png", 0))
