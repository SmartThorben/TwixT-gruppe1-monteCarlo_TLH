import unittest
from unittest import mock
from unittest.mock import Mock, patch

from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard
from src.network.combined_network_model_board import CombinedNetworkModelBoard
from src.network.combined_network_test_board import CombinedNetworkTestBoard
from src.player.ai_random_player import AIRandomPlayer
from src.evaluation.abstract_evaluation_function import EvaluationFunction
from src.player.human_player import HumanPlayer
from src.player.measured_player import MeasuredPlayer
from src.player.move import Move
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.player.random_player import RandomPlayer
from src.statistics.player_measurements import PlayerMeasurements
from src.twixt_board.abstract_twixt_test_board import TwixtTestBoard
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestMeasuredRandomPlayerMockBoardOnly(unittest.TestCase):
    def setUp(self) -> None:
        board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("board", 24))
        network_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network", 24))
        self._player = MeasuredPlayer(AIRandomPlayer(PlayerColor.BLACK, board))
        print()

    def test_no_create_wrapper_with_notAIPlayer(self):
        with self.assertRaises(TypeError):
            _wrong_player = MeasuredPlayer(HumanPlayer(PlayerColor.BLACK, TestBoard(ModelBoard())))

    def test_create_measured_player(self):
        self.assertEqual(self._player.color, PlayerColor.BLACK)
        self.assertEqual(self._player.player_type, PlayerType.RANDOM)
        self.assertIsInstance(self._player.twixt_test_board, TwixtTestBoard)
        self.assertIsInstance(self._player._twixt_test_board, TwixtTestBoard)
        self.assertIsInstance(self._player.measurements,PlayerMeasurements)
        self.assertTrue(self._player._eval_function is None or isinstance(self._player._eval_function,EvaluationFunction))

    def test_sync_test_board(self):
        self._player.sync_test_board()

    def test_get_move_color_and_peg(self):
        move = self._player.get_move()
        self.assertIsNotNone(move)
        self.assertIsInstance(move, Move)
        self.assertEqual(move.player_color_char, PlayerColor.BLACK.as_char)
        self.assertIsInstance(move.position_of_peg, tuple)
        x, y = move.position_of_peg
        self.assertLess(x, self._player.twixt_test_board.size)
        self.assertLess(y, self._player.twixt_test_board.size)
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)

    def test_get_move_add_links(self):
        move = self._player.get_move()
        self.assertEqual(len(move.links_to_add), 0)

        move = self._player.get_move()
        self.assertLessEqual(len(move.links_to_add), 1)

    def test_throws_if_no_move_possible(self):
        self._player._player._random_player._twixt_test_board = Mock(spec=TwixtTestBoard)
        self._player._player._random_player._twixt_test_board.move_possible.return_value = False
        with self.assertRaises(RuntimeError):
            self._player.get_move()


class TestMeasuredRandomPlayerMockRandom(unittest.TestCase):

    def setUp(self) -> None:
        self._board_size = 7
        board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("board", 24))
        #network_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network", 24))
        self._player = MeasuredPlayer(AIRandomPlayer(PlayerColor.BLACK, board))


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
        last_time = 0
        time = self._player.measurements.total_move_time
        self.assertLess(last_time, time)
        self.assertEqual(1,self._player.measurements.no_of_moves, 1)
        self.assertEqual((0,2),self._player.measurements.first_peg_position)

        # second peg and first link
        last_time = time
        move = self._player.get_move()
        move_expected = Move('B', (2, 1), [], [((0, 2, 2, 1))])
        self._assertEqualMove(move, move_expected)
        time = self._player.measurements.total_move_time
        self.assertLess(last_time, time)
        self.assertEqual(2, self._player.measurements.no_of_moves, 1)
        self.assertEqual((0, 2), self._player.measurements.first_peg_position)

        # one forbidden peg in mock sequence, set 3rd peg
        last_time = time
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

        #test_board = TestBoard(ModelBoard(self._board_size))
        network_test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",self._board_size))
        #self.assertTrue(test_board.set_peg(1, 1, PlayerColor.RED.as_bool))
        self.assertTrue(network_test_board.set_peg((1, 1), PlayerColor.RED))
        #self.assertTrue(test_board.set_peg(2, 3, PlayerColor.RED.as_bool))
        self.assertTrue(network_test_board.set_peg((2, 3), PlayerColor.RED))
        #self.assertTrue(test_board.add_link(1, 1, 2, 3, PlayerColor.RED.as_bool))
        self.assertTrue(network_test_board.add_link((1, 1),(2,3), PlayerColor.RED))

        player = RandomPlayer(PlayerColor.BLACK, network_test_board)

        # first black peg
        move = player.get_move()
        move_expected = Move('B', (0, 2), [], [])
        self._assertEqualMove(move, move_expected)

        # second black peg, link forbidden, so no link
        move = player.get_move()
        move_expected = Move('B', (2, 1), [], [])
        self._assertEqualMove(move, move_expected)

        # remove red link so link between fist and second peg allowed
        #self.assertTrue(test_board.remove_link(1, 1, 2, 3, PlayerColor.RED.as_bool))
        self.assertTrue(network_test_board.remove_link((1, 1), (2, 3), PlayerColor.RED))
        move = player.get_move()
        move_expected = Move('B', (4, 4), [], [(0, 2, 2, 1)])
        self._assertEqualMove(move, move_expected)


if __name__ == '__main__':
    unittest.main()
