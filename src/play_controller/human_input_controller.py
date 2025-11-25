from abc import ABC
from typing import Optional, Tuple
from src.player.human_player import HumanPlayer
from src.player.player_color import PlayerColor
from src.ui import UI


class HumanInputController(ABC):
    """
    Abstract interface for components that provide human input handling.

    Expected responsibilities:
      - Query a human player for a move (blocking or via UI callback)
      - Optionally be able to bind to a UI instance
    """
    def __init__(self):
        self.current_player = None

    def set_game_over(self, ui: UI, next_player: PlayerColor) -> None:
        """
        Notify that the game is over and which player has won.
        """
        if next_player == PlayerColor.RED:
            ui.game_over("Player Red wins!")
        elif next_player == PlayerColor.BLACK:
            ui.game_over("Player Black wins!")
        else:
            ui.game_over("No winner!")

    def prompt_human_move(self, ui: UI, player: HumanPlayer) :
        """
        Ask the human (represented by `player`) for the next move.

        Return a tuple: (action, position)
          - action: "place", "remove", "pass", "exit", ...
          - position: (x, y) for actions that need coordinates, otherwise None
        """
        self.current_player = player
        ui.prompt_human_move()
        return self.current_player.get_move()
        
    def save_remove_link(self, link: Tuple[Tuple[int, int], Tuple[int, int]]) -> bool:
        """
        Save a link removal action for the human player.

        Return True if the action was successfully saved, False otherwise.
        """
        ok = self.current_player.save_remove_link(link)
        print(f"Controller: human player {self.current_player._color} remove link {link} -> {ok}")
        return ok

    def save_add_link(self, link: Tuple[Tuple[int, int], Tuple[int, int]]) -> bool:
        """
        Save a link addition action for the human player.

        Return True if the action was successfully saved, False otherwise.
        """
        ok = self.current_player.save_add_link(link)
        print(f"Controller: human player {self.current_player._color} add link {link} -> {ok}")
        return ok
    
    def save_set_peg(self, position: Tuple[int, int]) -> bool:
        """
        Save a peg placement action for the human player.

        Return True if the action was successfully saved, False otherwise.
        """
        ok = self.current_player.save_set_peg(position)
        print(f"Controller: human player {self.current_player._color} set peg {position} -> {ok}")
        return ok
    
    def move_done(self) -> None:
        """
        Notify that the human player has completed their move.

        This may trigger internal state updates or UI refreshes.
        """
    