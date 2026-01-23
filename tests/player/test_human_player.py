import unittest

from src.board import TestBoard, ModelBoard
from src.network.combined_network_model_board import CombinedNetworkModelBoard
from src.network.combined_network_test_board import CombinedNetworkTestBoard
from src.player.abstract_player import Player
from src.player.human_player import HumanPlayer
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.twixt_board.abstract_twixt_test_board import TwixtTestBoard
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestHumanPlayer(unittest.TestCase):
    def setUp(self) -> None:
        board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("board",24))
        network_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
        self.player = HumanPlayer(PlayerColor.BLACK, network_board)

    def _setup_test_link(self) -> tuple[tuple[int, int], tuple[int, int]]:
        pos1, pos2 = self._setup_test_pegs()
        self.assertTrue(self.player._twixt_test_board.add_link(pos1, pos2, self.player._color))
        return pos1, pos2

    def _setup_test_pegs(self) -> tuple[tuple[int, int], tuple[int, int]]:
        pos1 = (2, 3)
        self.assertTrue(self.player._twixt_test_board.set_peg(pos1, self.player._color))
        pos2 = (1, 5)
        self.assertTrue(self.player._twixt_test_board.set_peg(pos2, self.player._color))
        return pos1, pos2

    def test_no_create_human_player_without_color(self):
        with self.assertRaises(TypeError):
            _wrong_player = HumanPlayer()

    def test_create_human_player_with_color(self):
        self.assertEqual(self.player._color, PlayerColor.BLACK)
        self.assertEqual(self.player.player_type, PlayerType.HUMAN)
        self.assertIsInstance(self.player._twixt_test_board, TwixtTestBoard)

        self.assertEqual(len(self.player._add_links), 0)
        self.assertEqual(len(self.player._remove_links), 0)
        self.assertIsNone(self.player._new_peg_position)
        self.assertFalse(self.player._peg_set)

    def test_sync_test_board(self):
        self.player.sync_test_board()

    def test_save_set_peg_no_peg_set(self):
        position = (1, 2)
        works = self.player.save_set_peg(position)
        self.assertTrue(works)
        self.assertEqual(self.player._new_peg_position, position)
        self.assertTrue(self.player._peg_set)

    def test_save_set_peg_peg_set(self):
        first = (2, 2)
        self.player.save_set_peg(first)

        position = (1, 2)
        works = self.player.save_set_peg(position)
        self.assertFalse(works)
        self.assertEqual(self.player._new_peg_position, first)
        self.assertTrue(self.player._peg_set)

    def test_save_remove_link_no_peg_set_in_move(self):
        pos1, pos2 = self._setup_test_link()

        works = self.player.save_remove_link((pos1, pos2))
        self.assertTrue(works)

        self.assertEqual(len(self.player._remove_links), 1)
        self.assertFalse(self.player._peg_set)

    def test_save_remove_link_peg_set(self):
        pos1, pos2 = self._setup_test_link()

        self.assertTrue(self.player.save_set_peg((5, 5)))
        works = self.player.save_remove_link((pos1, pos2))
        self.assertFalse(works)

        self.assertEqual(len(self.player._remove_links), 0)
        self.assertTrue(self.player._peg_set)

    def test_save_add_link_no_peg_set(self):
        pos1, pos2 = self._setup_test_pegs()

        works = self.player.save_add_link((pos1, pos2))
        self.assertFalse(works)

        self.assertEqual(len(self.player._add_links), 0)
        self.assertFalse(self.player._peg_set)

    def test_save_add_link_peg_set(self):
        pos1, pos2 = self._setup_test_pegs()

        self.assertTrue(self.player.save_set_peg((5, 5)))
        works = self.player.save_add_link((pos1, pos2))
        self.assertTrue(works)

        self.assertEqual(len(self.player._add_links), 1)
        self.assertTrue(self.player._peg_set)

    def test_get_move_no_peg_value_error(self):
        with self.assertRaises(ValueError):
            move = self.player.get_move()

    def test_get_move_color_and_peg(self):
        pos = (1, 2)
        self.player.save_set_peg(pos)

        move = self.player.get_move()
        self.assertIsNotNone(move)
        self.assertEqual(move.player_color_char, PlayerColor.BLACK.as_char)
        self.assertEqual(move.position_of_peg, pos)

        self._test_reset()

    def _test_reset(self):
        self.assertFalse(self.player._peg_set)
        self.assertIsNone(self.player._new_peg_position)
        self.assertListEqual([], self.player._add_links)
        self.assertListEqual([], self.player._remove_links)

    def test_get_move_add_links(self):
        pos1, pos2 = self._setup_test_link()

        link1 = (pos1, pos2)

        pos3 = (6, 7)
        self.assertTrue(self.player._twixt_test_board.set_peg(pos3, self.player._color))
        pos4 = (5, 9)
        self.assertTrue(self.player._twixt_test_board.set_peg(pos4, self.player._color))

        link2 = (pos3, pos4)
        pos = (5, 5)
        self.assertTrue(self.player.save_remove_link(link1))
        self.assertTrue(self.player.save_set_peg(pos))
        self.assertTrue(self.player.save_add_link(link2))
        move = self.player.get_move()

        self.assertEqual(move.links_to_remove, [Player._position_tupel_to_tupel(link1)])
        self.assertEqual(move.links_to_add, [Player._position_tupel_to_tupel(link2)])
        self.assertEqual(move.player_color_char, PlayerColor.BLACK.as_char)
        self.assertEqual(move.position_of_peg, pos)

        self._test_reset()


if __name__ == '__main__':
    unittest.main()
