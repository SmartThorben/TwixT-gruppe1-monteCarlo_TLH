from typing import Optional, Tuple, Iterable
from src.play_controller.setup_controller import SetupController
from src.play_controller.human_input_controller import HumanInputController
from src.player.abstract_player import Player
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.ui.UI import UI   
from src.board.model_board import ModelBoard

class PlayController(HumanInputController, SetupController):
    """
    PlayController is the central observer and coordinator.
    
    Responsibilities:
      - Own and manage ModelBoard
      - Register as observer to ModelBoard
      - Handle UI and Player updates when board changes
      - Manage player turns and game flow
      - Support headless (non-UI) gameplay
    """

    DEFAULT_BOARD_SIZE = 24
    MAX_TURNS = 1000
    DEFAULT_PLAYER_CONFIG = [
        (PlayerColor.RED, PlayerType.HUMAN),
        (PlayerColor.BLACK, PlayerType.RANDOM),
    ] 

    def __init__(self, enable_ui: bool = True):
        super(HumanInputController, self).__init__()
        super(SetupController, self).__init__()
        self.initialized = False
        self.enable_ui = enable_ui

    #--------------------------------------------------------
    # PLAYER HELPERS
    #--------------------------------------------------------

    def _get_player_by_color(self, player_color: PlayerColor) -> Optional[Player]: 
        if player_color == PlayerColor.RED:
            return self.red_player
        elif player_color == PlayerColor.BLACK:
            return self.black_player
        return None  

    def _get_player_name(self, player: Player) -> str:
        return self._player_entries[player][0]

    def _get_player_type(self, player: Player) -> str:
        return self._player_entries[player][1]

    #--------------------------------------------------------
    # OBSERVER PATTERN - Called by ModelBoard
    #--------------------------------------------------------

    def update(self, board: ModelBoard) -> None:
        """
        Called by ModelBoard when a move is made.
        Updates UI and syncs all players.
        """
        self.notify_ui(board)
        self.notify_players(board)

    def notify_ui(self, board: ModelBoard) -> None:
        """Update UI with current board state (only if UI is enabled)"""
        if self.enable_ui and self._ui:
            self._ui.update_view(board)

    def notify_players(self, board: ModelBoard) -> None:
        """Sync test boards for all players"""
        if self.red_player:
            self.red_player.sync_test_board()
        if self.black_player:
            self.black_player.sync_test_board()

    # --------------------------------------------------------
    # GAME CONTROL
    # --------------------------------------------------------

    def _acquire_move(self, player: Player):
        if self._get_player_type(player) == PlayerType.HUMAN:
            if not self.enable_ui or not self._ui:
                raise RuntimeError("Cannot use HUMAN player in headless mode. Use maschine players instead.")
            move = self.prompt_human_move(self._ui, player)
    
        if self._get_player_type(player) == PlayerType.RANDOM:
            move = player.get_move()


        ok = self._board.do_move(move.position_of_peg[0], move.position_of_peg[1], PlayerColor.from_char(move.player_color_char).as_bool, move.links_to_remove, move.links_to_add)
        print(f"Controller: player {self._get_player_name(player)} {move.position_of_peg}, {move.player_color_char}, {move.links_to_remove}, {move.links_to_add} -> {ok}")

        return self._board.check_win(PlayerColor.from_char(move.player_color_char).as_bool)

    def initialize(self, size: int = DEFAULT_BOARD_SIZE, player_configs: Optional[Iterable[Tuple[str, object]]] = DEFAULT_PLAYER_CONFIG):
        """Create board and players. Only create UI if enabled. Register PlayController as observer."""
        self._size = size
        self._player_configs = player_configs
        self.setup_board(size=size)
        
        if self.enable_ui:
            self._ui: UI = UI(self)
            self.setup_ui(self._ui)
        else:
            self._ui = None
            
        self.create_players(player_configs=player_configs, board=self._board)
        self.setup_observers()

        print(f"Controller: registered player name=Player({self._player_entries[self.red_player][0].name}) type={self._player_entries[self.red_player][1].name}")
        print(f"Controller: registered player name=Player({self._player_entries[self.black_player][0].name}) type={self._player_entries[self.black_player][1].name}")      

        if self.enable_ui:
            self.notify_ui(self._board)
        self.initialized = True

    def run(self, max_turns: int = MAX_TURNS) -> Optional[PlayerColor]:
        """
        Run the game loop until a winner is found or max turns reached.
        
        Returns:
            PlayerColor: The winning player color (RED or BLACK)
            None: If no winner (draw/max turns reached)
        """
        turn = 0

        if not self.initialized:
            print("Controller: Game not initialized yet. Run initialize() first.")
            return None
        
        next_player = PlayerColor.RED

        while turn < max_turns:
            underlying_player = self._get_player_by_color(next_player)
            if underlying_player is None:
                print(f"Controller: next player {next_player.name} not found")
                return None
            
            if not self._board.move_possible(next_player.as_bool):
                print("Controller: No moves possible for next player. Game over.")
                if self.enable_ui:
                    self.set_game_over(self._ui, None)
                    self._ui._on_close(None)
                winner = None
                return winner

            print(f"Controller: next player {next_player.name}")
            try:
                check_win = self._acquire_move(underlying_player)
            except ValueError:
                print("Game was ended by Window closing")
                return None

            if check_win:
                if self.enable_ui:
                    self.set_game_over(self._ui, next_player)
                    self._ui._on_close(None)
                print(f"Controller: Player {next_player.name} wins!")
                return next_player
                   
            if self.enable_ui:
                self._ui.nextPlayer()
            next_player = PlayerColor.BLACK if next_player == PlayerColor.RED else PlayerColor.RED
            turn += 1

        print("Controller: game loop finished - max turns reached")
        if self.enable_ui:
            self._ui._on_close(None)
        winner = None
        return winner