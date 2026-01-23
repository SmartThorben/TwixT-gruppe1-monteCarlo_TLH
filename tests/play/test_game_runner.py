import unittest
from unittest.mock import MagicMock, patch
from src.play.game_runner import GameRunner
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.player.player_configuration import PlayerConfiguration
from src.statistics.statistics_collector import StatisticsCollector


class TestGameRunner(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures."""
        self.mock_stats_collector = MagicMock(spec=StatisticsCollector)
        self.runner = GameRunner(stats_collector=self.mock_stats_collector)
        self.test_player_config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )

    def tearDown(self):
        """Clean up after tests."""
        self.runner = None
        self.mock_stats_collector = None

    # ========================================================
    # INITIALIZATION TESTS
    # ========================================================

    def test_initialization_with_stats_collector(self):
        runner = GameRunner(stats_collector=self.mock_stats_collector)
        self.assertEqual(runner._stats_collector, self.mock_stats_collector)
        self.assertFalse(runner.exit_requested)

    def test_initialization_creates_default_stats_collector(self):
        runner = GameRunner()
        self.assertIsNotNone(runner._stats_collector)
        self.assertIsInstance(runner._stats_collector, StatisticsCollector)
        self.assertFalse(runner.exit_requested)

    # ========================================================
    # RUN_GAMES TESTS
    # ========================================================

    @patch('src.play.game_runner.PlayController')
    def test_run_games_creates_controllers(self, mock_controller_class):
        mock_ctrl = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        self.runner.run_games(num_games=2, board_size=24, board_type="board", player_config=self.test_player_config, max_turns=1000, enable_ui=False)

        # Should create 2 controllers (one per game)
        self.assertEqual(mock_controller_class.call_count, 2)

    @patch('src.play.game_runner.PlayController')
    def test_run_games_initializes_controllers(self, mock_controller_class):
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        board_size = 12
        self.runner.run_games(num_games=1, board_size=board_size, board_type="network", player_config=self.test_player_config, max_turns=1000, enable_ui=False)

        mock_ctrl.initialize.assert_called_once()
        call_args = mock_ctrl.initialize.call_args
        self.assertEqual(call_args[1]['size'], board_size)

    @patch('src.play.game_runner.PlayController')
    def test_run_games_sends_measurements_to_collector(self, mock_controller_class):
        """Test that run_games sends measurements to stats collector."""
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        self.runner.run_games(num_games=2, board_size=24, board_type="board", player_config=self.test_player_config, max_turns=1000, enable_ui=False)

        # Should send measurements for each game
        self.assertEqual(self.mock_stats_collector.send_play_measurements.call_count, 2)

    @patch('src.play.game_runner.PlayController')
    def test_run_games_saves_statistics_after_all_games(self, mock_controller_class):
        """Test that run_games saves statistics after all games complete."""
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        self.runner.run_games(num_games=3, board_size=24, board_type="network", player_config=self.test_player_config, max_turns=1000, enable_ui=False)

        # Should save statistics once at the end
        self.mock_stats_collector.save_total_statistics.assert_called_once()

    @patch('src.play.game_runner.PlayController')
    def test_run_games_respects_enable_ui_flag(self, mock_controller_class):
        """Test that run_games passes enable_ui flag to controllers."""
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        self.runner.run_games(num_games=1, board_size=24, board_type="board", player_config=self.test_player_config, max_turns=1000, enable_ui=False, enable_move_log=False)

        mock_controller_class.assert_called_with(enable_ui=False, move_logger=None, log_moves=False)

    @patch('src.play.game_runner.PlayController')
    def test_run_games_registers_ui_close_callback_when_ui_enabled(self, mock_controller_class):
        """Test that UI close callback is registered when UI is enabled."""
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = True
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        self.runner.run_games(num_games=1, board_size=24, board_type="board", player_config=self.test_player_config, max_turns=1000, enable_ui=True)

        mock_ctrl.register_ui_close_callback.assert_called_once()

    # ========================================================
    # RUN_SINGLE_GAME TESTS
    # ========================================================


    # ========================================================
    # RUN_GAME_WITH_MEASUREMENTS TESTS
    # ========================================================

    def test_execute_game_loop_tracks_move_times(self):
        """Test that move times are tracked for each player."""
        mock_ctrl = MagicMock()
        mock_ctrl.enable_ui = False
        
        # Setup players
        mock_red_player = MagicMock()
        mock_black_player = MagicMock()
        mock_ctrl.get_player_by_color = MagicMock(
            side_effect=[mock_red_player, mock_black_player, None]
        )
        mock_ctrl.move_possible = MagicMock(side_effect=[True, True, False])
        mock_ctrl.acquire_move = MagicMock(return_value=False)


        self.runner._execute_game_loop (
            mock_ctrl, max_turns=10
        )

        # Verify move times were recorded (2 moves total)
        self.assertEqual(mock_ctrl.acquire_move.call_count, 2)

    def test_execute_game_loop_detects_win(self):
        """Test that winner is detected correctly."""
        mock_ctrl = MagicMock()
        mock_ctrl.enable_ui = True
        mock_ctrl._ui = MagicMock()
        
        mock_player = MagicMock()
        mock_player.player_type = PlayerType.RANDOM
        mock_ctrl.get_player_by_color = MagicMock(return_value=mock_player)
        mock_ctrl.move_possible = MagicMock(return_value=True)
        mock_ctrl.acquire_move = MagicMock(return_value=True)  # Win on first move
        mock_ctrl.set_game_over = MagicMock()

        play_measurements = self.runner._execute_game_loop (
                mock_ctrl, max_turns=10
            )

        self.assertEqual(play_measurements.winner, PlayerType.RANDOM)
        mock_ctrl.set_game_over.assert_called_once()

    def test_execute_game_loop_handles_exit_request(self):
        """Test that game exits when exit is requested."""
        mock_ctrl = MagicMock()
        self.runner.exit_requested = True

        play_measurements = self.runner._execute_game_loop (
            mock_ctrl, max_turns=10
        )

        self.assertIsNone(play_measurements.winner)
        self.assertIsNone(play_measurements.winner_measurements)
        mock_ctrl.get_player_by_color.assert_not_called()

    def test_execute_game_loop_handles_invalid_move(self):
        """Test that invalid moves are handled gracefully."""
        mock_ctrl = MagicMock()
        mock_ctrl.get_player_by_color = MagicMock(return_value=MagicMock())
        mock_ctrl.move_possible = MagicMock(return_value=True)
        mock_ctrl.acquire_move = MagicMock(side_effect=ValueError("Invalid move"))

        play_measurements = self.runner._execute_game_loop (
                mock_ctrl, max_turns=10
            )

        self.assertIsNone(play_measurements.winner)
        self.assertIsNone(play_measurements.winner_measurements)


    def test_execute_game_loop_handles_no_moves_available(self):
        """Test that game ends when no moves are available."""
        mock_ctrl = MagicMock()
        mock_ctrl.get_player_by_color = MagicMock(return_value=MagicMock())
        mock_ctrl.move_possible = MagicMock(return_value=False)

        play_measurements = self.runner._execute_game_loop (
            mock_ctrl, max_turns=10
        )

        self.assertIsNone(play_measurements.winner)
        self.assertIsNone(play_measurements.winner_measurements)


    def test_execute_game_loop_max_turns_reached(self):
        """Test that game ends when max turns is reached."""
        mock_ctrl = MagicMock()
        mock_ctrl.enable_ui = True
        mock_ctrl._ui = MagicMock()
        mock_ctrl.get_player_by_color = MagicMock(return_value=MagicMock())
        mock_ctrl.move_possible = MagicMock(return_value=True)
        mock_ctrl.acquire_move = MagicMock(return_value=False)

        play_measurements = self.runner._execute_game_loop (
                mock_ctrl, max_turns=3
            )

        self.assertIsNone(play_measurements.winner)
        self.assertIsNone(play_measurements.winner_measurements)

        # Should make 3 moves (max_turns)
        self.assertEqual(mock_ctrl.acquire_move.call_count, 3)
        mock_ctrl._ui._on_close.assert_called_once()

    def test_execute_game_loop_alternates_players(self):
        """Test that players alternate correctly."""
        mock_ctrl = MagicMock()
        mock_ctrl.enable_ui = False
        
        players_called = []
        def track_player(color):
            players_called.append(color)
            return MagicMock()
        
        mock_ctrl.get_player_by_color = MagicMock(side_effect=track_player)
        mock_ctrl.move_possible = MagicMock(return_value=True)
        mock_ctrl.acquire_move = MagicMock(return_value=False)

        self.runner._execute_game_loop (
                mock_ctrl, max_turns=4
            )

        # Should alternate RED, BLACK, RED, BLACK
        self.assertEqual(len(players_called), 4)
        self.assertEqual(players_called[0], PlayerColor.RED)
        self.assertEqual(players_called[1], PlayerColor.BLACK)
        self.assertEqual(players_called[2], PlayerColor.RED)
        self.assertEqual(players_called[3], PlayerColor.BLACK)

    # ========================================================
    # UI CLOSE HANDLING TESTS
    # ========================================================

    def test_handle_ui_close_sets_exit_requested(self):
        """Test that _handle_ui_close sets exit_requested flag."""
        self.assertFalse(self.runner.exit_requested)
        self.runner._handle_ui_close()
        self.assertTrue(self.runner.exit_requested)

    def test_exit_requested_stops_game_loop(self):
        """Test that setting exit_requested stops the game loop."""
        mock_ctrl = MagicMock()
        self.runner.exit_requested = True

        play_measurements = self.runner._execute_game_loop (
            mock_ctrl, max_turns=100
        )

        self.assertIsNone(play_measurements.winner)
        self.assertIsNone(play_measurements.winner_measurements)
        # No moves should have been acquired
        mock_ctrl.acquire_move.assert_not_called()

    # ========================================================
    # INTEGRATION TESTS
    # ========================================================

    @patch('src.play.game_runner.PlayController')
    def test_full_game_runner_flow(self, mock_controller_class):
        """Integration test for complete game runner flow."""
        mock_ctrl = MagicMock()
        mock_ctrl.red_player = MagicMock()
        mock_ctrl.black_player = MagicMock()
        mock_ctrl.enable_ui = False
        mock_ctrl.get_player_by_color = MagicMock(return_value=None)
        mock_controller_class.return_value = mock_ctrl

        num_games = 3
        self.runner.run_games(num_games=num_games, board_size=24, board_type="board", player_config=self.test_player_config, max_turns=1000, enable_ui=False)

        # Verify complete flow
        self.assertEqual(mock_controller_class.call_count, num_games)
        self.assertEqual(self.mock_stats_collector.send_play_measurements.call_count, num_games)
        self.mock_stats_collector.save_total_statistics.assert_called_once()


if __name__ == "__main__":
    unittest.main()
