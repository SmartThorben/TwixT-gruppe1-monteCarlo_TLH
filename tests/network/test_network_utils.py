import unittest

from src.network.network_utils import NetworkUtils


class TestNetworkUtils(unittest.TestCase):
    def test_crossing_links(self):
        peg1,peg2 = ((2, 2), (4, 3))
        crosses = NetworkUtils.crossing_links(peg1, peg2)
        crossing_links = [((2, 1), (3, 3)), ((3, 1), (2, 3)), ((4, 1), (3, 3)), ((3, 2), (1, 3)),
                          ((3, 2), (2, 4)), ((3, 2), (4, 4)), ((4, 2), (2, 3)), ((4, 2), (3, 4)), ((5, 2), (3, 3)), ]
        frozen=set()
        for peg1, peg2 in crossing_links:
            frozen.add(frozenset((peg1, peg2)))

        self.assertSetEqual(crosses, frozen)

    def test_knights_distance_pegs(self):
        peg = (2, 2)
        knights ={(3,4),(1,4),(3,0),(1,0),(4,3),(4,1),(0,3),(0,1)}
        partners = NetworkUtils.knights_distance_pegs(peg)
        self.assertSetEqual(knights, partners)

    def test_is_knight(self):
        peg = (2, 2)
        for knight in {(3, 4), (1, 4), (3, 0), (1, 0), (4, 3), (4, 1), (0, 3), (0, 1)}:
            self.assertTrue(NetworkUtils.have_knights_distance(peg,knight))

        self.assertFalse(NetworkUtils.have_knights_distance(peg,(1,1)))


if __name__ == '__main__':
    unittest.main()
