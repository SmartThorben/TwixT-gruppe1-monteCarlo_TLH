import unittest
from unittest.mock import patch, Mock

from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard
from src.network.combined_network_model_board import CombinedNetworkModelBoard
from src.network.combined_network_test_board import CombinedNetworkTestBoard
from src.player.player_color import PlayerColor
from src.player.test_board_facade_one import TestBoardFacade


class TestBoardFacadeBoardIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self._size = 25
        self._model_board = ModelBoard(self._size)
        self._model_net = CombinedNetworkModelBoard(self._size)
        self._facade = TestBoardFacade(PlayerColor.BLACK, TestBoard(self._model_board), CombinedNetworkTestBoard(self._model_net))

    def tearDown(self):
        self._facade = None
        self._model_board = None

    def test_create_without_params(self):
        with self.assertRaises(TypeError):
            f = TestBoardFacade()

    def test_create_with_params(self):
        self.assertIsInstance(self._facade, TestBoardFacade)

    def test_returns_size_of_test_board(self):
        self.assertEqual(self._facade.size, self._size)

    def test_sync(self):
        col = 2
        row = 3
        self._facade.sync()
        if TestBoardFacade.USE_BOARD:
            self.assertIsNone(self._model_board.pegs[row][col])
            self.assertTrue(self._model_board.set_peg(col, row, PlayerColor.BLACK.as_bool))
            self.assertEqual(self._model_board.pegs[col][row], PlayerColor.BLACK.as_bool)
        else:
            self.assertNotIn((col,row),self._model_net.set_pegs[PlayerColor.BLACK])
            self.assertTrue(self._model_net._net_board.set_peg((col, row), PlayerColor.BLACK))
            self.assertIn((col,row),self._model_net.set_pegs[PlayerColor.BLACK])
        self._facade.sync()
        if TestBoardFacade.USE_BOARD:
            self.assertEqual(self._facade._test_board.pegs[col][row], PlayerColor.BLACK.as_bool)
        else:
            self.assertIn((col,row),self._facade._net_board.set_pegs[PlayerColor.BLACK])

    def test_set_peg_empty_board_allowed_position(self):
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))

    def test_set_peg_double(self):
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))
        self.assertFalse(self._facade.set_peg((1, 3),PlayerColor.BLACK))

    def test_set_peg_outside_board(self):
        self.assertFalse(self._facade.set_peg((self._size, 3),PlayerColor.BLACK))

    def test_set_peg_on_own_boarders(self):
        self.assertTrue(self._facade.set_peg((0, 3),PlayerColor.BLACK))
        self.assertTrue(self._facade.set_peg((self._size - 1, 3),PlayerColor.BLACK))

    def test_set_peg_on_others_boarders(self):
        self.assertFalse(self._facade.set_peg((3, 0),PlayerColor.BLACK))
        self.assertFalse(self._facade.set_peg((3, self._size - 1),PlayerColor.BLACK))

    def test_add_link_with_existing_pegs_same_color(self):
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))
        self.assertTrue(self._facade.set_peg((3, 4),PlayerColor.BLACK))
        self.assertTrue(self._facade.add_link((1, 3), (3, 4),PlayerColor.BLACK))

    def test_add_link_with_existing_pegs_different_color(self):
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))
        self.assertTrue(self._model_board.set_peg(3, 4, PlayerColor.RED.as_bool))

        self.assertFalse(self._facade.add_link((1, 3), (3, 4),PlayerColor.BLACK))

    def test_add_crossing_link_with_existing_pegs(self):
        # steine und korrekte Verbindung dazwischen
        first_link = ((2, 2), (4, 3))
        peg1, peg2 = first_link
        self.assertTrue(self._facade.set_peg(peg1,PlayerColor.BLACK))
        self.assertTrue(self._facade.set_peg(peg2,PlayerColor.BLACK))
        self.assertTrue(self._facade.add_link(peg1,peg2,PlayerColor.BLACK))

        # Es gibt 9 verbotene Verbindungen, die dies schneiden

        crossing_links = [((2, 1), (3, 3)), ((3, 1), (2, 3)), ((4, 1), (3, 3)), ((3, 2), (1, 3)),
                          ((3, 2), (2, 4)), ((3, 2), (4, 4)), ((4, 2), (2, 3)), ((4, 2), (3, 4)), ((5, 2), (3, 3)), ]

        # Versuch alle diese 9 Verbindungen zu setzen, was nicht klappen darf
        for link in crossing_links:
            with self.subTest(link=link):
                p1, p2 = link
                self._facade.set_peg(p1,PlayerColor.BLACK)
                self._facade.set_peg(p2,PlayerColor.BLACK)
                self.assertFalse(self._facade.add_link(p1,p2,PlayerColor.BLACK), f"{link} is a crossing link for {first_link}")

    def test_add_link_with_not_existing_peg(self):
        self.assertTrue(self._facade.set_peg((3, 4),PlayerColor.BLACK))
        self.assertFalse(self._facade.add_link((1, 3), (3, 4),PlayerColor.BLACK))

    def test_remove_existing_link(self):
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))
        self.assertTrue(self._facade.set_peg((3, 4),PlayerColor.BLACK))
        self.assertTrue(self._facade.add_link((1, 3), (3, 4),PlayerColor.BLACK))

        self.assertTrue(self._facade.remove_link((1, 3), (3, 4),PlayerColor.BLACK))

    def test_remove_missing_link(self):
        self.assertFalse(self._facade.remove_link(  (1, 3), (3, 4),PlayerColor.BLACK))

    def test_move_possible_empty_board(self):
        self.assertTrue(self._facade.move_possible(PlayerColor.BLACK))

    @patch('src.player.test_board_facade_one.TestBoard.move_possible')
    def test_move_impossible(self, move_possible_mock):
        move_possible_mock.return_value = False
        self._facade._net_board = Mock()
        self._facade._net_board.move_possible.return_value = False

        self.assertFalse(self._facade.move_possible(PlayerColor.BLACK))

    def test_peg_lists_empty_board(self):
        self.assertSetEqual(set(),self._facade.set_pegs[PlayerColor.BLACK])
        self.assertSetEqual(set(),self._facade.set_pegs[PlayerColor.RED])

        for i in range(1,self._facade.size-1):
            for j in range(1,self._facade.size-1):
                self.assertIn((i,j),self._facade.empty_holes[PlayerColor.BLACK])
                self.assertIn((i,j),self._facade.empty_holes[PlayerColor.RED])

        for i in range(1,self._facade.size-1):
            for j in [0,self._facade.size-1]:
                self.assertIn((i, j), self._facade.empty_holes[PlayerColor.RED])

        for i in [0,self._facade.size-1]:
            for j in range(1,self._facade.size-1):
                self.assertIn((i, j), self._facade.empty_holes[PlayerColor.BLACK])
    def test_set_peg_with_color(self):
        black_free = self._facade.empty_holes[PlayerColor.BLACK]
        red_free = self._facade.empty_holes[PlayerColor.RED]

        black_pegs = self._facade.set_pegs[PlayerColor.BLACK]
        red_pegs = self._facade.set_pegs[PlayerColor.RED]

        # without border
        self.assertIn((1,3),black_free)
        self.assertIn((1,3),red_free)
        self.assertNotIn((1,3),black_pegs)
        self.assertNotIn((1,3),red_pegs)

        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))

        self.assertNotIn((1, 3), black_free)
        self.assertNotIn((1, 3), red_free)
        self.assertIn((1, 3), black_pegs)
        self.assertNotIn((1, 3), red_pegs)

        # red border
        self.assertTrue(self._facade.set_peg((1, 0),PlayerColor.RED))

        self.assertNotIn((1, 0), black_free)
        self.assertNotIn((1, 0), red_free)
        self.assertNotIn((1, 0), black_pegs)
        self.assertIn((1, 0), red_pegs)

        # black border
        self.assertTrue(self._facade.set_peg((0, 1),PlayerColor.BLACK))

        self.assertNotIn((0,1), black_free)
        self.assertNotIn((0,1), red_free)
        self.assertIn((0,1), black_pegs)
        self.assertNotIn((0,1), red_pegs)

    def test_remove_peg_with_color(self):
        black_free = self._facade.empty_holes[PlayerColor.BLACK]
        red_free = self._facade.empty_holes[PlayerColor.RED]

        black_pegs = self._facade.set_pegs[PlayerColor.BLACK]
        red_pegs = self._facade.set_pegs[PlayerColor.RED]

        # pegs in the middle and on both borders
        self.assertTrue(self._facade.set_peg((1, 3),PlayerColor.BLACK))
        self.assertTrue(self._facade.set_peg((1, 0),PlayerColor.RED))
        self.assertTrue(self._facade.set_peg((0, 1),PlayerColor.BLACK))

        self.assertTrue(self._facade.remove_peg((1, 3),PlayerColor.BLACK))
        self.assertIn((1, 3), black_free)
        self.assertIn((1, 3), red_free)

        self.assertNotIn((1,3), black_pegs)
        self.assertNotIn((1,3), red_pegs)

        # red border
        self.assertTrue(self._facade.remove_peg((1, 0), PlayerColor.RED))

        self.assertIn((1, 0), red_free)
        self.assertNotIn((1, 0), black_free)

        self.assertNotIn((1,0), black_pegs)
        self.assertNotIn((1,0), red_pegs)

        self.assertTrue(self._facade.remove_peg((0, 1),PlayerColor.BLACK))

        self.assertNotIn((0,1), red_free)
        self.assertIn((0, 1), black_free)

        self.assertNotIn((0,1), black_pegs)
        self.assertNotIn((0,1), red_pegs)

if __name__ == '__main__':
    unittest.main()
