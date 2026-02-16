"""
Move logger for recording game moves to a file.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


class MoveLogger:
    """
    Logs moves from a TwixT game to a JSON file.
    
    Records:
    - Player moves (position, links added/removed)
    - Player color
    - Turn number
    - Game end reason
    
    Saves to: out/moves/{statistics_id}/{game_id}_moves.json
    (organized by statistics session, not individual games)
    """

    def __init__(self, output_dir: str = "out", game_id: Optional[str] = None, statistics_id: Optional[str] = None):
        """
        Initialize the MoveLogger.
        
        Args:
            output_dir: Base output directory (default: "out")
            game_id: Unique identifier for the game (auto-generated if None)
            statistics_id: Statistics session ID (from TwixT_statistics filename)
        """
        self.base_output_dir = Path(output_dir)
        self.game_id = game_id or f"game_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        self.statistics_id = statistics_id or datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Create structured directory: out/moves/{statistics_id}/
        self.moves_dir = self.base_output_dir / "moves" / self.statistics_id
        self.moves_dir.mkdir(parents=True, exist_ok=True)
        
        self.moves: List[Dict[str, Any]] = []
        self.game_end_reason: Optional[str] = None
        self.winner: Optional[str] = None
        self.board_size: Optional[int] = None
        self.move_log_file: Path = self.moves_dir / f"{self.game_id}_moves.json"

    def set_board_size(self, size: int) -> None:
        """Set the board size (needed for visualization)."""
        self.board_size = size

    def log_move(
        self,
        turn: int,
        player_color: str,
        position: tuple,
        links_added: List[tuple],
        links_removed: List[tuple]
    ) -> None:
        """
        Log a single move.
        
        Args:
            turn: Turn number (1-indexed)
            player_color: Color of the player ("RED" or "BLACK")
            position: (row, col) position of the peg
            links_added: List of links added
            links_removed: List of links removed
        """
        move_record = {
            "turn": turn,
            "player": player_color,
            "peg_position": list(position),
            "links_added": [list(link) for link in links_added],
            "links_removed": [list(link) for link in links_removed]
        }
        self.moves.append(move_record)

    def log_game_end(self, reason: str, winner: Optional[str] = None) -> None:
        """
        Log the reason for game end.
        
        Args:
            reason: Reason for game end (e.g., "Player won", "No moves possible", "Max turns reached")
            winner: Color of the winning player (if applicable)
        """
        self.game_end_reason = reason
        self.winner = winner

    def save(self) -> str:
        """
        Save the move log to a JSON file.
        
        Returns:
            Path to the saved file
        """
        log_data = {
            "game_id": self.game_id,
            "statistics_id": self.statistics_id,
            "timestamp": datetime.now().isoformat(),
            "board_size": self.board_size,
            "total_moves": len(self.moves),
            "moves": self.moves,
            "game_end_reason": self.game_end_reason,
            "winner": self.winner
        }
        
        file_path = self.move_log_file
        with open(file_path, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        return str(file_path)

    @staticmethod
    def load(file_path: str) -> Dict[str, Any]:
        """
        Load a move log from a JSON file.
        
        Args:
            file_path: Path to the move log file
            
        Returns:
            Dictionary containing move log data
        """
        with open(file_path, 'r') as f:
            return json.load(f)

    def get_moves(self) -> List[Dict[str, Any]]:
        """Get all recorded moves."""
        return self.moves

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the game."""
        red_moves = sum(1 for m in self.moves if m["player"] == "RED")
        black_moves = sum(1 for m in self.moves if m["player"] == "BLACK")
        
        return {
            "game_id": self.game_id,
            "total_moves": len(self.moves),
            "red_moves": red_moves,
            "black_moves": black_moves,
            "game_end_reason": self.game_end_reason,
            "winner": self.winner,
            "board_size": self.board_size
        }

    def get_game_dir(self) -> Path:
        """Get the game directory path."""
        return self.game_dir
