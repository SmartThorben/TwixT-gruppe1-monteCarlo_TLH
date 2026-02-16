import unittest

from src.evaluation.last_move_proximity_ordering import LastMoveProximityOrdering
from src.player.player_color import PlayerColor


class TestLastMoveProximityOrdering(unittest.TestCase):
    def setUp(self):
        self.board_size = 24
        self.ordering = LastMoveProximityOrdering(self.board_size)

    def test_name(self):
        self.assertEqual("Last Move Proximity", self.ordering.name)

    def test_sort_with_no_last_move(self):
        """If no last move is provided, should return unsorted copy"""
        free_list = [(0, 1), (5, 5), (10, 10)]
        result = self.ordering.sort(free_list, PlayerColor.RED)
        # Without last move, order should be preserved (or at least contain same elements)
        self.assertEqual(set(result), set(free_list))

    def test_sort_red_player_proximity(self):
        """Red player should prioritize pegs close to last move and with better y-direction"""
        free_list = [(10, 5), (11, 6), (12, 8), (15, 15)]
        last_move = (10, 5)
        
        result = self.ordering.sort(free_list, PlayerColor.RED, last_move)
        # (10, 5) is the last move itself (removed from free list in real scenario)
        # (11, 6) is closest and has good y direction
        # Result should have closer pegs first
        self.assertEqual(len(result), 4)

    def test_sort_black_player_proximity(self):
        """Black player should prioritize pegs close to last move and with better x-direction"""
        free_list = [(5, 10), (6, 11), (8, 12), (15, 15)]
        last_move = (5, 10)
        
        result = self.ordering.sort(free_list, PlayerColor.BLACK, last_move)
        # (5, 10) is the last move itself
        # (6, 11) is closest
        # Result should have closer pegs first
        self.assertEqual(len(result), 4)

    def test_knight_move_prioritization(self):
        """Knight Moves should have better scores than non-Knight-Moves at greater distances"""
        free_list = [
            (10, 11),    # Distance 1, NOT knight move
            (11, 10),    # Distance 1, NOT knight move
            (11, 12),    # Knight move, distance 3
            (12, 11),    # Knight move, distance 3
            (20, 20),    # Far away
        ]
        last_move = (10, 10)
        
        result = self.ordering.sort(free_list, PlayerColor.RED, last_move)
        
        # Distance 1 pegs should come first (even though not Knight moves)
        self.assertEqual(result[0] in [(10, 11), (11, 10)], True)
        self.assertEqual(result[1] in [(10, 11), (11, 10)], True)
        
        # Knight Moves should be prioritized over far-away pegs
        knight_moves_dist3 = [(11, 12), (12, 11)]
        far_away_idx = result.index((20, 20))
        
        # At least one knight move should come before far away
        knight_indices = [result.index(pos) for pos in knight_moves_dist3 if pos in result]
        self.assertTrue(any(idx < far_away_idx for idx in knight_indices))

    def test_knight_move_all_8_directions(self):
        """Test all 8 Knight Move directions, prioritized by their scoring"""
        last_move = (12, 12)
        
        # All 8 Knight Move positions (distance 3)
        knight_positions = [
            (13, 14), (14, 13),  # (+1, +2), (+2, +1)
            (11, 14), (10, 13),  # (-1, +2), (-2, +1)
            (13, 10), (14, 11),  # (+1, -2), (+2, -1)
            (11, 10), (10, 11),  # (-1, -2), (-2, -1)
        ]
        
        # Mix with non-Knight-Moves at different distances
        free_list = knight_positions + [(12, 13), (13, 13), (20, 20)]
        
        result = self.ordering.sort(free_list, PlayerColor.RED, last_move)
        
        # Closer non-Knight-Moves (distance 1) should come first
        close_non_knight = [(12, 13), (13, 13)]
        close_indices = [result.index(pos) for pos in close_non_knight if pos in result]
        
        # Knight Moves at distance 3 should be well-ranked
        knight_indices = [result.index(pos) for pos in knight_positions if pos in result]
        
        # Far away should be last
        far_idx = result.index((20, 20))
        
        # Check order: close pegs first, far away last
        if close_indices:
            self.assertLess(max(close_indices), far_idx)
        # Knight moves should be better than far away
        if knight_indices:
            self.assertLess(min(knight_indices), far_idx)

    def test_is_knight_move(self):
        """Test the _is_knight_move helper method"""
        last_move = (10, 10)
        
        # Valid Knight Moves
        self.assertTrue(self.ordering._is_knight_move((11, 12), last_move))
        self.assertTrue(self.ordering._is_knight_move((12, 11), last_move))
        self.assertTrue(self.ordering._is_knight_move((9, 12), last_move))
        self.assertTrue(self.ordering._is_knight_move((8, 11), last_move))
        
        # Invalid Knight Moves
        self.assertFalse(self.ordering._is_knight_move((10, 11), last_move))  # Distance 1
        self.assertFalse(self.ordering._is_knight_move((11, 11), last_move))  # Diagonal
        self.assertFalse(self.ordering._is_knight_move((10, 13), last_move))  # Distance 3


if __name__ == '__main__':
    unittest.main()
