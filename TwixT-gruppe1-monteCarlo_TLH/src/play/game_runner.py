import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Optional, List, Union

from ..statistics.move_logger import MoveLogger
from ..statistics.suite_parameters import SuiteParameters
from .play_controller import PlayController
from ..player.measured_player import MeasuredPlayer
from ..player.player_color import PlayerColor
from ..player.player_configuration import PlayerConfiguration
from ..statistics.play_measurements import PlayMeasurements
from ..statistics.statistics_collector import StatisticsCollector


class GameRunner:
    """
    GameRunner manages multiple game sessions and collects statistics.
    
    Responsibilities:
      - Run multiple games with the same configuration
      - Collect statistics for each game and each player
      - Coordinate PlayController and StatisticsCollector
      - Save aggregated statistics after all games
      - Load and parse game configurations
    """
    DEFAULT_BOARD_SIZE = 24
    DEFAULT_MAX_TURNS = 1000
    DEFAULT_ENABLE_UI = True
    DEFAULT_NR_GAMES = 1
    DEFAULT_BOARD_TYPE = "board"
    
    def __init__(self, stats_collector: Optional[StatisticsCollector] = None, parallel_games: int = 1):
        """
        Initialize the GameRunner.
        
        Args:
            stats_collector: Optional StatisticsCollector instance. 
                           If None, a new one will be created.
            parallel_games: Number of games to run in parallel (default: 1)
        """
        self._stats_collector = stats_collector if stats_collector else StatisticsCollector()
        self.exit_requested = False
        self.parallel_games = max(1, parallel_games)  # Ensure at least 1
        self.current_statistics_id = None

    @staticmethod
    def load_config(config_input: Union[str, List[dict]]) -> Union[dict, List[dict]]:
        """Load configuration from JSON file or list of dictionaries.
        
        Supports two input formats:
        1. Path to a JSON file (single or multiple configs)
        2. List of dictionaries (code-based configuration)
        
        Args:
            config_input: Either a path to a JSON file or a list of dictionaries
            
        Returns:
            dict or List[dict]: Configuration dictionary/dictionaries
        """
        # If it's already a list of dictionaries, return it directly
        if isinstance(config_input, list):
            return config_input
        
        # Otherwise, try to load from file
        try:
            with open(config_input, 'r') as file:
                config = json.load(file)
            return config
        except FileNotFoundError:
            print(f"Configuration file '{config_input}' not found.")
            return None
        except json.JSONDecodeError as ex:
            print(f"Invalid JSON in configuration file: {ex}")
            return None

    def run_from_config(self, config_input: Union[str, List[dict]]) -> None:
        """Run games from configuration file or list of dictionaries.
        
        Supports two input formats:
        1. Path to a JSON file containing a single config dict or list of configs
        2. List of dictionaries (code-based batch configuration)
        
        For batch processing with multiple configs, wrap them in a list:
        
        Example JSON file with multiple configs:
        [
            {"name": "Config1", "size": 9, "games": 5, ...},
            {"name": "Config2", "size": 12, "games": 3, ...}
        ]
        
        Example code-based batch configuration:
        configs = [
            {"name": "Config1", "size": 9, "games": 5, ...},
            {"name": "Config2", "size": 12, "games": 3, ...}
        ]
        runner.run_from_config(configs)
        
        Args:
            config_input: Either a path to a JSON file or a list of configuration dictionaries
        """
        if config_input is None:
            print("GameRunner: No configuration input provided.")
            return
        
        config = self.load_config(config_input)
        if config is None:
            print("GameRunner: Failed to load configuration.")
            return
        
        # Handle both single config (dict) and multiple configs (list)
        configs = config if isinstance(config, list) else [config]
        
        # Process each configuration
        for idx, single_config in enumerate(configs):
            if not isinstance(single_config, dict):
                print(f"GameRunner: Configuration {idx + 1} is not a dictionary. Skipping.")
                continue
                
            config_name = single_config.get("name", f"Configuration {idx + 1}")
            total_configs = len(configs)
            if total_configs > 1:
                print(f"\nGameRunner: Running configuration {idx + 1}/{total_configs}: {config_name}")
            else:
                print(f"GameRunner: Running with configuration: {config_name}")
            
            # Extract configuration parameters
            try:
                player_config = PlayerConfiguration.from_json(single_config)
                size = single_config.get("size", GameRunner.DEFAULT_BOARD_SIZE)
                max_turns = single_config.get("max_turns", GameRunner.DEFAULT_MAX_TURNS)
                enable_ui = single_config.get("enable_ui", GameRunner.DEFAULT_ENABLE_UI)
                games = single_config.get("games", GameRunner.DEFAULT_NR_GAMES)
                enable_move_log = single_config.get("move_log", False)
                board_type = single_config.get("board_type", GameRunner.DEFAULT_BOARD_TYPE)
            except (ValueError, KeyError) as e:
                print(f"GameRunner: Error parsing configuration {idx + 1}: {e}")
                continue
            
            # Run games for this configuration
            self.run_games(
                num_games=games,
                board_size=size,
                board_type=board_type,
                player_config=player_config,
                max_turns=max_turns,
                enable_ui=enable_ui,
                enable_move_log=enable_move_log
            )

    def run_games(
        self,
        num_games: int,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> None:
        """
        Run multiple games and collect statistics.
        
        Supports parallel execution based on self.parallel_games setting.
        
        Args:
            num_games: Number of games to play
            board_size: Size of the game board
            board_type: type of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns per game
            enable_ui: Whether to enable UI for games (automatically disabled for parallel mode)
            enable_move_log: Whether to log moves to JSON files
        """
        if player_config is None:
            raise ValueError("Player configuration must be provided to run games.")

        print(f"GameRunner: Starting {num_games} game(s) with board size {board_size}")
        if self.parallel_games > 1:
            print(f"GameRunner: Running up to {self.parallel_games} games in parallel")
            # Disable UI for parallel execution since UI is blocking
            if enable_ui:
                print("GameRunner: UI disabled for parallel execution")
                enable_ui = False
        if enable_move_log:
            print("GameRunner: Move logging enabled")
        print(f"GameRunner: {player_config}")

        suite_params = SuiteParameters(
            name=player_config.name,
            board_size=board_size,
            board_type=board_type,
            player_red_type_name=player_config.red_player_type.name,
            player_black_type_name=player_config.black_player_type.name,
            player_red_params=player_config.red_player_params,
            player_black_params=player_config.black_player_params
        )
        self._stats_collector.start_measurement_suite(suite_params)

        # Set statistics_id for this measurement suite
        self.current_statistics_id = datetime.now().strftime('%Y%m%d_%H%M%S')

        if self.parallel_games > 1:
            self._run_games_parallel(num_games, board_size, board_type,player_config, max_turns, enable_ui, enable_move_log)
        else:
            self._run_games_sequential(num_games, board_size, board_type,player_config, max_turns, enable_ui, enable_move_log)

        # Save aggregated statistics after all games
        print("GameRunner: All games completed. Saving statistics...")
        self._stats_collector.save_total_statistics()


    def _run_games_sequential(
        self,
        num_games: int,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> None:
        """
        Run games sequentially (one after another).
        
        Args:
            num_games: Number of games to play
            board_size: Size of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns per game
            enable_ui: Whether to enable UI for games
            enable_move_log: Whether to log moves to JSON files
        """
        for game_num in range(num_games):
            if num_games > 1:
                print(f"GameRunner: Game {game_num + 1}/{num_games}")
            
            self._run_single_game(
                play_no=game_num,
                board_size=board_size,
                board_type=board_type,
                player_config=player_config,
                max_turns=max_turns,
                enable_ui=enable_ui,
                enable_move_log=enable_move_log
            )


    def _run_games_parallel(
        self,
        num_games: int,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> None:
        """
        Run games in parallel using ThreadPoolExecutor.
        
        Args:
            num_games: Number of games to play
            board_size: Size of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns per game
            enable_ui: Whether to enable UI for games (note: may be ignored in parallel mode)
            enable_move_log: Whether to log moves to JSON files
        """
        # Dictionary to store results with game number as key
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.parallel_games) as executor:
            futures = {
                executor.submit(
                    self._run_single_game_parallel,
                    play_no=game_num,
                    board_size=board_size,
                    board_type=board_type,
                    player_config=player_config,
                    max_turns=max_turns,
                    enable_ui=enable_ui,
                    enable_move_log=enable_move_log
                ): game_num
                for game_num in range(num_games)
            }
            
            completed = 0
            for future in as_completed(futures):
                completed += 1
                game_num = futures[future]
                try:
                    play_measurements = future.result()
                    results[game_num] = play_measurements
                    if num_games > 1:
                        print(f"GameRunner: Game {game_num + 1}/{num_games} completed ({completed}/{num_games})")
                except Exception as e:
                    print(f"GameRunner: Game {game_num + 1} failed with error: {e}")
        
        # Send measurements to collector in correct order
        for game_num in range(num_games):
            if game_num in results:
                self._stats_collector.send_play_measurements(game_num, results[game_num])


    def _run_single_game(
        self,
        play_no: int,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> None:
        """
        Run a single game and collect its measurements.
        
        Args:
            play_no: Game number (0-indexed)
            board_size: Size of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns for this game
            enable_ui: Whether to enable UI
            enable_move_log: Whether to log moves to JSON files
        """
        play_measurements = self._run_single_game_impl(
            board_size, board_type, player_config, max_turns, enable_ui, enable_move_log
        )
        
        # Send measurements to collector
        self._stats_collector.send_play_measurements(play_no, play_measurements)

    def _run_single_game_parallel(
        self,
        play_no: int,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> PlayMeasurements:
        """
        Run a single game in parallel and return measurements.
        
        This method is used for parallel execution and returns measurements
        instead of directly sending them to the collector (to maintain correct ordering).
        
        Args:
            play_no: Game number (0-indexed)
            board_size: Size of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns for this game
            enable_ui: Whether to enable UI
            enable_move_log: Whether to log moves to JSON files
            
        Returns:
            PlayMeasurements instance
        """
        return self._run_single_game_impl(
            board_size, board_type, player_config, max_turns, enable_ui, enable_move_log
        )

    def _run_single_game_impl(
        self,
        board_size: int,
        board_type: str,
        player_config: PlayerConfiguration,
        max_turns: int,
        enable_ui: bool,
        enable_move_log: bool = False
    ) -> PlayMeasurements:
        """
        Implementation for running a single game.
        
        Common logic used by both sequential and parallel execution.
        
        Args:
            board_size: Size of the game board
            player_config: PlayerConfiguration instance
            max_turns: Maximum turns for this game
            enable_ui: Whether to enable UI
            enable_move_log: Whether to log moves to JSON files
            
        Returns:
            PlayMeasurements instance
        """
        # Reset exit flag for each new game
        self.exit_requested = False
        
        # Create move logger if enabled with current statistics_id
        move_logger = MoveLogger(statistics_id=self.current_statistics_id) if enable_move_log else None
        
        # Create and initialize controller with move logger
        ctrl = PlayController(enable_ui=enable_ui, move_logger=move_logger, log_moves=enable_move_log)
        ctrl.initialize(size=board_size, board_type = board_type,player_config=player_config)
        
        # Set board size in move logger
        if move_logger:
            move_logger.set_board_size(board_size)
        
        # Register UI close callback if UI is enabled
        if enable_ui:
            ctrl.register_ui_close_callback(self._handle_ui_close)

        play_measurements = self._execute_game_loop(ctrl, max_turns=max_turns)
        
        # If move logging was enabled, save the log and attach to measurements
        if move_logger:
            log_path = move_logger.save()
            play_measurements.move_log_path = log_path
            play_measurements.move_log_data = move_logger.get_summary()
        
        return play_measurements


    def _execute_game_loop(
        self,
        ctrl: PlayController,
        max_turns: int,
    ) -> PlayMeasurements:
        """
        Execute the main game loop handling player turns and win conditions.
        
        Args:
            ctrl: PlayController instance
            max_turns: Maximum turns
            
        Returns:
            PlayMeasurements instance
        """
        turn = 0
        next_player = PlayerColor.RED
        no_winner_measurements = PlayMeasurements(winner=None)
        while turn < max_turns:
            turn += 1
            # Check if game runner wants to exit
            if self.exit_requested:
                print("GameRunner: Game terminated by user")
                if ctrl.move_logger:
                    ctrl.move_logger.log_game_end("Game terminated by user")
                return no_winner_measurements

            # Get current player
            player = ctrl.get_player_by_color(next_player)
            if player is None:
                print(f"GameRunner: Player {next_player.name} not found")
                if ctrl.move_logger:
                    ctrl.move_logger.log_game_end(f"Player {next_player.name} not found")
                return no_winner_measurements

            # Check if move is possible
            if not ctrl.move_possible(next_player):
                print(f"GameRunner: No moves possible for {next_player.name}. Game over.")
                if ctrl.move_logger:
                    ctrl.move_logger.log_game_end(f"No moves possible for {next_player.name}")
                return no_winner_measurements
            
            # Acquire the actual move including removed and added links
            try:
                check_win = ctrl.acquire_move(player)
            except ValueError:
                print("GameRunner: Invalid move encountered, terminating game.")
                if ctrl.move_logger:
                    ctrl.move_logger.log_game_end("Invalid move encountered")
                return no_winner_measurements
            
            # Check win condition
            if check_win:
                print(f"GameRunner: Player {next_player.name} wins!")
                if ctrl.enable_ui:
                    ctrl.set_game_over(ctrl._ui, next_player)
                    ctrl._ui._on_close(None)

                play_measurements = PlayMeasurements(player.player_type)

                if isinstance(player, MeasuredPlayer):
                    play_measurements.winner_measurements = player.measurements

                # Log game end with winner
                if ctrl.move_logger:
                    ctrl.move_logger.log_game_end(
                        f"Player {next_player.name} won",
                        winner=next_player.name
                    )

                return play_measurements

            # Update UI for next player
            if ctrl.enable_ui:
                ctrl._ui.nextPlayer()

            # Switch player in loop/turn
            next_player = PlayerColor.BLACK if next_player == PlayerColor.RED else PlayerColor.RED

        # Max turns reached
        print("GameRunner: Max turns reached - game ends in draw")
        if ctrl.move_logger:
            ctrl.move_logger.log_game_end("Max turns reached - draw")
        if ctrl.enable_ui:
            ctrl._ui._on_close(None)

        return no_winner_measurements
    

    def _handle_ui_close(self) -> None:
        """
        Handle graceful shutdown when UI close event is triggered.
        Sets exit_requested flag to terminate game loop.
        """
        print("GameRunner: UI close event received, requesting game exit...")
        self.exit_requested = True
