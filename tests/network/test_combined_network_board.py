import unittest

from src.network.combined_network_board import CombinedNetworkBoard
from src.player.player_color import PlayerColor
from src.player.player_configuration import PlayerConfiguration


class TestCombinedNetworkBoard(unittest.TestCase):
    def setUp(self):
        self.board = CombinedNetworkBoard(5)
    def test_new_board(self):
        self.assertEqual(5, self.board.size)  # add assertion here
        for col in PlayerColor:
            self.assertFalse(self.board.set_pegs[col])
            self.assertEqual(len(self.board.empty_holes[col]), self.board.size*(self.board.size-2))

    def test_move_possible(self):
        for x in range( 1, self.board.size-1):
            for y in range(1, self.board.size-1):
                self.assertTrue(self.board.set_peg((x, y), PlayerColor.RED))

        self.assertTrue(self.board.move_possible(PlayerColor.RED))
        self.assertTrue(self.board.move_possible(PlayerColor.BLACK))

        for peg in self.board.sources[PlayerColor.RED]:
            self.assertTrue(self.board.set_peg(peg, PlayerColor.RED))
        for peg in self.board.targets[PlayerColor.RED]:
            self.assertTrue(self.board.set_peg(peg, PlayerColor.RED))

        self.assertFalse(self.board.move_possible(PlayerColor.RED))
        self.assertTrue(self.board.move_possible(PlayerColor.BLACK))

        for peg in self.board.sources[PlayerColor.BLACK]:
            self.assertTrue(self.board.set_peg(peg, PlayerColor.BLACK))
        for peg in self.board.targets[PlayerColor.BLACK]:
            self.assertTrue(self.board.set_peg(peg, PlayerColor.BLACK))

        self.assertFalse(self.board.move_possible(PlayerColor.BLACK))

    def test_won(self):
        self.assertTrue(self.board.set_peg((1, 0), PlayerColor.RED))
        self.assertTrue(self.board.set_peg((2, 0), PlayerColor.RED))
        self.assertTrue(self.board.set_peg((2, 2), PlayerColor.RED))
        self.assertTrue(self.board.set_peg((3, 4), PlayerColor.RED))
        self.assertTrue(self.board.set_peg((1, 4), PlayerColor.RED))
        self.assertTrue(self.board.set_peg((0, 1), PlayerColor.BLACK))
        self.assertTrue(self.board.set_peg((0, 2), PlayerColor.BLACK))
        self.assertTrue(self.board.set_peg((2, 3), PlayerColor.BLACK))
        self.assertTrue(self.board.set_peg((4, 2), PlayerColor.BLACK))

        self.assertFalse(self.board.check_won(PlayerColor.RED))
        self.assertFalse(self.board.check_won(PlayerColor.BLACK))

        self.assertTrue(self.board.add_link((1,0),(2,2),PlayerColor.RED))
        self.assertFalse(self.board.check_won(PlayerColor.RED))
        self.assertTrue(self.board.add_link((2, 2), (1, 4), PlayerColor.RED))
        self.assertTrue(self.board.check_won(PlayerColor.RED))

        #try to set crossing link
        self.assertFalse(self.board.add_link((0,2),(2,3),PlayerColor.BLACK))
        self.assertTrue(self.board.remove_link((2,2),(1,4),PlayerColor.RED))
        self.assertTrue(self.board.add_link((0, 2), (2, 3), PlayerColor.BLACK))
        self.assertTrue(self.board.add_link((4, 2), (2, 3), PlayerColor.BLACK))

        self.assertTrue(self.board.check_won(PlayerColor.BLACK))

if __name__ == '__main__':
    unittest.main()
