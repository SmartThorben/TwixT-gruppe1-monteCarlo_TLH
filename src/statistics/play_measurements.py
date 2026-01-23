from dataclasses import dataclass
from typing import Optional, Dict, Any

from .player_measurements import PlayerMeasurements
from ..player.player_type import PlayerType


@dataclass
class PlayMeasurements:
    """ Collection of measurements within a play
    """
    winner: PlayerType | None
    winner_measurements: PlayerMeasurements | None = None
    move_log_path: Optional[str] = None  # Path to move log file if enabled
    move_log_data: Optional[Dict[str, Any]] = None  # Move log data dictionary