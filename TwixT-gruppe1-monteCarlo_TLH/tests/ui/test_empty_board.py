import unittest
from unittest.mock import MagicMock
from matplotlib import pyplot as plt
import matplotlib.testing.compare

from src.ui import UI

class test_empty_board(unittest.TestCase):
    def test_compare_empty_board(self):
        m = [[None for _ in range(23)] for _ in range(23)]
        c = MagicMock()
        c._board.size = 23
        c._board.pegs = m
        ui = UI(c)
        plt.savefig("./tests/ui/output/test_compare_empty_board_23.png")
        self.assertIsNone(matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_23.png", "./tests/ui/output/test_compare_empty_board_23.png", 0.001))

    def test_compare_empty_board(self):
        m = [[None for _ in range(10)] for _ in range(10)]
        c = MagicMock()
        c._board.size = 10
        c._board.pegs = m
        ui = UI(c)
        plt.savefig("./tests/ui/output/test_compare_empty_board_10.png")
        self.assertIsNone(matplotlib.testing.compare.compare_images("./tests/ui/resources/test_compare_empty_board_10.png",
                                                                    "./tests/ui/output/test_compare_empty_board_10.png",
                                                                    0.001))


