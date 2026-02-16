import math
import random
from typing import Optional

from .abstract_AI_player import AIPlayer
from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType


class MCTSNode:
    def __init__(self, parent: Optional['MCTSNode'] = None, move: Optional[tuple[int, int]] = None,
                 player_just_moved: Optional[PlayerColor] = None):
        self.parent = parent
        self.move = move
        self.player_just_moved: Optional[PlayerColor] = player_just_moved
        self.children: list[MCTSNode] = []
        self.untried_moves: Optional[list[tuple[int, int]]] = None
        self.visits: int = 0
        self.wins: float = 0.0

    def ucb1(self, total_simulations: int, c: float) -> float:
        if self.visits == 0:
            return float('inf')
        return (self.wins / self.visits) + c * math.sqrt(math.log(total_simulations) / self.visits)


class MCTSPlayer(AIPlayer):
    """
    Monte Carlo Tree Search player.

    Default selection policy: UCB1 (Upper Confidence Bound).
    Default rollout policy: uniform random moves.
    Parameters (in `params`):
      - iterations: number of MCTS iterations (default 500)
      - exploration_constant: UCB constant (default sqrt(2))
    """

    def __init__(self, color: PlayerColor, board, params: dict = None):
        params = params.copy() if params else {}
        self._iterations = int(params.get("iterations", 500))
        self._c = float(params.get("exploration_constant", math.sqrt(2)))
        params["algorithm"] = "mcts"
        params["iterations"] = self._iterations
        params["exploration_constant"] = self._c

        super().__init__(color, PlayerType.AIRULE, board, params=params)

        self._last_move = None

    def get_move(self) -> Move:
        # quick immediate win check
        possible_pegs = list(self._get_ordered_free_pegs(self.color))
        if not possible_pegs:
            raise RuntimeError("No valid moves available")

        for peg in possible_pegs:
            final_links = self._finalize_move_on_testboard(peg, self.color)
            if self._twixt_test_board.check_won(self.color):
                # immediate winning move
                return Move(self._color.as_char, peg,
                            links_to_add=[Player._position_tupel_to_tupel(link) for link in final_links])
            self._revert_move_on_testboard(final_links, peg, self.color)

        root = MCTSNode(parent=None, move=None, player_just_moved=self.color.other_player)

        for _ in range(self._iterations):
            node = root
            path_nodes: list[MCTSNode] = []

            # selection: descend until a node with untried moves or a leaf
            while True:
                if node.untried_moves is None and node.children:
                    # choose child with highest UCB1
                    node = max(node.children, key=lambda n: n.ucb1(root.visits if root.visits>0 else 1, self._c))
                    path_nodes.append(node)
                else:
                    break

            # apply moves along path to sync board
            applied_stack: list[tuple[list[tuple[tuple[int,int],tuple[int,int]]], tuple[int,int], PlayerColor]] = []
            for n in path_nodes:
                links = self._test_move_on_testboard(n.move, n.player_just_moved)
                applied_stack.append((links, n.move, n.player_just_moved))

            # determine player to move at this node
            player_to_move = node.player_just_moved.other_player if node.player_just_moved else self.color

            # initialize untried moves for this node from current board state
            if node.untried_moves is None:
                node.untried_moves = list(self._twixt_test_board.empty_holes[player_to_move])

            # expansion
            if node.untried_moves:
                m = node.untried_moves.pop()
                links = self._test_move_on_testboard(m, player_to_move)
                child = MCTSNode(parent=node, move=m, player_just_moved=player_to_move)
                node.children.append(child)
                node = child
                applied_stack.append((links, m, player_to_move))

            # simulation (rollout) from current board state
            current_player = node.player_just_moved.other_player if node.player_just_moved else self.color
            rollout_applied: list[tuple[list[tuple[tuple[int,int],tuple[int,int]]], tuple[int,int], PlayerColor]] = []
            while True:
                if self._twixt_test_board.check_won(self.color) or self._twixt_test_board.check_won(self.color.other_player):
                    break
                possible = list(self._twixt_test_board.empty_holes[current_player])
                if not possible:
                    break
                mv = random.choice(possible)
                links = self._test_move_on_testboard(mv, current_player)
                rollout_applied.append((links, mv, current_player))
                current_player = current_player.other_player

            # determine result from perspective of self.color
            if self._twixt_test_board.check_won(self.color):
                result = 1.0
            elif self._twixt_test_board.check_won(self.color.other_player):
                result = 0.0
            else:
                result = 0.5

            # backpropagate
            back_node = node
            while back_node is not None:
                back_node.visits += 1
                back_node.wins += result
                back_node = back_node.parent

            # revert rollout moves
            for links, peg, color in reversed(rollout_applied):
                self._revert_move_on_testboard(links, peg, color)

            # revert applied path and expansion moves
            for links, peg, color in reversed(applied_stack):
                self._revert_move_on_testboard(links, peg, color)

        # choose the child of root with highest visits
        if not root.children:
            # fall back to a random legal move
            chosen = random.choice(possible_pegs)
        else:
            best_child = max(root.children, key=lambda c: c.visits)
            chosen = best_child.move

        self._last_move = chosen
        final_links = self._finalize_move_on_testboard(chosen, self.color)
        return Move(self._color.as_char, chosen,
                    links_to_add=[Player._position_tupel_to_tupel(link) for link in final_links])
