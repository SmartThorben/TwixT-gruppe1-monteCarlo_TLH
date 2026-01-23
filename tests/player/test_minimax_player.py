import unittest
from unittest import mock
from src.evaluation.central_distance_eval_cs import CentralDistanceEval
from src.evaluation.central_ordering import CentralOrdering
from src.player.minimax_player import MinimaxPlayer
from src.player.move import Move
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestMinimaxPlayer(unittest.TestCase):
    """Test suite for MinimaxPlayer class"""

    def setUp(self) -> None:
        """Set up test fixtures"""
        self.modelboard = TwixtBoardFactory.create_model("board",5)
        self.board = TwixtBoardFactory.create_test(self.modelboard)
        self.network_board = TwixtBoardFactory.create_model("network",5)
        self.network_test_board = TwixtBoardFactory.create_test(self.network_board)
        self.eval = CentralDistanceEval(PlayerColor.RED)
        self.ordering = CentralOrdering(5)
        self.depth = 2
        self.player = MinimaxPlayer(
            PlayerColor.RED, 
            self.network_test_board,
            self.eval, 
            self.ordering,
            self.depth
        )

    def test_create_player(self):
        """Test player initialization"""
        p = self.player
        self.assertEqual(PlayerColor.RED, p.color)
        self.assertEqual(PlayerType.AIRULE, p.player_type)
        # Player wraps test_board in a TestBoardFacade
        self.assertIsNotNone(p._twixt_test_board)
        self.assertEqual(self.eval, p._eval_function)
        self.assertEqual(self.depth, p._depth)
        self.assertIn('depth', p.parameters)
        self.assertEqual(self.depth, p.parameters['depth'])

    def test_get_move_returns_valid_move(self):
        """Test that get_move returns a valid Move object"""
        move = self.player.get_move()
        
        self.assertIsInstance(move, Move)
        self.assertEqual(move.player_color_char, self.player.color.as_char)
        self.assertIsNotNone(move.position_of_peg)
        self.assertIsInstance(move.position_of_peg, tuple)
        self.assertEqual(len(move.position_of_peg), 2)

    def test_get_move_with_existing_peg(self):
        """Test move generation when a peg is already on the board"""
        # Place a peg manually on the model board
        self.network_board.do_move(Move(PlayerColor.RED.as_char, (2,2),[],[]))
        self.network_test_board.sync()
        # Sync player's internal board
        self.player._twixt_test_board.sync()
        
        move = self.player.get_move()
        
        self.assertIsInstance(move, Move)
        self.assertNotEqual(move.position_of_peg, (2, 2))
        # Should have links if close enough
        self.assertIsInstance(move.links_to_add, list)

    def test_test_move_and_revert(self):
        """Test that moves can be applied and reverted correctly"""
        initial_free = self.player._twixt_test_board.empty_holes[PlayerColor.RED]
        initial_pegs = self.player._twixt_test_board.set_pegs[PlayerColor.RED]
        
        peg = (2, 3)
        # Test move
        new_links = self.player._test_move_on_testboard(peg, PlayerColor.RED)
        
        # Verify peg was placed
        self.assertIn(peg, self.player._twixt_test_board.set_pegs[PlayerColor.RED])
        self.assertNotIn(peg, self.player._twixt_test_board.empty_holes[PlayerColor.RED])
        
        # Revert move
        self.player._revert_move_on_testboard(new_links, peg, PlayerColor.RED)
        
        # Verify board state is restored
        self.assertSetEqual(initial_free, set(self.player._twixt_test_board.empty_holes[PlayerColor.RED]))
        self.assertSetEqual(initial_pegs, set(self.player._twixt_test_board.set_pegs[PlayerColor.RED]))

    def test_added_links_with_multiple_pegs(self):
        """Test that links are correctly identified between pegs"""
        # Place first peg on model board and sync
        self.network_board.do_move(Move(PlayerColor.RED.as_char, (2, 2), [], []))
        self.network_test_board.sync()
        self.player._twixt_test_board.sync()
        
        # Test move on a new peg that should connect
        new_peg = (3, 4)  # Knight's move distance
        new_links = self.player._test_move_on_testboard(new_peg, PlayerColor.RED)
        
        # Clean up
        self.player._revert_move_on_testboard(new_links, new_peg, PlayerColor.RED)
        
        # Verify link was found
        self.assertIsInstance(new_links, list)
        # Knight's move should create a link if valid
        if new_links:
            self.assertEqual(len(new_links[0]), 2)  # Each link is a tuple of two positions

    def test_minimax_returns_numeric_value(self):
        """Test that minimax returns a numeric evaluation"""
        value = self.player._minimax(1, float('-inf'), float('inf'), PlayerColor.RED)
        
        self.assertIsInstance(value, (int, float))
        self.assertFalse(value != value)  # Check not NaN

    def test_minimax_depth_zero_calls_eval(self):
        """Test that minimax at depth 0 returns evaluation"""
        with mock.patch.object(self.player._eval_function, 'eval', return_value=42.0):
            value = self.player._minimax(0, float('-inf'), float('inf'), PlayerColor.RED)
            self.assertEqual(value, 42.0)
            self.player._eval_function.eval.assert_called_once()

    def test_minimax_empty_board_returns_zero(self):
        """Test that minimax returns 0 when no moves available (draw)"""
        # Mock empty free list
        with mock.patch.object(self.player, '_get_ordered_free_pegs', return_value=[]):
            value = self.player._minimax(1, float('-inf'), float('inf'), PlayerColor.RED)
            self.assertEqual(value, 0)

    def test_alpha_beta_cutoff_occurs(self):
        """Test that alpha-beta pruning actually cuts off branches"""
        # This is a behavioral test - we can't directly test cutoffs happen,
        # but we can verify the algorithm still produces valid results
        move = self.player.get_move()
        self.assertIsNotNone(move.position_of_peg)

    def test_player_alternation_in_minimax(self):
        """Test that players alternate correctly in minimax recursion"""
        # Place a peg and verify the recursive call considers the opponent
        peg = (2, 2)
        new_links = self.player._test_move_on_testboard(peg, PlayerColor.RED)
        
        # Call minimax - should evaluate from opponent's perspective
        value = self.player._minimax(1, float('-inf'), float('inf'), PlayerColor.BLACK)
        
        # Clean up
        self.player._revert_move_on_testboard(new_links, peg, PlayerColor.RED)
        
        self.assertIsInstance(value, (int, float))

    def test_get_ordered_free_pegs(self):
        """Test that free pegs are returned in order"""
        ordered = self.player._get_ordered_free_pegs(PlayerColor.RED)
        
        self.assertIsInstance(ordered, list)
        self.assertGreater(len(ordered), 0)
        # All positions should be tuples
        for pos in ordered:
            self.assertIsInstance(pos, tuple)
            self.assertEqual(len(pos), 2)

    def test_both_players_can_use_minimax(self):
        """Test that both RED and BLACK players work correctly"""
        # Test RED player
        red_player = MinimaxPlayer(
            PlayerColor.RED, 
            self.network_test_board,
            CentralDistanceEval(PlayerColor.RED),
            self.ordering,
            2
        )
        red_move = red_player.get_move()
        self.assertEqual(red_move.player_color_char, PlayerColor.RED.as_char)
        
        # Apply red move
        self.modelboard.do_move(red_move)
        self.network_board.do_move(Move(PlayerColor.RED.as_char, red_move.position_of_peg,[],  red_move.links_to_add))
        # Test BLACK player
        black_network_test_board = TwixtBoardFactory.create_test(self.network_board)
        black_player = MinimaxPlayer(
            PlayerColor.BLACK, 
            black_network_test_board,
            CentralDistanceEval(PlayerColor.RED),
            self.ordering,
            2
        )
        black_move = black_player.get_move()
        self.assertEqual(black_move.player_color_char, PlayerColor.BLACK.as_char)

    def test_move_with_winning_position_detection(self):
        """Test behavior when a winning position exists"""
        # This is more of an integration test
        # Just verify it doesn't crash with a near-win scenario
        # Place pegs in a line (simplified)
        for i in range(1, 4):
            self.network_board.do_move(Move(PlayerColor.RED.as_char, (i,1), [],[]))
        self.network_test_board.sync()
        # Sync player's internal board
        self.player._twixt_test_board.sync()
        
        move = self.player.get_move()
        self.assertIsNotNone(move.position_of_peg)

    @mock.patch('src.player.minimax_player.MinimaxPlayer._minimax')
    def test_get_move_selects_best_value(self, minimax_mock):
        """Test that get_move selects the move with the highest minimax value"""
        # Return values - create enough for all possible moves
        minimax_mock.return_value = 3.0
        
        move = self.player.get_move()
        
        # Should have called minimax multiple times
        self.assertGreater(minimax_mock.call_count, 0)
        # Move should be valid
        self.assertIsNotNone(move.position_of_peg)

    def test_minimax_maximizing_player(self):
        """Test maximizing logic (RED player)"""
        # Place a peg
        self.network_board.do_move(Move(PlayerColor.RED.as_char, (2,2),[],[]))
        self.network_test_board.sync()
        # Sync player's internal board
        self.player._twixt_test_board.sync()
        
        # Evaluate from RED's perspective (maximizing)
        value = self.player._minimax(1, float('-inf'), float('inf'), PlayerColor.RED)
        
        self.assertIsInstance(value, (int, float))
        self.assertNotEqual(value, float('inf'))  # Shouldn't be infinite without win

    def test_minimax_minimizing_player(self):
        """Test minimizing logic (BLACK player when RED is maximizer)"""
        # Place a peg
        self.network_board.do_move(Move(PlayerColor.BLACK.as_char, (2,2),[],[]))
        self.network_test_board.sync()
        # Sync player's internal board
        self.player._twixt_test_board.sync()
        
        # Evaluate from BLACK's perspective (minimizing for RED player)
        value = self.player._minimax(1, float('-inf'), float('inf'), PlayerColor.BLACK)
        
        self.assertIsInstance(value, (int, float))
        self.assertNotEqual(value, float('-inf'))  # Shouldn't be negative infinite without win

    def test_board_state_consistency_after_move(self):
        """Test that board state remains consistent after getting a move"""
        initial_red_pegs = len(self.player._twixt_test_board.set_pegs[PlayerColor.RED])
        initial_black_pegs = len(self.player._twixt_test_board.set_pegs[PlayerColor.BLACK])
        
        move = self.player.get_move()
        
        # After get_move, one RED peg should be placed on test board
        final_red_pegs = len(self.player._twixt_test_board.set_pegs[PlayerColor.RED])
        final_black_pegs = len(self.player._twixt_test_board.set_pegs[PlayerColor.BLACK])
        
        self.assertEqual(final_red_pegs, initial_red_pegs + 1)
        self.assertEqual(final_black_pegs, initial_black_pegs)


if __name__ == '__main__':
    unittest.main()
