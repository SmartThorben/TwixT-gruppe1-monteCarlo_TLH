from .central_distance_eval_color_biased_cs import CentralDistanceEvalColorBiased
from .connectivity_ordering import ConnectivityOrdering
from .random_ordering import RandomOrdering
from .ring_ordering import RingOrdering
from .abstract_ordering import Ordering
from .central_ordering import CentralOrdering
from .last_move_proximity_ordering import LastMoveProximityOrdering
from .no_ordering import NoOrdering
from .ordering_strategy import OrderingStrategy


class OrderingFactory:

    @staticmethod
    def create(ordering_strategy_param: str,size:int = 0) -> Ordering:
        try:
            ordering_strategy = OrderingStrategy(ordering_strategy_param)
        except ValueError:
            ordering_strategy = OrderingStrategy.NO_ORDERING

        match ordering_strategy:
            case OrderingStrategy.NO_ORDERING:
                return NoOrdering()
            case OrderingStrategy.CENTRAL:
                return CentralOrdering(size)
            case OrderingStrategy.RANDOM:
                return RandomOrdering()
            case OrderingStrategy.LAST_MOVE_PROXIMITY:
                return LastMoveProximityOrdering(size)
            case OrderingStrategy.RING:
                return RingOrdering(size)
            case OrderingStrategy.CONNECTIVITY:
                return ConnectivityOrdering()
            case _:
                raise Exception(f"Unknown ordering strategy {ordering_strategy}")