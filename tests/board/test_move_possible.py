import unittest

from src.board import ModelBoard


class TestMovePossible(unittest.TestCase):
    def setUp(self):
        self._model = ModelBoard(4)
        self._is_red = True
    def tearDown(self):
        self._model = None

    def test_empty_board(self):
        self.assertTrue(self._model.move_possible(self._is_red))
        self.assertTrue(self._model.move_possible(not self._is_red))

    def test_central_pegs_set(self):
        self._fill_center()

        self.assertTrue(self._model.move_possible(self._is_red))
        self.assertTrue(self._model.move_possible(not self._is_red))

    def _fill_center(self):
        for row in range(1, self._model.size - 1):
            for col in range(1, self._model.size - 1):
                self.assertTrue(self._model.set_peg(row, col, self._is_red))

    def test_red_possible_black_not(self):
        self._fill_center()
        for col in range(1, self._model.size - 1):
            self.assertTrue(self._model.set_peg( 0, col,not self._is_red))
            self.assertTrue(self._model.set_peg(self._model.size - 1, col, not self._is_red))

        self.assertTrue(self._model.move_possible(self._is_red))
        self.assertFalse(self._model.move_possible(not self._is_red))

    def test_black_possible_red_not(self):
        self._fill_center()
        for row in range(1, self._model.size - 1):
            self.assertTrue(self._model.set_peg(row, 0, self._is_red))
            self.assertTrue(self._model.set_peg(row,self._model.size - 1,self._is_red))

        self.assertFalse(self._model.move_possible(self._is_red))
        self.assertTrue(self._model.move_possible(not self._is_red))


if __name__ == '__main__':
    unittest.main()
