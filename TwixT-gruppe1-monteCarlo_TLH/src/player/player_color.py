from enum import Enum


class PlayerColor(Enum):
    """ Possible colors of a player.

    The numerical representations (black = 0, red = 1) can be accessed via the standard attribut "value"
    """
    BLACK = 0
    RED = 1

    @property
    def as_char(self):
        """ Color as a character, B for black and R for red."""

        match (self.value):
            case 0:
                return "B"
            case 1:
                return "R"

    @property
    def other_player(self) -> "PlayerColor":
        """ Get the opposite color. """
        return PlayerColor.RED if self == PlayerColor.BLACK else PlayerColor.BLACK  

    @staticmethod
    def from_char(c):
        """ Create a PlayerColor from a character representation, B for black and R for red."""
        match (c.upper()):
            case "B":
                return PlayerColor.BLACK
            case "R":
                return PlayerColor.RED
            case _:
                return None

    @staticmethod
    def to_player_color(c):
        if isinstance(c, PlayerColor):
            return c
        if isinstance(c, str):
            try:
                return PlayerColor[c.upper()]
            except Exception:
                try:
                    return PlayerColor(c)
                except Exception:
                    return None
        return None

    @property
    def as_bool(self):
        """ Boolean representation of a color, False for black and True for red."""
        return self.value == PlayerColor.RED.value

    @staticmethod
    def from_bool(is_red:bool):
        return PlayerColor.RED if is_red else PlayerColor.BLACK
