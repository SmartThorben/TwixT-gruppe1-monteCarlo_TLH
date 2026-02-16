from enum import Enum

class OrderingStrategy(Enum):
    """Enum for different ordering strategies used in the minimax algorithm."""
    NO_ORDERING = "no ordering"
    CENTRAL = "central"
    RANDOM = "random"
    RING = "ring"
    LAST_MOVE_PROXIMITY = "last_move_proximity"
    CONNECTIVITY = "connectivity"
    
    @property
    def as_str(self) -> str:
        return self.value
    
    def __str__(self) -> str:
        """Return the string representation for serialization."""
        return self.value
