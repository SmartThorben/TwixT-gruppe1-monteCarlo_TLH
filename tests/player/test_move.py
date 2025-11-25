import unittest

from src.player.move import Move
from src.player.player_color import PlayerColor


class TestMove(unittest.TestCase):
    def test_cannot_create_without_peg_position_and_color(self):
        with self.assertRaises(TypeError):
            my_move = Move()

    def test_cannot_create_without_peg_position(self):
        with self.assertRaises(TypeError):
            my_move = Move(PlayerColor.RED)

    def test_can_create_with_peg_position_and_color_only(self):
        my_move = Move(PlayerColor.RED.as_char, (1, 2))
        self.assertEqual(my_move.position_of_peg, (1, 2))
        self.assertEqual(my_move.player_color_char, PlayerColor.RED.as_char)

        empty_list = list()
        self.assertEqual(my_move.links_to_remove, empty_list)
        self.assertEqual(my_move.links_to_add, empty_list)

    def test_can_create_with_peg_position_and_color_and_lists(self):
        add_list = list()
        add_list.append(((1, 2), (3, 4)))
        add_list.append(((5, 6), (7, 8)))

        remove_list = list()
        remove_list.append(((9, 10), (11, 12)))
        remove_list.append(((13, 14), (15, 16)))

        my_move = Move(PlayerColor.BLACK.as_char, (0, 0), remove_list, add_list)
        self.assertEqual(my_move.position_of_peg, (0, 0))
        self.assertEqual(my_move.player_color_char, PlayerColor.BLACK.as_char)
        self.assertEqual(my_move.links_to_remove, remove_list)
        self.assertEqual(my_move.links_to_add, add_list)


if __name__ == '__main__':
    unittest.main()
