from dataclasses import dataclass
from typing import Dict, Any, Union

from .player_color import PlayerColor
from .player_type import PlayerType


@dataclass
class PlayerConfiguration:
    """
    Configuration for a game's player setup.
    
    Encapsulates player types, colors, and optional parameters for both players.
    Provides validation and convenient access methods.
    """
    name: str
    red_player_type: PlayerType
    black_player_type: PlayerType
    red_player_params: Dict[str, Any] = None
    black_player_params: Dict[str, Any] = None

    def __post_init__(self):
        """Validate and initialize default values."""
        if self.red_player_params is None:
            self.red_player_params = {}
        if self.black_player_params is None:
            self.black_player_params = {}

    @classmethod
    def from_json(cls, data: Union[Dict[str, Any], str]) -> 'PlayerConfiguration':
        """
        Create PlayerConfiguration from JSON data.
        
        Args:
            data: Dictionary with configuration data or JSON string
            
        Returns:
            PlayerConfiguration instance
            
        Raises:
            ValueError: If required fields are missing or invalid
        """
        import json
        
        # Handle JSON string input
        if isinstance(data, str):
            data = json.loads(data)
        
        # Extract required fields
        name = data.get('name')
        
        # Parse player types (convert string to PlayerType enum)
        red_type_str = data.get('red_player_type', 'human')
        black_type_str = data.get('black_player_type', 'random')
        
        try:
            red_player_type = PlayerType[red_type_str.upper()]
        except KeyError:
            raise ValueError(f"Invalid red_player_type: {red_type_str}")
        
        try:
            black_player_type = PlayerType[black_type_str.upper()]
        except KeyError:
            raise ValueError(f"Invalid black_player_type: {black_type_str}")
        
        # Extract optional parameters
        red_player_params = data.get('red_player_params', {})
        black_player_params = data.get('black_player_params', {})
        
        return cls(
            name=name,
            red_player_type=red_player_type,
            black_player_type=black_player_type,
            red_player_params=red_player_params,
            black_player_params=black_player_params
        )

    def get_player_type(self, color: PlayerColor) -> PlayerType:
        """
        Get the player type for a given color.
        
        Args:
            color: Player color
            
        Returns:
            PlayerType for the specified color
            
        Raises:
            ValueError: If color is invalid
        """
        if color == PlayerColor.RED:
            return self.red_player_type
        elif color == PlayerColor.BLACK:
            return self.black_player_type
        else:
            raise ValueError(f"Invalid player color: {color}")

    def get_player_params(self, color: PlayerColor) -> Dict[str, Any]:
        """
        Get the player parameters for a given color.
        
        Args:
            color: Player color
            
        Returns:
            Dictionary of parameters for the specified color
            
        Raises:
            ValueError: If color is invalid
        """
        if color == PlayerColor.RED:
            return self.red_player_params
        elif color == PlayerColor.BLACK:
            return self.black_player_params
        else:
            raise ValueError(f"Invalid player color: {color}")
