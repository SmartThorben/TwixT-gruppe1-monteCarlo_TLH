import unittest
from unittest.mock import patch

from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard
from src.player.player_color import PlayerColor
from src.player.test_board_facade import TestBoardFacade


class TestBoardFacadeBoardIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self._size = 25
        self.model_board = ModelBoard(self._size)
        self.test_board = TestBoardFacade(PlayerColor.BLACK, TestBoard(self.model_board))

    def tearDown(self):
        self.test_board = None
        self.model_board = None

    def test_create_without_params(self):
        with self.assertRaises(TypeError):
            f = TestBoardFacade()

    def test_create_with_params(self):
        self.assertIsInstance(self.test_board, TestBoardFacade)

    def test_returns_size_of_test_board(self):
        self.assertEqual(self.test_board.size, self._size)

    def test_sync(self):
        col = 2
        row = 3
        self.test_board.sync()
        self.assertIsNone(self.model_board.pegs[row][col])
        self.assertTrue(self.model_board.set_peg(col, row, PlayerColor.BLACK.as_bool))
        self.assertEqual(self.model_board.pegs[col][row], PlayerColor.BLACK.as_bool)

        self.test_board.sync()
        self.assertEqual(self.test_board._test_board.pegs[col][row], PlayerColor.BLACK.as_bool)

    def test_set_peg_empty_board_allowed_position(self):
        self.assertTrue(self.test_board.set_peg((1, 3)))

    def test_set_peg_double(self):
        self.assertTrue(self.test_board.set_peg((1, 3)))
        self.assertFalse(self.test_board.set_peg((1, 3)))

    def test_set_peg_outside_board(self):
        self.assertFalse(self.test_board.set_peg((self._size, 3)))

    def test_set_peg_on_own_boarders(self):
        self.assertTrue(self.test_board.set_peg((0, 3)))
        self.assertTrue(self.test_board.set_peg((self._size - 1, 3)))

    def test_set_peg_on_others_boarders(self):
        self.assertFalse(self.test_board.set_peg((3, 0)))
        self.assertFalse(self.test_board.set_peg((3, self._size - 1)))

    def test_add_link_with_existing_pegs_same_color(self):
        self.assertTrue(self.test_board.set_peg((1, 3)))
        self.assertTrue(self.test_board.set_peg((3, 4)))
        self.assertTrue(self.test_board.add_link(((1, 3), (3, 4))))

    def test_add_link_with_existing_pegs_different_color(self):
        self.assertTrue(self.test_board.set_peg((1, 3)))
        self.assertTrue(self.model_board.set_peg(3, 4, PlayerColor.RED.as_bool))

        self.assertFalse(self.test_board.add_link(((1, 3), (3, 4))))

    def test_add_crossing_link_with_existing_pegs(self):
        # steine und korrekte Verbindung dazwischen
        first_link = ((2, 2), (4, 3))
        peg1, peg2 = first_link
        self.assertTrue(self.test_board.set_peg(peg1))
        self.assertTrue(self.test_board.set_peg(peg2))
        self.assertTrue(self.test_board.add_link(first_link))

        # Es gibt 9 verbotene Verbindungen, die dies schneiden

        crossing_links = [((2, 1), (3, 3)), ((3, 1), (2, 3)), ((4, 1), (3, 3)), ((3, 2), (1, 3)),
                          ((3, 2), (2, 4)), ((3, 2), (4, 4)), ((4, 2), (2, 3)), ((4, 2), (3, 4)), ((5, 2), (3, 3)), ]

        # Versuch alle diese 9 Verbindungen zu setzen, was nicht klappen darf
        for link in crossing_links:
            with self.subTest(link=link):
                p1, p2 = link
                self.test_board.set_peg(p1)
                self.test_board.set_peg(p2)
                self.assertFalse(self.test_board.add_link(link), f"{link} is a crossing link for {first_link}")

    def test_add_link_with_not_existing_peg(self):
        self.assertTrue(self.test_board.set_peg((3, 4)))
        self.assertFalse(self.test_board.add_link(((1, 3), (3, 4))))

    def test_remove_existing_link(self):
        self.assertTrue(self.test_board.set_peg((1, 3)))
        self.assertTrue(self.test_board.set_peg((3, 4)))
        self.assertTrue(self.test_board.add_link(((1, 3), (3, 4))))

        self.assertTrue(self.test_board.remove_link(((1, 3), (3, 4))))

    def test_remove_missing_link(self):
        self.assertFalse(self.test_board.remove_link(((1, 3), (3, 4))))

    def test_move_possible_empty_board(self):
        self.assertTrue(self.test_board.move_possible())

    @patch('src.player.test_board_facade.TestBoard.move_possible')
    def test_move_impossible(self, move_possible_mock):
        move_possible_mock.return_value = False
        self.assertFalse(self.test_board.move_possible())


if __name__ == '__main__':
    unittest.main()
