import unittest

from src.network.combined_network_model_board import CombinedNetworkModelBoard
from src.player.player_factory import PlayerFactory
from src.player.player_configuration import PlayerConfiguration
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.player.human_player import HumanPlayer
from src.player.measured_player import MeasuredPlayer
from src.board.model_board import ModelBoard
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestPlayerFactory(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.network_board = TwixtBoardFactory.create_model("network",24)
        self.factory = PlayerFactory()
    
    def test_create_players_default_config(self):
        """Test creating players with default configuration."""
        config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )
        players = self.factory.create_players(config, self.network_board)
        
        # Should have exactly 2 players
        self.assertEqual(len(players), 2)
        
        # Check player colors
        colors = [entry[0] for entry in players.values()]
        self.assertIn(PlayerColor.RED, colors)
        self.assertIn(PlayerColor.BLACK, colors)
        
        # Check player types
        types = [entry[1] for entry in players.values()]
        self.assertIn(PlayerType.HUMAN, types)
        self.assertIn(PlayerType.RANDOM, types)
    
    def test_create_players_random_vs_random(self):
        """Test creating two random players."""
        config = PlayerConfiguration(
            name="Random vs Random",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.RANDOM
        )
        players = self.factory.create_players(config, self.network_board)
        
        self.assertEqual(len(players), 2)
        
        # Both should be random players (wrapped in MeasuredPlayer)
        for player, (color, ptype) in players.items():
            self.assertEqual(ptype, PlayerType.RANDOM)
            self.assertIsInstance(player, MeasuredPlayer)
    
    def test_create_players_human_vs_human(self):
        """Test creating two human players."""
        config = PlayerConfiguration(
            name="Human vs Human",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.HUMAN
        )
        players = self.factory.create_players(config, self.network_board)
        
        self.assertEqual(len(players), 2)
        
        # Both should be human players
        for player, (color, ptype) in players.items():
            self.assertEqual(ptype, PlayerType.HUMAN)
            self.assertIsInstance(player, HumanPlayer)
    
    def test_create_players_returns_correct_entries(self):
        """Test that returned entries map players to (color, type) tuples correctly."""
        config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.HUMAN
        )
        players = self.factory.create_players(config,self.network_board)
        
        # Find red and black players
        red_player = None
        black_player = None
        
        for player, (color, ptype) in players.items():
            if color == PlayerColor.RED:
                red_player = (player, ptype)
            elif color == PlayerColor.BLACK:
                black_player = (player, ptype)
        
        # Verify we found both
        self.assertIsNotNone(red_player)
        self.assertIsNotNone(black_player)
        
        # Verify types match configuration
        self.assertEqual(red_player[1], PlayerType.RANDOM)
        self.assertEqual(black_player[1], PlayerType.HUMAN)
        
        # Verify player instances
        self.assertIsInstance(red_player[0], MeasuredPlayer)
        self.assertIsInstance(black_player[0], HumanPlayer)
    
    def test_players_have_different_colors(self):
        """Test that created players have different colors."""
        config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )
        players = self.factory.create_players(config, self.network_board)
        
        colors = [entry[0] for entry in players.values()]
        self.assertEqual(len(set(colors)), 2, "Players should have unique colors")
    
    def test_players_have_test_boards(self):
        """Test that created players have TestBoard instances."""
        config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )
        players = self.factory.create_players(config, self.network_board)
        
        for player in players.keys():
            # Players should have a _board attribute (TestBoardFacade)
            self.assertTrue(hasattr(player, '_twixt_test_board'))


if __name__ == '__main__':
    unittest.main()
