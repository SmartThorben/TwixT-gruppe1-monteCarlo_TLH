import unittest
from unittest.mock import MagicMock, patch
from src.play.play_controller import PlayController
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.player.player_configuration import PlayerConfiguration


class TestPlayController(unittest.TestCase):
    def setUp(self):
        # Create controller
        self.ctrl = PlayController()

        # Default UI mock
        self.ctrl._ui = MagicMock()
        self.ctrl._ui.update_view_from_twixt_model = MagicMock()
        self.ctrl._ui.nextPlayer = MagicMock()
        self.ctrl._ui.register_close_callback = MagicMock()

        # Default board mock
        self.mock_board = MagicMock()
        self.mock_board.do_move = MagicMock(return_value=True)
        self.mock_board.check_win = MagicMock(return_value=False)
        self.mock_board.move_possible = MagicMock(return_value=True)
        self.ctrl._board = self.mock_board

        self.ctrl._network_board = self.mock_board

        # Default players and player entries
        self.mock_red = MagicMock()
        self.mock_black = MagicMock()
        self.mock_red.sync_test_board = MagicMock()
        self.mock_black.sync_test_board = MagicMock()
        self.mock_black.get_move = MagicMock()
        self.ctrl.red_player = self.mock_red
        self.ctrl.black_player = self.mock_black
        self.ctrl._player_entries = {
            self.mock_red: (PlayerColor.RED, PlayerType.HUMAN),
            self.mock_black: (PlayerColor.BLACK, PlayerType.RANDOM),
        }

        # Sample move for tests
        self.mock_move = MagicMock()
        self.mock_move.position_of_peg = (5, 5)
        self.mock_move.player_color_char = "R"
        self.mock_move.links_to_remove = []
        self.mock_move.links_to_add = []

    def tearDown(self):
        self.ctrl = None
        self.mock_board = None
        self.mock_red = None
        self.mock_black = None
        self.mock_move = None

    # ========================================================
    # INITIALIZATION TESTS
    # ========================================================

    def test_play_controller_initialization(self):
        ctrl = PlayController()
        self.assertFalse(ctrl.initialized)
        self.assertTrue(ctrl.enable_ui)
        self.assertIsNone(ctrl._ui_close_callback)

    def test_play_controller_disable_ui(self):
        ctrl = PlayController(enable_ui=False)
        self.assertFalse(ctrl.enable_ui)

    # ========================================================
    # OBSERVER PATTERN TESTS
    # ========================================================

    def test_update_calls_notify_ui_and_notify_players(self):
        self.ctrl.notify_ui = MagicMock()
        self.ctrl.notify_players = MagicMock()

        self.ctrl.update()

        self.ctrl.notify_ui.assert_called_once()
        self.ctrl.notify_players.assert_called_once()

    def test_notify_ui_calls_update_view_from_network(self):
        self.ctrl.notify_ui()
        self.ctrl._ui.update_view_from_twixt_model.assert_called_once()

    def test_notify_ui_when_ui_is_none(self):
        self.ctrl._ui = None
        self.ctrl.notify_ui()
        # Should not raise

    def test_notify_ui_respects_enable_ui_flag(self):
        self.ctrl.enable_ui = False
        self.ctrl.notify_ui()
        self.ctrl._ui.update_view_from_twixt_model.assert_not_called()

    def test_notify_players_calls_sync_test_board(self):
        self.ctrl.notify_players()

        self.mock_red.sync_test_board.assert_called_once()
        self.mock_black.sync_test_board.assert_called_once()

    # ========================================================
    # SETUP OBSERVER TESTS
    # ========================================================

    def test_setup_observers_registers_controller(self):
        ctrl = PlayController()
        mock_board = MagicMock()
        ctrl._board = mock_board

        ctrl.setup_observers()

        mock_board.register_observer.assert_called_once_with(ctrl)

    # ========================================================
    # PLAYER HELPER METHODS TESTS
    # ========================================================

    def test_get_player_by_color_red(self):
        player = self.ctrl.get_player_by_color(PlayerColor.RED)
        self.assertEqual(player, self.mock_red)

    def test_get_player_by_color_black(self):
        player = self.ctrl.get_player_by_color(PlayerColor.BLACK)
        self.assertEqual(player, self.mock_black)

    def test_get_player_by_color_invalid(self):
        player = self.ctrl.get_player_by_color(None)
        self.assertIsNone(player)

    # ========================================================
    # ACQUIRE MOVE TESTS
    # ========================================================

    def test_acquire_move_human_player(self):
        human_player = MagicMock()
        human_player._color = PlayerColor.RED
        self.ctrl._player_config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )
        self.ctrl.prompt_human_move = MagicMock(return_value=self.mock_move)

        self.ctrl.acquire_move(human_player)

        self.ctrl.prompt_human_move.assert_called_once_with(self.ctrl._ui, human_player)

    def test_acquire_move_random_player(self):
        random_player = MagicMock()
        random_player._color = PlayerColor.RED
        random_player.get_move = MagicMock(return_value=self.mock_move)
        self.ctrl._player_config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.RANDOM
        )

        self.ctrl.acquire_move(random_player)

        random_player.get_move.assert_called_once()
        self.mock_board.do_move.assert_called()

    def test_acquire_move_executes_move_on_board(self):
        player = MagicMock()
        player._color = PlayerColor.RED
        self.ctrl._player_config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.RANDOM
        )
        player.get_move = MagicMock(return_value=self.mock_move)

        self.ctrl.acquire_move(player)

        self.mock_board.do_move.assert_called()

    def test_acquire_move_checks_win_condition(self):
        player = MagicMock()
        player._color = PlayerColor.RED
        self.ctrl._player_config = PlayerConfiguration(
            name="Test Config",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.RANDOM
        )
        player.get_move = MagicMock(return_value=self.mock_move)

        self.ctrl.acquire_move(player)

        self.mock_board.check_won.assert_called()

    # ========================================================
    # INITIALIZE TESTS
    # ========================================================

    def test_initialize_sets_initialized_flag(self):
        self.ctrl.setup_board = MagicMock()
        self.ctrl.setup_ui = MagicMock()
        self.ctrl.create_players = MagicMock()
        self.ctrl.setup_observers = MagicMock()
        test_config = PlayerConfiguration(
            name="Test",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )

        with patch("src.play.play_controller.UI"):
            self.ctrl.initialize(size=10, board_type="board", player_config=test_config)

        self.assertTrue(self.ctrl.initialized)

    def test_initialize_calls_setup_methods(self):
        self.ctrl.setup_board = MagicMock()
        self.ctrl.setup_ui = MagicMock()
        self.ctrl.create_players = MagicMock()
        self.ctrl.setup_observers = MagicMock()
        test_config = PlayerConfiguration(
            name="Test",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )

        with patch("src.play.play_controller.UI"):
            self.ctrl.initialize(size=10, board_type="board", player_config=test_config)

        self.ctrl.setup_board.assert_called_once()
        self.ctrl.setup_ui.assert_called_once()
        self.ctrl.create_players.assert_called_once()
        self.ctrl.setup_observers.assert_called_once()

    def test_initialize_calls_notify_ui(self):
        self.ctrl.setup_board = MagicMock()
        self.ctrl.setup_ui = MagicMock()
        self.ctrl.create_players = MagicMock()
        self.ctrl.setup_observers = MagicMock()
        self.ctrl.notify_ui = MagicMock()
        test_config = PlayerConfiguration(
            name="Test",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )

        with patch("src.play.play_controller.UI"):
            self.ctrl.initialize(size=10, board_type="board", player_config=test_config)

        self.ctrl.notify_ui.assert_called_once()

    # ========================================================
    # MOVE POSSIBLE TESTS
    # ========================================================

    def test_move_possible_returns_board_result(self):
        self.mock_board.move_possible = MagicMock(return_value=True)
        result = self.ctrl.move_possible(PlayerColor.RED)
        self.assertTrue(result)

    def test_move_possible_converts_player_color_to_bool(self):
        self.ctrl.move_possible(PlayerColor.RED)
        self.mock_board.move_possible.assert_called_once_with(PlayerColor.RED)

    def test_move_possible_handles_none_board(self):
        self.ctrl._board = None
        result = self.ctrl.move_possible(PlayerColor.RED)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
