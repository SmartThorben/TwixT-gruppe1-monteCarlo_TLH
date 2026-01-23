from enum import Enum


class EvaluationStrategy(Enum):
    """Enum for different evaluation strategies used in the minimax algorithm."""
    NO_EVALUATION = "no evaluation"
    DUMMY = "dummy"
    CENTRAL_DISTANCE = "central distance"
    SHORTEST_PATH = "shortest path"
    SHORTEST_REST = "shortest rest"
    EGG = "central distance color biased"
    DIJKSTRA = "dijkstra"
    
    @property
    def as_str(self) -> str:
        return self.value
    
    def __str__(self) -> str:
        """Return the string representation for serialization."""
        return self.value
