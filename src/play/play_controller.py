from typing import Optional

from .human_input_controller import HumanInputController
from .setup_controller import SetupController
from ..player.abstract_player import Player
from ..player.player_color import PlayerColor
from ..player.player_configuration import PlayerConfiguration
from ..player.player_type import PlayerType
from ..statistics.move_logger import MoveLogger
from ..twixt_board.abstract_twixt_board_observer import TwixtBoardObserver
from ..ui.UI import UI


class PlayController(HumanInputController, SetupController, TwixtBoardObserver):
    """
    PlayController is the central observer and coordinator.
    
    Responsibilities:
      - Own and manage ModelBoard
      - Register as observer to ModelBoard
      - Handle UI and Player updates when board changes
      - Manage player turns and game flow
      - Support headless (non-UI) gameplay
      - Optionally log moves to a JSON file
    """

    def __init__(self, enable_ui: bool = True, move_logger: Optional[MoveLogger] = None, log_moves: bool = False):
        super(HumanInputController, self).__init__()
        super(SetupController, self).__init__()
        self.initialized = False
        self.enable_ui = enable_ui
        self._ui_close_callback = None
        self.move_logger = move_logger
        self.log_moves = log_moves
        self.turn_count = 0

    #--------------------------------------------------------
    # PLAYER HELPERS
    #--------------------------------------------------------

    def get_player_by_color(self, player_color: PlayerColor) -> Optional[Player]: 
        if player_color == PlayerColor.RED:
            return self.red_player
        elif player_color == PlayerColor.BLACK:
            return self.black_player
        return None

    #--------------------------------------------------------
    # OBSERVER PATTERN - Called by ModelBoard
    #--------------------------------------------------------

    def update(self) -> None:
        """
        Called by ModelBoard when a move is made.
        Updates UI and syncs all players.
        """
        self.notify_ui()
        self.notify_players()

    def notify_ui(self) -> None:
        """Update UI with current board state (only if UI is enabled)"""
        if self.enable_ui and self._ui:
            self._ui.update_view_from_twixt_model(self._board.set_pegs, self._board.links)

    def notify_players(self) -> None:
        """Sync test boards for all players"""
        for player in (self.red_player, self.black_player):
            if player:
                player.sync_test_board()

    def register_ui_close_callback(self, callback) -> None:
        """
        Register a callback to be called when UI is closed.
        GameRunner can use this to handle graceful shutdown.
        
        Args:
            callback: Function to call on UI close
        """
        self._ui_close_callback = callback
        if self._ui:
            self._ui.register_close_callback(self._ui_close_callback)

    # --------------------------------------------------------
    # GAME CONTROL
    # --------------------------------------------------------

    def _get_player_move(self, player: Player):
        """Get a move from the player based on their type."""
        player_type = self._player_config.get_player_type(player._color)
        
        if player_type == PlayerType.HUMAN:
            if not self.enable_ui or not self._ui:
                raise RuntimeError("Cannot use HUMAN player in headless mode. Use maschine players instead.")
            return self.prompt_human_move(self._ui, player)
        else:
            return player.get_move()

    def _execute_move_on_board(self, player: Player, move) -> bool:
        """Execute a move on the board and return whether player won."""
        player_color = PlayerColor.from_char(move.player_color_char)
        ok = self._board.do_move(move)

        # Log move if enabled
        if self.log_moves and self.move_logger:
            self.turn_count += 1
            self.move_logger.log_move(
                turn=self.turn_count,
                player_color=player._color.name,
                position=move.position_of_peg,
                links_added=move.links_to_add,
                links_removed=move.links_to_remove
            )
        else:
            # Only print move if not logging
            print(f"Controller: player {player._color.name} {move.position_of_peg}, {move.player_color_char}, {move.links_to_remove}, {move.links_to_add} -> {ok}")
        return self._board.check_won(player_color)

    def acquire_move(self, player: Player) -> bool:
        """Acquire and execute a move for a player. Returns True if player won."""
        move = self._get_player_move(player)
        return self._execute_move_on_board(player, move)

    def initialize(self, size: int, board_type: str,player_config: PlayerConfiguration):
        """Create board and players. Only create UI if enabled. Register PlayController as observer."""
        if player_config is None:
            raise ValueError("Player configuration must be provided to initialize PlayController.")

        self.setup_board(size=size, board_type=board_type)
        
        if self.enable_ui:
            self._ui: UI = UI(self)
            self.setup_ui(self._ui)
        else:
            self._ui = None
            
        self.create_players(player_config=player_config, board=self._board)
        self.setup_observers()

        print(f"Controller: registered player name=Player({PlayerColor.RED.name}) type={player_config.red_player_type.name}")
        print(f"Controller: registered player name=Player({PlayerColor.BLACK.name}) type={player_config.black_player_type.name}")

        if self.enable_ui:
            self.notify_ui()
        self.initialized = True

    def move_possible(self, player_color: PlayerColor) -> bool:
        """Check if a move is possible for the given player color."""
        if not self._board:
            print("Controller: Board not initialized. Call initialize() first.")
            return False
        return self._board.move_possible(player_color)