import unittest
from unittest import mock
from unittest.mock import Mock, patch

from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard
from src.player.move import Move
from src.player.player_color import PlayerColor
from src.player.random_player import RandomPlayer
from src.player.test_board_facade import TestBoardFacade


class TestRandomPlayerMockBoardOnly(unittest.TestCase):
    def setUp(self) -> None:
        board = Mock(spec=TestBoardFacade)
        board.size = 24
        self._player = RandomPlayer(PlayerColor.BLACK, board)

    def test_no_create_random_player_without_color(self):
        with self.assertRaises(TypeError):
            _wrong_player = RandomPlayer()

    def test_create_random_player_with_color(self):
        self.assertEqual(self._player._color, PlayerColor.BLACK)
        self.assertIsInstance(self._player._test_board, TestBoardFacade)
        self.assertEqual(len(self._player._pegs), 0)

    def test_sync_test_board(self):
        self._player.sync_test_board()

    def test_get_move_color_and_peg(self):
        move = self._player.get_move()
        self.assertIsNotNone(move)
        self.assertEqual(move.player_color_char, PlayerColor.BLACK.as_char)
        self.assertIsInstance(move.position_of_peg, tuple)
        x, y = move.position_of_peg
        self.assertLess(x, self._player._test_board.size)
        self.assertLess(y, self._player._test_board.size)
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)
        self.assertEqual(len(self._player._pegs), 1)

    def test_get_move_add_links(self):
        move = self._player.get_move()
        self.assertEqual(len(move.links_to_add), 0)

        move = self._player.get_move()
        self.assertLessEqual(len(move.links_to_add), 1)

    @patch('src.player.test_board_facade.TestBoardFacade.move_possible')
    def test_throws_if_no_move_possible(self, move_possible_mock):
        move_possible_mock.return_value = False
        with self.assertRaises(RuntimeError):
            self._player.get_move()


class TestRandomPlayerMockRandom(unittest.TestCase):

    def setUp(self) -> None:
        self._board_size = 7
        self._player = RandomPlayer(PlayerColor.BLACK, TestBoard(ModelBoard(self._board_size)))

    def _assertEqualMove(self, move_test: Move, move_expected: Move):
        self.assertEqual(move_expected.player_color_char, move_test.player_color_char, "wrong player_color_char")
        self.assertIsInstance(move_test.position_of_peg, tuple, "peg no Tupel")
        self.assertIsNotNone(move_test.position_of_peg, "empty position_of_peg")
        self.assertEqual(move_expected.position_of_peg, move_test.position_of_peg, "wrong position_of_peg")

        test_add_links = set()
        for link in move_test.links_to_add:
            test_add_links.add(frozenset(link))

        expected_add_links = set()
        for link in move_expected.links_to_add:
            expected_add_links.add(frozenset(link))

        self.assertEqual(test_add_links, expected_add_links, "wrong add_links")

    _side_seq = [0, 2, 2, 1, 4, 0, 2, 3, 4, 2]

    @mock.patch('src.player.random_player.random.randrange', side_effect=_side_seq)
    def test_get_move(self, testmethod):
        # first peg
        move = self._player.get_move()
        move_expected = Move('B', (0, 2), [], [])
        self._assertEqualMove(move, move_expected)

        # second peg and first link
        move = self._player.get_move()
        move_expected = Move('B', (2, 1), [], [((0, 2, 2, 1))])
        self._assertEqualMove(move, move_expected)

        # one forbidden peg in mock sequence, set 3rd peg
        move = self._player.get_move()
        move_expected = Move('B', (2, 3), [], [((0, 2, 2, 3))])
        self._assertEqualMove(move, move_expected)

        # find 2 links
        move = self._player.get_move()
        move_expected = Move('B', (4, 2), [], [((4, 2, 2, 1)), ((2, 3, 4, 2))])
        self._assertEqualMove(move, move_expected)

    _side_seq2 = [0, 2, 2, 1, 4, 4]

    @mock.patch('src.player.random_player.random.randrange', side_effect=_side_seq2)
    def test_get_move_remove_link(self, randompatch):

        # setup test board & player

        test_board = TestBoard(ModelBoard(self._board_size))
        self.assertTrue(test_board.set_peg(1, 1, PlayerColor.RED.as_bool))
        self.assertTrue(test_board.set_peg(2, 3, PlayerColor.RED.as_bool))
        self.assertTrue(test_board.add_link(1, 1, 2, 3, PlayerColor.RED.as_bool))

        player = RandomPlayer(PlayerColor.BLACK, test_board)

        # first black peg
        move = player.get_move()
        move_expected = Move('B', (0, 2), [], [])
        self._assertEqualMove(move, move_expected)

        # second black peg, link forbidden, so no link
        move = player.get_move()
        move_expected = Move('B', (2, 1), [], [])
        self._assertEqualMove(move, move_expected)

        # remove red link so link between fist and second peg allowed
        self.assertTrue(test_board.remove_link(1, 1, 2, 3, PlayerColor.RED.as_bool))

        move = player.get_move()
        move_expected = Move('B', (4, 4), [], [(0, 2, 2, 1)])
        self._assertEqualMove(move, move_expected)


if __name__ == '__main__':
    unittest.main()
