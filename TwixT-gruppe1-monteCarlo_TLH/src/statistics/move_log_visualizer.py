from typing import Dict, Any, Optional

import matplotlib
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection

matplotlib.use('TkAgg')

from ..board.model_board import ModelBoard
from ..player.player_color import PlayerColor
from ..ui.grid import grid


class MoveLogVisualizer:
    """
    Visualizes TwixT game move logs using the TwixT UI.
    
    Features:
    - Displays the game board using the actual UI grid
    - Shows peg positions with colors (RED/BLACK)
    - Displays links between pegs
    - Interactive replay with navigation buttons
    - Step-by-step move visualization
    """
    
    def __init__(self, move_log_data: Dict[str, Any]):
        """
        Initialize the visualizer with move log data.
        
        Args:
            move_log_data: Dictionary containing move log data (from MoveLogger.load())
        """
        self.log_data = move_log_data
        self.board_size = move_log_data.get('board_size', 24)
        self.moves = move_log_data.get('moves', [])
        self.game_id = move_log_data.get('game_id', 'Unknown')
        
        self.board = None
        self.fig = None
        self.ax = None
        self.grid_obj = None
        self.state = None
        
    def _create_figure(self, title_suffix: str = "") -> None:
        """Create the matplotlib figure with grid."""
        if self.fig is not None:
            plt.close(self.fig)
        
        plt.rcParams['keymap.save'] = ()
        self.fig = plt.figure(figsize=(12, 10))
        self.ax = self.fig.add_subplot()
        
        # Create grid using the same UI grid class
        self.grid_obj = grid(self.fig, self.ax, self.board_size - 1)
        
        # Initialize state for tracking pegs and links
        colors = ["orange", "red", "black"]
        self.state = {
            "current_player": 1,
            "ax": self.ax,
            "tempSelection": None,
            1: {"pegs": [], "pegsGraph": None, "links": [], "linksGraph": None},
            2: {"pegs": [], "pegsGraph": None, "links": [], "linksGraph": None}
        }
        
        # Create line collections for players
        for player in range(1, 3):
            (self.state[player]["pegsGraph"],) = self.ax.plot([], [], "s", color=colors[player], markersize=10)
            self.state[player]["linksGraph"] = self.ax.add_collection(
                LineCollection([], colors=colors[player], linewidths=2)
            )
        
        # Add title and info
        title = f"TwixT Game Replay: {self.game_id}"
        if title_suffix:
            title += f" - {title_suffix}"
        self.ax.set_title(title, fontsize=14, fontweight='bold')
        
        self._info_box = self.ax.text(
            0, -0.1,
            "Use button controls to navigate",
            transform=self.ax.transAxes,
            fontsize=10
        )

    def _update_board_display(self) -> None:
        """Update the board display based on current board state."""
        if self.board is None or self.state is None:
            return
        
        # Clear pegs and links
        for player in range(1, 3):
            self.state[player]["pegs"] = []
            self.state[player]["links"] = []
        
        # Extract pegs from board
        for x in range(0, self.board.size):
            for y in range(0, self.board.size):
                if self.board.pegs[x][y] is not None:
                    if self.board.pegs[x][y]:  # RED player
                        self.state[1]["pegs"].append((x, y))
                    else:  # BLACK player
                        self.state[2]["pegs"].append((x, y))
        
        # Extract links from board
        for link in self.board.links:
            player = 1 if link[4] else 2
            self.state[player]["links"].append([(link[0], link[1]), (link[2], link[3])])
        
        self._redraw()

    def _redraw(self) -> None:
        """Redraw the board with current state."""
        if self.state is None:
            return
        
        colors = ["orange", "red", "black"]
        
        # Update pegs
        for player in range(1, 3):
            if self.state[player]["pegsGraph"] is not None:
                if self.state[player]["pegs"]:
                    xs, ys = zip(*self.state[player]["pegs"])
                    self.state[player]["pegsGraph"].set_data(xs, ys)
                else:
                    self.state[player]["pegsGraph"].set_data([], [])
        
        # Update links
        for player in range(1, 3):
            if self.state[player]["linksGraph"] is not None:
                self.state[player]["linksGraph"].set_segments(self.state[player]["links"])
        
        self.fig.canvas.draw()

    def create_replay_ui(self) -> None:
        """
        Create an interactive UI for replaying the game.
        Displays the game board with navigation controls.
        """
        self.board = ModelBoard(self.board_size)
        
        end_reason = self.log_data.get('game_end_reason', 'Unknown')
        winner = self.log_data.get('winner', 'None')
        self._create_figure(f"Final: {winner} | {end_reason}")
 
        ax_prev = self.fig.add_axes([0.3, 0.02, 0.1, 0.04])
        ax_next = self.fig.add_axes([0.42, 0.02, 0.1, 0.04])
        ax_reset = self.fig.add_axes([0.54, 0.02, 0.1, 0.04])
        
        btn_prev = plt.Button(ax_prev, '← Previous')
        btn_next = plt.Button(ax_next, 'Next →')
        btn_reset = plt.Button(ax_reset, 'Reset')
        
        self.current_move_index = -1
        
        def on_next(event):
            if self.current_move_index < len(self.moves) - 1:
                self.current_move_index += 1
                self._play_move(self.current_move_index)
                self._update_info_box()
        
        def on_prev(event):
            if self.current_move_index > -1:
                self.current_move_index -= 1
                self._reconstruct_board_to_move(self.current_move_index)
                self._update_info_box()
        
        def on_reset(event):
            self.current_move_index = -1
            self.board = ModelBoard(self.board_size)
            self._update_board_display()
            self._update_info_box()
        
        btn_next.on_clicked(on_next)
        btn_prev.on_clicked(on_prev)
        btn_reset.on_clicked(on_reset)
        
        self._update_board_display()
        self._update_info_box()
        
        plt.show()

    def _play_move(self, move_index: int) -> None:
        """Play a single move."""
        if move_index < 0 or move_index >= len(self.moves):
            return
        
        move_data = self.moves[move_index]
        player_color = PlayerColor.RED if move_data['player'] == 'RED' else PlayerColor.BLACK
        peg_pos = move_data['peg_position']
        links_to_add = [tuple(link) for link in move_data['links_added']]
        links_to_remove = [tuple(link) for link in move_data['links_removed']]
        
        self.board.do_move(
            peg_pos[0],
            peg_pos[1],
            player_color.as_bool,
            links_to_remove,
            links_to_add
        )
        
        self._update_board_display()

    def _reconstruct_board_to_move(self, move_index: int) -> None:
        """Reconstruct board state up to a specific move."""
        self.board = ModelBoard(self.board_size)
        
        for i in range(min(move_index + 1, len(self.moves))):
            self._play_move(i)

    def _update_info_box(self) -> None:
        """Update the information box with current move info."""
        if self.current_move_index == -1:
            info = "Initial board state | Click 'Next' to start"
        elif self.current_move_index < len(self.moves):
            move_data = self.moves[self.current_move_index]
            progress = f"Move {self.current_move_index + 1}/{len(self.moves)}"
            player = move_data['player']
            pos = move_data['peg_position']
            links_added = len(move_data['links_added'])
            links_removed = len(move_data['links_removed'])
            info = f"{progress} | {player} → {pos} | Links: +{links_added} -{links_removed}"
        else:
            info = "Game finished!"
        
        self._info_box.set_text(info)

    def plot_final_state(self, output_path: Optional[str] = None) -> Optional[str]:
        """
        Plot the final board state.
        
        Args:
            output_path: Path to save the figure (if None, displays interactively)
            
        Returns:
            Path to saved figure if output_path provided
        """
        # Initialize and reconstruct full game
        self.board = ModelBoard(self.board_size)
        for i in range(len(self.moves)):
            self._play_move(i)
        
        self.current_move_index = len(self.moves) - 1
        
        winner = self.log_data.get('winner', 'None')
        self._create_figure(f"Final State (Winner: {winner})")
        
        self._update_board_display()
        self._update_info_box()
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            print(f"Saved visualization to: {output_path}")
            plt.close()
            return output_path
        else:
            plt.show()
            return None

    def plot_summary(self, output_path: Optional[str] = None) -> Optional[str]:
        """
        Plot a summary with multiple board states (start, middle, end).
        
        Args:
            output_path: Path to save the figure
            
        Returns:
            Path to saved figure if output_path provided
        """
        total_moves = len(self.moves)
        
        key_indices = [-1] 
        if total_moves > 0:
            if total_moves > 3:
                key_indices.append(total_moves // 2) 
            key_indices.append(total_moves - 1)  # Last move
        
        fig, axes = plt.subplots(1, len(key_indices), figsize=(16, 6))
        if len(key_indices) == 1:
            axes = [axes]
        
        for ax_idx, move_idx in enumerate(key_indices):
            temp_board = ModelBoard(self.board_size)
            if move_idx >= 0:
                for i in range(move_idx + 1):
                    move_data = self.moves[i]
                    player_color = PlayerColor.RED if move_data['player'] == 'RED' else PlayerColor.BLACK
                    peg_pos = move_data['peg_position']
                    links_to_add = [tuple(link) for link in move_data['links_added']]
                    links_to_remove = [tuple(link) for link in move_data['links_removed']]
                    temp_board.do_move(peg_pos[0], peg_pos[1], player_color.as_bool, links_to_remove, links_to_add)
            
            # Draw on subplot
            ax = axes[ax_idx]
            grid(fig, ax, self.board_size - 1)
            
            # Draw pegs and links
            colors = ["orange", "red", "black"]
            for player_idx, player in enumerate([1, 2], 1):
                pegs_red = []
                pegs_black = []
                
                for x in range(0, temp_board.size):
                    for y in range(0, temp_board.size):
                        if temp_board.pegs[x][y] is not None:
                            if temp_board.pegs[x][y]:
                                pegs_red.append((x, y))
                            else:
                                pegs_black.append((x, y))
                
                if player_idx == 1 and pegs_red:
                    xs, ys = zip(*pegs_red)
                    ax.plot(xs, ys, "s", color=colors[player_idx], markersize=10)
                elif player_idx == 2 and pegs_black:
                    xs, ys = zip(*pegs_black)
                    ax.plot(xs, ys, "s", color=colors[player_idx], markersize=10)
                
                links = []
                for link in temp_board.links:
                    p = 1 if link[4] else 2
                    if p == player_idx:
                        links.append([(link[0], link[1]), (link[2], link[3])])
                
                if links:
                    line_collection = LineCollection(links, colors=colors[player_idx], linewidths=2)
                    ax.add_collection(line_collection)
            
            if move_idx == -1:
                title = "Start"
            else:
                title = f"Move {move_idx + 1}/{total_moves}\n({self.moves[move_idx]['player']})"
            ax.set_title(title, fontsize=11)
        
        fig.suptitle(f"Game Summary: {self.game_id}", fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            print(f"Saved summary to: {output_path}")
            plt.close()
            return output_path
        else:
            plt.show()
            return None
