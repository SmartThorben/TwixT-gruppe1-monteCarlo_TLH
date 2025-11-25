import unittest

from src.player.player_color import PlayerColor


class TestColors(unittest.TestCase):
    def test_color_black_num_value(self):
        self.assertEqual(0, PlayerColor.BLACK.value)  # add assertion here

    def test_color_red_num_value(self):
        self.assertEqual(1, PlayerColor.RED.value)  # add assertion here

    def test_color_red_as_char(self):
        self.assertEqual("R", PlayerColor.RED.as_char)

    def test_color_black_as_char(self):
        self.assertEqual("B", PlayerColor.BLACK.as_char)


if __name__ == '__main__':
    unittest.main()
