import unittest
from unittest.mock import MagicMock, patch
from src.play_controller.play_controller import PlayController
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType


class TestPlayController(unittest.TestCase):
    def setUp(self):
        # common controller and mocks used by many tests
        self.ctrl = PlayController()

        # default UI mock
        self.ctrl._ui = MagicMock()
        self.ctrl._ui.update_view = MagicMock()
        self.ctrl._ui.nextPlayer = MagicMock()

        # default board mock
        self.mock_board = MagicMock()
        self.mock_board.do_move = MagicMock(return_value=True)
        self.mock_board.check_win = MagicMock(return_value=False)
        self.mock_board.move_possible = MagicMock(return_value=True)
        self.ctrl._board = self.mock_board

        # default players and player entries
        self.mock_red = MagicMock()
        self.mock_black = MagicMock()
        # ensure players have sync_test_board and get_move where relevant
        self.mock_red.sync_test_board = MagicMock()
        self.mock_black.sync_test_board = MagicMock()
        self.mock_black.get_move = MagicMock()
        self.ctrl.red_player = self.mock_red
        self.ctrl.black_player = self.mock_black
        self.ctrl._player_entries = {
            self.mock_red: (PlayerColor.RED, PlayerType.HUMAN),
            self.mock_black: (PlayerColor.BLACK, PlayerType.RANDOM),
        }

        # a sample move used in several tests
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

    # --------------------------------------------------------
    # OBSERVER PATTERN TESTS
    # --------------------------------------------------------

    def test_update_calls_notify_ui_and_notify_players(self):
        self.ctrl.notify_ui = MagicMock()
        self.ctrl.notify_players = MagicMock()

        mock_board = MagicMock()

        self.ctrl.update(mock_board)

        self.ctrl.notify_ui.assert_called_once_with(mock_board)
        self.ctrl.notify_players.assert_called_once_with(mock_board)

    def test_notify_ui_calls_update_board_view(self):
        self.ctrl.notify_ui(self.mock_board)

        self.ctrl._ui.update_view.assert_called_once_with(self.mock_board)

    def test_notify_ui_when_ui_is_none(self):
        self.ctrl._ui = None
        # should not raise
        self.ctrl.notify_ui(self.mock_board)

    def test_notify_players_calls_sync_test_board_on_both_players(self):
        self.ctrl.notify_players(self.mock_board)

        self.mock_red.sync_test_board.assert_called_once()
        self.mock_black.sync_test_board.assert_called_once()

    # --------------------------------------------------------
    # SETUP OBSERVER TESTS
    # --------------------------------------------------------

    def test_setup_observers_registers_controller_as_observer(self):
        ctrl = PlayController()
        mock_board = MagicMock()
        ctrl._board = mock_board

        ctrl.setup_observers()

        mock_board.register_observer.assert_called_once_with(ctrl)

    # --------------------------------------------------------
    # GET PLAYER METHODS TESTS
    # --------------------------------------------------------

    def test_get_player_name(self):
        player = MagicMock()
        self.ctrl._player_entries = {player: (PlayerColor.RED, PlayerType.HUMAN)}

        name = self.ctrl._get_player_name(player)

        self.assertEqual(name, PlayerColor.RED)

    def test_get_player_type(self):
        player = MagicMock()
        self.ctrl._player_entries = {player: (PlayerColor.RED, PlayerType.RANDOM)}

        ptype = self.ctrl._get_player_type(player)

        self.assertEqual(ptype, PlayerType.RANDOM)

    def test_get_player_by_color_red(self):
        player = self.ctrl._get_player_by_color(PlayerColor.RED)
        self.assertEqual(player, self.mock_red)

    def test_get_player_by_color_black(self):
        player = self.ctrl._get_player_by_color(PlayerColor.BLACK)
        self.assertEqual(player, self.mock_black)

    def test_get_player_by_color_invalid(self):
        player = self.ctrl._get_player_by_color(None)
        self.assertIsNone(player)

    # --------------------------------------------------------
    # ACQUIRE MOVE / RUN TESTS
    # --------------------------------------------------------

    def test_acquire_move_human_player_calls_prompt(self):
        human_player = MagicMock()
        # mark as human in entries
        self.ctrl._player_entries = {human_player: (PlayerColor.RED, PlayerType.HUMAN)}
        self.ctrl.prompt_human_move = MagicMock(return_value=self.mock_move)

        # call _acquire_move directly
        self.ctrl._acquire_move(human_player)

        self.ctrl.prompt_human_move.assert_called_once_with(self.ctrl._ui, human_player)

    def test_acquire_move_random_player_calls_get_move_and_do_move(self):
        random_player = MagicMock()
        random_player.get_move = MagicMock(return_value=self.mock_move)
        self.ctrl._player_entries = {random_player: (PlayerColor.RED, PlayerType.RANDOM)}
        # ensure board.do_move will be used
        self.ctrl._board = self.mock_board

        self.ctrl._acquire_move(random_player)

        random_player.get_move.assert_called_once()
        # note: PlayerColor conversion may be done inside controller; keep check flexible
        self.mock_board.do_move.assert_called()

    # --------------------------------------------------------
    # INITIALIZE TESTS
    # --------------------------------------------------------

    def test_initialize_sets_initialized_flag(self):
        self.ctrl.setup_board = MagicMock()
        self.ctrl.setup_ui = MagicMock()
        self.ctrl.create_players = MagicMock()
        self.ctrl.setup_observers = MagicMock()

        with patch("src.play_controller.play_controller.UI"):
            self.ctrl.initialize(size=10)

        self.assertTrue(self.ctrl.initialized)

    def test_initialize_calls_setup_methods_in_order(self):
        self.ctrl.setup_board = MagicMock()
        self.ctrl.setup_ui = MagicMock()
        self.ctrl.create_players = MagicMock()
        self.ctrl.setup_observers = MagicMock()

        with patch("src.play_controller.play_controller.UI"):
            self.ctrl.initialize(size=10)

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

        with patch("src.play_controller.play_controller.UI"):
            self.ctrl.initialize(size=10)

        self.ctrl.notify_ui.assert_called_once()

    def test_run_alternates_players(self):
        # prepare two players and entries
        human_player = MagicMock()
        human_player.get_move = MagicMock(return_value=self.mock_move)
        random_player = MagicMock()
        random_player.get_move = MagicMock(return_value=self.mock_move)

        self.ctrl._player_entries = {human_player: (PlayerColor.RED, PlayerType.HUMAN),
                                     random_player: (PlayerColor.BLACK, PlayerType.RANDOM)}
        players = list(self.ctrl._player_entries.keys())
        self.ctrl.red_player = players[0]
        self.ctrl.black_player = players[1]

        # prepare controller to use prompt_human_move for human
        self.ctrl.prompt_human_move = MagicMock(return_value=self.mock_move)
        self.ctrl._board = self.mock_board
        self.ctrl.initialized = True

        self.ctrl.run(max_turns=4)

        # human should have been prompted twice (RED turns)
        self.assertGreaterEqual(self.ctrl.prompt_human_move.call_count, 2)
        self.assertGreaterEqual(random_player.get_move.call_count, 2)
        self.assertEqual(self.mock_board.do_move.call_count, 4)
        self.assertEqual(self.mock_board.check_win.call_count, 4)
        self.assertEqual(self.ctrl._ui.nextPlayer.call_count, 4)

    def test_run_stops_at_max_turns(self):
        self.ctrl._acquire_move = MagicMock(return_value=False)
        self.ctrl._player_entries = {MagicMock(): (PlayerColor.RED, PlayerType.HUMAN)}
        self.ctrl.red_player = MagicMock()
        self.ctrl.black_player = MagicMock()
        self.ctrl.initialized = True

        self.ctrl.run(max_turns=5)

        self.assertEqual(self.ctrl._acquire_move.call_count, 5)

    def test_run_does_not_start_when_not_initialized(self):
        self.ctrl._acquire_move = MagicMock(return_value=False)
        self.ctrl._player_entries = {MagicMock(): (PlayerColor.RED, PlayerType.HUMAN)}
        self.ctrl.red_player = MagicMock()
        self.ctrl.black_player = MagicMock()
        self.ctrl.initialized = False

        self.ctrl.run(max_turns=10)

        self.assertEqual(self.ctrl._acquire_move.call_count, 0)


if __name__ == "__main__":
    unittest.main()