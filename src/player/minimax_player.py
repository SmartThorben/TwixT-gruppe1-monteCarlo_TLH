from ..evaluation.abstract_ordering import Ordering
from .abstract_player import Player
from .abstract_AI_player import AIPlayer
from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType
from ..evaluation.abstract_evaluation_function import EvaluationFunction
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class MinimaxPlayer(AIPlayer):
    """
    Optimized minimax algorithm with alpha-beta pruning.
    
    Kombiniert aspekte des ursprünglichen MinimaxPlayer und AIRulePlayerCS:
    Hauptverbesserungen:
    1. Performance-Optimierungen
    - Alpha-Beta akkumuliert korrekt auf Root-Level - Pruning funktioniert über alle Moves hinweg
    - Win-Detection nach Moves - Prüft Gewinnsituationen direkt nach Zugausführung, nicht vorher
    - Immediate Win Detection in get_move() - Bricht sofort ab wenn ein Gewinnzug gefunden wurde
    - Separate Methoden für Max/Min - Eliminiert redundante if/else-Checks in der Hauptschleife
    2. Wartbarkeit
    - Keine hardcoded Farben - Flexibel für beide Spieler
    - Klare Trennung zwischen _test_move_on_testboard() (nur neue Links) und _finalize_move_on_testboard() (alle Links)
    - Keine Code-Duplikation - Max/Min-Logik in separaten Methoden statt dupliziertem Code
    - Bessere Dokumentation - Jede Methode erklärt ihren Zweck
    3. Korrektheit
    - Win-Check nach Zügen, nicht vor ihnen
    - no magic numbers, consistent evaluation
    """

    def __init__(self,
                 color: PlayerColor,
                 board: TwixtTestBoard,
                 eval_function: EvaluationFunction,
                 ordering: Ordering,
                 depth: int,
                 params: dict = {}):
        """
        Initialize the optimized minimax AI player.
        
        Args:
            color: The color of the player (maximizer)
            board: The test board for move simulation
            eval_function: The evaluation function to use
            ordering: Move ordering heuristic for better pruning
            depth: Maximum depth for the minimax search tree
            params: Additional parameters for statistics
        """
        params["depth"] = depth
        params["algorithm"] = "minimax_alpha_beta_optimized"
        self._use_alpha_beta = params.get("use_alpha_beta", True)
        params["use_alpha_beta"] = self._use_alpha_beta
        
        super().__init__(color, PlayerType.AIRULE, board,eval_function, ordering, params)
        self._depth = depth
        self._last_move_max: tuple[int, int] | None = None  # Track last move for maximizer
        self._last_move_min: tuple[int, int] | None = None  # Track last move for minimizer
        self._node_count = 0


    def get_move(self) -> Move:
        """
        Determines the best move using minimax with alpha-beta pruning.
        
        Returns:
            The best move found by the algorithm
        """       
        # Get ordered moves, but we don't have a last move for the first level
        possible_pegs = self._get_ordered_free_pegs(self.color, self._last_move_max)
        
        if not possible_pegs:
            raise RuntimeError("No valid moves available")
        
        best_peg = possible_pegs[0]
        best_value = -EvaluationFunction.WON_SCORE
        alpha = -EvaluationFunction.WON_SCORE
        beta = EvaluationFunction.WON_SCORE

        # Reset pruning statistics for this move
        self._node_count = 0
        
        for peg in possible_pegs:
            # Apply the move (test only incremental links)
            new_links = self._finalize_move_on_testboard(peg, self.color)
            
            # Check for immediate win
            if self._twixt_test_board.check_won(self.color):
                # Winning move found - no need to search further
                self._revert_move_on_testboard(new_links, peg, self.color)
                best_peg = peg
                break
            
            # Evaluate using minimax (opponent's turn next), pass peg as last move
            value = self._minimax(self._depth - 1, alpha, beta, self.color.other_player)
            
            # Revert move for next iteration
            self._revert_move_on_testboard(new_links, peg, self.color)
            
            # Update best move if this is better
            if value > best_value:
                best_value = value
                best_peg = peg
            
            # Update alpha for pruning
            alpha = max(alpha, best_value)
            
            # Alpha-beta cutoff (rare at root but possible with good ordering)
            if self._use_alpha_beta and beta <= alpha:
                break
        
        # Update last move for next call
        self._last_move_max = best_peg
        
        # Make final move with all possible links
        final_links = self._finalize_move_on_testboard(best_peg, self.color)

        return Move(self._color.as_char, best_peg, 
                   links_to_add=[Player._position_tupel_to_tupel(link) for link in final_links])


    def _minimax(self, depth: int, alpha: float, beta: float, current_player: PlayerColor) -> float:
        """
        Minimax algorithm with alpha-beta pruning.
        
        Args:
            depth: Remaining depth to explore
            alpha: Best value that the maximizer can guarantee
            beta: Best value that the minimizer can guarantee
            current_player: The player whose turn it is at this node        
        Returns:
            The evaluation value of the position
        """

        # Get possible moves with ordering based on last move
        # Wähle den richtigen last_move für Maximierer und Minimierer
        if self.color == current_player:
            last_move = self._last_move_max
        else:
            last_move = self._last_move_min

        # Base case: reached maximum depth - evaluate leaf node
        if depth == 0:
            return self._eval_function.eval()

        # Get possible moves with ordering based on last move
        possible_pegs = self._get_ordered_free_pegs(current_player, last_move)

        # Terminal state: board full without winner (draw)
        if not possible_pegs:
            return EvaluationFunction.DRAW_SCORE

        # Count this node
        self._node_count += 1

        # Determine if maximizing or minimizing
        is_maximizing = (self.color == current_player)

        if is_maximizing:
            return self._maximize(depth, alpha, beta, current_player, possible_pegs)
        else:
            return self._minimize(depth, alpha, beta, current_player, possible_pegs)


    def _maximize(self, depth: int, alpha: float, beta: float, 
                  current_player: PlayerColor, possible_pegs: list) -> float:
        """Maximizing player logic."""
        max_eval = -EvaluationFunction.WON_SCORE

        for peg in possible_pegs:
            self._last_move_max = peg
            # Apply move
            new_links = self._finalize_move_on_testboard(peg, current_player)
            
            # Check for terminal state (win)
            if self._twixt_test_board.check_won(current_player):
                # Current player (maximizer) won - best possible outcome
                self._revert_move_on_testboard(new_links, peg, current_player)
                return EvaluationFunction.WON_SCORE
            
            # Recursive evaluation, passing current peg as last move
            eval_value = self._minimax(depth - 1, alpha, beta, current_player.other_player)
            
            # Revert move
            self._revert_move_on_testboard(new_links, peg, current_player)
            
            # Update best value and alpha
            max_eval = max(max_eval, eval_value)
            if self._use_alpha_beta:
                alpha = max(alpha, eval_value)
                if beta <= alpha:
                    break
        return max_eval


    def _minimize(self, depth: int, alpha: float, beta: float, 
                  current_player: PlayerColor, possible_pegs: list) -> float:
        """Minimizing player logic."""
        min_eval = EvaluationFunction.WON_SCORE
        
        for peg in possible_pegs:
            self._last_move_min = peg
            # Apply move
            new_links = self._finalize_move_on_testboard(peg, current_player)
            
            # Check for terminal state (win)
            if self._twixt_test_board.check_won(current_player):
                # Current player (minimizer) won - worst possible outcome for maximizer
                self._revert_move_on_testboard(new_links, peg, current_player)
                return -EvaluationFunction.WON_SCORE
            
            # Recursive evaluation, passing current peg as last move
            eval_value = self._minimax(depth - 1, alpha, beta, current_player.other_player)
            
            # Revert move
            self._revert_move_on_testboard(new_links, peg, current_player)
            
            # Update best value and beta
            min_eval = min(min_eval, eval_value)
            if self._use_alpha_beta:
                beta = min(beta, eval_value)
                if beta <= alpha:
                    break
        return min_eval


    def _test_move_on_testboard(self, peg: tuple[int, int], color: PlayerColor) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """
        Test a move by placing peg and only adding links to existing pegs.
        Used during search to minimize operations.
        
        Returns:
            List of newly added links
        """
        if not self._twixt_test_board.set_peg(peg, color):
            raise ValueError(f"Could not set peg {peg} for color {color}"
               )
        
        new_links = []
        for old_peg in self._twixt_test_board.set_pegs[color]:
            if old_peg == peg:
                continue
            if self._twixt_test_board.add_link(old_peg, peg, color):
                new_links.append((old_peg, peg))
        
        return new_links


    def _finalize_move_on_testboard(self, peg: tuple[int, int], color: PlayerColor) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """
        Finalize a move by placing peg and adding ALL possible links between all pegs.
        Used for the actual move to be played.
        
        Returns:
            List of all newly added links
        """
        if not self._twixt_test_board.set_peg(peg, color):
            raise ValueError(
                f"Could not set peg {peg} for color {color} ")
        
        new_links = []
        pegs = self._twixt_test_board.set_pegs[color].copy()
        
        # Try all possible links between all pegs
        while pegs:
            first_peg = pegs.pop()
            for second_peg in pegs:
                if self._twixt_test_board.add_link(first_peg, second_peg, color):
                    new_links.append((first_peg, second_peg))
        
        return new_links


    def _revert_move_on_testboard(self, new_links: list[tuple[tuple[int, int], tuple[int, int]]], 
                                   peg: tuple[int, int], color: PlayerColor):
        """Remove peg and all its links to restore board state."""
        for link in new_links:
            peg1,peg2 = link
            self._twixt_test_board.remove_link(peg1, peg2, color)

        if not self._twixt_test_board.remove_peg(peg, color):
            raise ValueError(f"Could not remove peg {peg} for color {color}")


    def _get_ordered_free_pegs(self, current_player: PlayerColor, last_move: tuple[int, int] | None = None) -> list[tuple[int, int]]:
        """Get free positions ordered by heuristic for better pruning."""
        return self._ordering.sort(self._twixt_test_board.empty_holes[current_player], current_player, last_move,self._twixt_test_board)
