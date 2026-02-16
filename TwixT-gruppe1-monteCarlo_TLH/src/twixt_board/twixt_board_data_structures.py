from typing import TypeAlias

from ..player.player_color import PlayerColor

position: TypeAlias = tuple[int, int]
link: TypeAlias = frozenset[position]
position_set: TypeAlias = set[position]
link_set: TypeAlias = set[link]
nets: TypeAlias = dict[PlayerColor, dict[position, dict[position, int]]]
peg_sets: TypeAlias = dict[PlayerColor, position_set]
link_sets: TypeAlias = dict[PlayerColor, link_set]
