from copy import deepcopy

from .abstract_network import Network
from .network_utils import NetworkUtils
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_basic_board import TwixtBasicBoard
from ..twixt_board.twixt_board_data_structures import peg_sets, nets, position, link_sets
from ..twixt_board.twixt_board_type import TwixtBoardType


class CombinedNetwork(TwixtBasicBoard,Network):
    """
    Combined link network (see Moesker 2009): Network of existing and possible links for both players
    Stored as a dictionary _networks keyed by:
     - color
     - the pegs (possible) positions (row, column), that have  an adjacency list (dictionary) of
     - possible link partners positions with weights. A partners weight expresses the link status as possible but not
        set link or possible only. Impossible links are removed from the network.
         Example: {PlayerColor.RED:{(1,2):{(2,4): Network.POSSIBLE,(3,3):Network.LINKED,....},
                                   (2,2):{(1,4): Network.POSSIBLE, ....}.....}
                   PlayerColor.BLACK:{s. o.}}

    Source and target are not explicitly modeled in the net itself , but it is assumed that they are connected from
    the beginning with links to the border pegs positions of each player, that are stored as set in sources and targets
    respectively, depending on color.

    Exposes:
    - Network data: networks, sources and targets and named link weights (POSSIBLE, LINKED for network algorithms
    - methods to set and remove pegs and links
    - lists of set and possible pegs and links
    """

    @property
    def board_type(self) -> TwixtBoardType:
        return TwixtBoardType.NETWORK

    def __init__(self, board_size: int):
        # store board size
        self._size: int = board_size

        # source peg positions
        self._sources: peg_sets = self._init_sources(board_size)

        # target peg positions
        self._targets: peg_sets = self._init_targets(board_size)

        # store set pegs/empty allowed and set links for quick checks
        self._set_pegs: peg_sets = self._init_set_pegs()
        self._links:link_sets = self._init_links()
        self._empty_holes: peg_sets = self.init_empty_holes(board_size)

        # data structure for link network
        self._networks: nets = self._init_networks()

        # empty network of allowed links and pegs (needed as reference for quick restoration if a peg or link is removed
        self._empty_nets: nets = deepcopy(self._networks)
        self._allowed_holes: peg_sets = deepcopy(self._empty_holes)

    @property
    def networks(self) -> nets:
        return self._networks

    @property
    def sources(self) -> peg_sets:
        return self._sources

    @property
    def targets(self) -> peg_sets:
        return self._targets

    @property
    def size(self) -> int:
        return self._size

    @property
    def set_pegs(self) -> peg_sets:
        return self._set_pegs

    @property
    def links(self) -> link_sets:
        return self._links

    @property
    def empty_holes(self) -> peg_sets:
        return self._empty_holes

    def set_peg(self, peg: position, color: PlayerColor) -> bool:
        """
        store peg and remove peg from other colors network including adjacency list and in adjacency lists of all
        before possible link partners
        """
        other_color = color.other_player

        # check peg is not set and position allowed
        if peg not in self._empty_holes[color]:
            return False

        # remove peg from other network and get its neighbors there
        neighbors = self._networks[other_color].pop(peg, {})

        # go through neighbors and remove peg as link partner.
        for neighbor in neighbors:
            self._networks[other_color][neighbor].pop(peg, None)

        # add peg to list of set pegs and remove from list of empty holes
        self._set_pegs[color].add(peg)

        # has to exist here
        self._empty_holes[color].remove(peg)
        # may not exist in other
        self._empty_holes[other_color].discard(peg)

        return True

    def remove_peg(self, peg: position, color: PlayerColor) -> bool:
        """
        add peg back to other colors network including adjacency lists, remove from set pegs and add to empty holes
        """
        other_color = color.other_player

        # peg is set for this color
        if peg not in self._set_pegs[color]:
            return False


        # go through initial adjacency list and find out which partner pegs are still available
        partners = self._empty_nets[other_color].get(peg, None)
        if partners:
            possible_partners = (self._empty_holes[other_color] | self._set_pegs[other_color]) & partners.keys()
            current_neighbors = dict()
            for partner in possible_partners:
                # add peg back as possibility if free or in other color
                if self._has_no_crossing_links(partner, peg):
                    self._networks[other_color][partner][peg] = Network.POSSIBLE
                    current_neighbors[partner] = Network.POSSIBLE
            self._networks[other_color][peg] = current_neighbors

        # adjust peg lists
        self._set_pegs[color].remove(peg)
        self._empty_holes[color].add(peg)
        if peg in self._allowed_holes[other_color]:
            self._empty_holes[other_color].add(peg)
        return True

    def add_link(self, peg1: position, peg2: position, color: PlayerColor) -> bool:
        """
        checks if a link (peg1, peg2) can be set and if yes sets it, and removes the possibility to set the crossing
        links from the networks. If successful returns true else false
        """
        # both pegs exist
        set_pegs = self._set_pegs[color]
        if not (peg1 in set_pegs and peg2 in set_pegs):
            return False

        # link does not exist
        if self._link_exists(peg1, peg2):
            return False

        # they have linkable distance
        if not NetworkUtils.have_knights_distance(peg1, peg2):
            return False

        # check if a crossing link is set and remove them as possibility from the network if true
        if self._removed_crossing_links(peg1, peg2):
            # finally set link in network for color
            self._networks[color][peg1][peg2] = Network.LINKED
            self._networks[color][peg2][peg1] = Network.LINKED
            self._links[color].add(frozenset((peg1,peg2)))
            return True
        else:
            return False

    def remove_link(self, peg1: position, peg2: position, color: PlayerColor):
        """
        check if link is existing and remove it from the network also restoring all possible crossing links i.e. those
        that fit in peg colors or other now existing them crossing links
        """
        # check if link exists
        if not self._link_exists_in_color(peg1, peg2, color):
            return False
        # unset link
        self._networks[color][peg1][peg2] = Network.POSSIBLE
        self._networks[color][peg2][peg1] = Network.POSSIBLE
        self._links[color].remove(frozenset((peg1, peg2)))

        # reenable to set links that would have crossed this link
        self._restore_crossing_links(peg1, peg2)

        return True

    @staticmethod
    def _init_sources(size) -> peg_sets:
        """ initialize sources of the network"""

        sources = dict()
        sources[PlayerColor.RED] = {(x, 0) for x in range(1, size - 1)}
        sources[PlayerColor.BLACK] = {(0, y) for y in range(1, size - 1)}
        return sources

    @staticmethod
    def _init_targets(size) -> peg_sets:
        targets = dict()
        targets[PlayerColor.RED] = {(x, size - 1) for x in range(1, size - 1)}
        targets[PlayerColor.BLACK] = {(size - 1, y) for y in range(1, size - 1)}
        return targets

    def _init_networks(self) -> nets:
        networks = dict()

        # add all allowed peg positions with an adjacent allowed link partners positions as possible links
        for color in PlayerColor:
            networks[color] = dict()
            for peg in self._empty_holes[color]:
                # Adjacency list contains all allowed pegs, currently all empty ones in knights distance
                networks[color][peg] = {peg: Network.POSSIBLE for peg in
                                        NetworkUtils.knights_distance_pegs(peg) & self._empty_holes[color]}
        return networks

    @staticmethod
    def _init_set_pegs() -> peg_sets:
        """initially no set pegs"""

        # in the beginning no pegs are set
        set_pegs = dict()
        set_pegs[PlayerColor.RED] = set()
        set_pegs[PlayerColor.BLACK] = set()

        return set_pegs

    @staticmethod
    def init_empty_holes(size) -> peg_sets:
        """ initially all holes are free"""

        empty_holes = dict()

        empty_holes[PlayerColor.RED] = set()
        for x in range(1, size - 1):
            for y in range(size):
                empty_holes[PlayerColor.RED].add((x, y))

        empty_holes[PlayerColor.BLACK] = set()
        for x in range(size):
            for y in range(1, size - 1):
                empty_holes[PlayerColor.BLACK].add((x, y))

        return empty_holes


    def _init_links(self) -> link_sets:
        """ initially links"""
        links = dict()
        links[PlayerColor.RED] = set()
        links[PlayerColor.BLACK] = set()
        self._links = links
        return self._links

    def _link_exists(self, peg1: position, peg2: position)-> bool:
        """ tests if a link in any color exits between these two pegs  """
        link = frozenset((peg1, peg2))
        return link in (self._links[PlayerColor.RED] | self._links[PlayerColor.BLACK])

    def _removed_crossing_links(self, peg1: position, peg2: position) -> bool:
        """ gets all potentially crossing links, and removes them from the network if none of them is set """
        try:
            crossing_links = NetworkUtils.crossing_links(peg1, peg2)
        except ValueError:
            raise ValueError(f"({peg1},{peg2}) is not a valid link")

        # if crossing links exists then setting of the link is forbidden no further action
        existing_crossing_links = crossing_links & (self._links[PlayerColor.RED] | self._links[PlayerColor.BLACK])
        if existing_crossing_links:
            return False
        # all fine, link can be added,  remove link possibilities for all potentially crossing links. As it is not
        # checked that the pegs/holes really exist (expensive), use fitting defaults
        for col in PlayerColor:
            for cross_peg1, cross_peg2 in crossing_links:
                self._networks[col].get(cross_peg1, {}).pop(cross_peg2, None)
                self._networks[col].get(cross_peg2, {}).pop(cross_peg1, None)

        return True

    def _restore_crossing_links(self, peg1: tuple[int, int], peg2: tuple[int, int]):
        # get potential this link crossing links and add them back if possible

        crossing_links = NetworkUtils.crossing_links(peg1, peg2)
        for col in PlayerColor:

            # add only back possible links
            allowed_pegs = self._empty_holes[col] | self._set_pegs[col]

            for cross_peg1, cross_peg2 in crossing_links:
                if cross_peg1 in allowed_pegs and cross_peg2 in allowed_pegs:
                    # check if a crossing link is set
                    if self._has_no_crossing_links(cross_peg1, cross_peg2):
                        # if ok, add them back
                        self._networks[col].setdefault(cross_peg1, {})[cross_peg2] = Network.POSSIBLE
                        self._networks[col].setdefault(cross_peg2, {})[cross_peg1] = Network.POSSIBLE

    def _has_no_crossing_links(self, cross_peg1, cross_peg2) -> bool:
        cross_crosses = NetworkUtils.crossing_links(cross_peg1, cross_peg2)  & (self._links[PlayerColor.RED] | self._links[PlayerColor.BLACK])
        return not cross_crosses

    def _link_exists_in_color(self, peg1: position, peg2: position, color: PlayerColor) -> bool:
        return frozenset((peg1,peg2)) in self._links[color]
