from abc import abstractmethod, ABC

from ..player.player_color import PlayerColor


class TwixtGameState(ABC):
    """
    Interface for checking the position on the Twixt board concerning the game state
    """

    @abstractmethod
    def check_won(self, color: PlayerColor) -> bool:
        """
        checks if the player of the given color has won the game
        """
        pass

    @abstractmethod
    def move_possible(self, color: PlayerColor) -> bool:
        """
        checks if the player of the given color can set another peg. It returns true
        if possible, false otherwise.It does not check if the game can still be won.
        """
        pass
