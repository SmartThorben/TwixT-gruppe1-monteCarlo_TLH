from enum import Enum
from typing import Optional


class PlayerType(Enum):
    """ Possible types of a player.

    The numerical representations (human = 0, random = 1) can be accessed via the standard attribut "value"
    """
    HUMAN = 0
    RANDOM = 1
    AIRULE = 2
    @staticmethod

    @property
    def as_char(self):
        match (self.value):
            case 0:
                return "H"
            case 1:
                return "R"
            case 2:
                return "M"

    @staticmethod
    def to_player_type(pt) -> Optional["PlayerType"]:
        """
        Parse a PlayerType from many input forms:
          - already a PlayerType -> return as-is
          - string (name or value) -> try enum lookup by name (case-insensitive) then by value
        Returns None if parsing fails.
        """
        if isinstance(pt, PlayerType):
            return pt
        if isinstance(pt, str):
            try:
                return PlayerType[pt.upper()]
            except Exception:
                try:
                    return PlayerType(pt)
                except Exception:
                    return None
        return None
