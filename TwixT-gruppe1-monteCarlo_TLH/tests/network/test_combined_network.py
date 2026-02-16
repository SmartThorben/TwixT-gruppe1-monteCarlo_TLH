import unittest
from copy import deepcopy
from src.network.combined_network import CombinedNetwork
from src.player.player_color import PlayerColor


class TestNetwork(unittest.TestCase):
    def setUp(self):
        # board size has to be at last 4
        board_size = 5
        self.assertLess(4, board_size)
        self.network = CombinedNetwork(board_size)

    def test_empty(self):
        board_size = 4
        network = CombinedNetwork(board_size)

        self.assertEqual(board_size, network.size)
        # copy of empty net
        self.assertDictEqual(network.networks, network._empty_nets)

        # sources
        self.assertSetEqual(network.sources[PlayerColor.RED], {(1, 0), (2, 0)})
        self.assertSetEqual(network.sources[PlayerColor.BLACK], {(0, 1), (0, 2)})

        # targets
        self.assertSetEqual(network.targets[PlayerColor.RED], {(1, 3), (2, 3)})
        self.assertSetEqual(network.targets[PlayerColor.BLACK], {(3, 1), (3, 2)})

        # network
        self.assertEqual(1, network.networks[PlayerColor.RED][(1, 0)][(2, 2)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(2, 0)][(1, 2)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(1, 1)][(2, 3)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(2, 1)][(1, 3)])

        self.assertEqual(1, network.networks[PlayerColor.RED][(2, 2)][(1, 0)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(1, 2)][(2, 0)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(2, 3)][(1, 1)])
        self.assertEqual(1, network.networks[PlayerColor.RED][(1, 3)][(2, 1)])

        self.assertEqual(1, network.networks[PlayerColor.BLACK][(0, 1)][(2, 2)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(0, 2)][(2, 1)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(1, 1)][(3, 2)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(1, 2)][(3, 1)])

        self.assertEqual(1, network.networks[PlayerColor.BLACK][(2, 2)][(0, 1)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(2, 1)][(0, 2)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(3, 2)][(1, 1)])
        self.assertEqual(1, network.networks[PlayerColor.BLACK][(3, 1)][(1, 2)])

        self.assertIsNone(network.networks[PlayerColor.BLACK].get((0, 0), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((1, 0), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((2, 0), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((3, 0), None))

        self.assertIsNone(network.networks[PlayerColor.RED].get((0, 0), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((0, 1), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((0, 2), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((0, 3), None))

        self.assertIsNone(network.networks[PlayerColor.BLACK].get((0, 3), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((1, 3), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((2, 3), None))
        self.assertIsNone(network.networks[PlayerColor.BLACK].get((3, 3), None))

        self.assertIsNone(network.networks[PlayerColor.RED].get((3, 0), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((3, 1), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((3, 2), None))
        self.assertIsNone(network.networks[PlayerColor.RED].get((3, 3), None))

        self.assertSetEqual(set(), network.set_pegs[PlayerColor.RED])
        self.assertSetEqual(set(), network.set_pegs[PlayerColor.BLACK])

        empty_red = {(x, y) for x in range(1, board_size - 1) for y in range(board_size)}
        empty_black = {(x, y) for x in range(board_size) for y in range(1, board_size - 1)}

        self.assertSetEqual(network.empty_holes[PlayerColor.RED], empty_red)
        self.assertSetEqual(network.empty_holes[PlayerColor.BLACK], empty_black)

    def test_set_peg(self):
        x = 1
        y = 1
        for color in PlayerColor:
            neighbors = self.network.networks[color.other_player][(x, y)]
            self.assertIn((x, y), self.network._empty_holes[color])
            self.assertTrue(self.network.set_peg((x, y), color), f"color {color} set peg failed")

            self.assertIsNone(self.network.networks[color.other_player].get((x, y), None),
                              f"color {color} peg still in other net {x},{y}")
            for neighbor in neighbors:
                self.assertIsNone(self.network.networks[color.other_player][neighbor].get((x, y), None),
                                  f"color {color} peg still in other net for {neighbor}")

            self.assertIn((x, y), self.network._set_pegs[color])
            self.assertNotIn((x, y), self.network._empty_holes[color])
            self.assertNotIn((x, y), self.network._empty_holes[color.other_player])

            x = x + 1
            y = y + 1

    def test_set_peg_twice_same_color(self):
        # set twice does not harm
        self.assertTrue(self.network.set_peg((1, 1), PlayerColor.RED))
        net = deepcopy(self.network.networks)
        self.assertFalse(self.network.set_peg((1, 1), PlayerColor.RED))
        self.assertDictEqual(self.network.networks, net)
        self.assertIn((1, 1), self.network._set_pegs[PlayerColor.RED])
        self.assertNotIn((1, 1), self.network._empty_holes[PlayerColor.RED])
        self.assertNotIn((1, 1), self.network._empty_holes[PlayerColor.BLACK])

    def test_set_peg_twice_different_color(self):
        self.assertTrue(self.network.set_peg((1, 1), PlayerColor.RED))
        net = deepcopy(self.network.networks)
        self.assertFalse(self.network.set_peg((1, 1), PlayerColor.BLACK))
        self.assertDictEqual(self.network.networks, net)

        self.assertNotIn((1, 1), self.network._empty_holes[PlayerColor.RED])
        self.assertNotIn((1, 1), self.network._empty_holes[PlayerColor.BLACK])

    def test_remove_peg(self):
        self.assertTrue(self.network.set_peg((0, 1), PlayerColor.BLACK))
        set_pegs = deepcopy(self.network._set_pegs)
        empty_holes = deepcopy(self.network._empty_holes)
        self.assertTrue(self.network.set_peg((1, 1), PlayerColor.RED))
        self.assertTrue(self.network.remove_peg((1, 1), PlayerColor.RED))
        # initial state again
        self.assertDictEqual(self.network.networks, self.network._empty_nets)
        self.assertDictEqual(set_pegs, self.network._set_pegs)
        self.assertDictEqual(empty_holes, self.network._empty_holes)

    def test_remove_missing_peg(self):
        self.assertTrue(self.network.set_peg((2, 3), PlayerColor.RED))
        net = deepcopy(self.network.networks)
        set_pegs = deepcopy(self.network._set_pegs)
        empty_holes = deepcopy(self.network._empty_holes)

        self.assertFalse(self.network.remove_peg((1, 1), PlayerColor.RED))
        self.assertDictEqual(self.network.networks, net)
        self.assertDictEqual(set_pegs, self.network._set_pegs)
        self.assertDictEqual(empty_holes, self.network._empty_holes)

    def test_add_correct_link(self):
        self.assertTrue(self.network.set_peg((1, 1), PlayerColor.RED))
        self.assertTrue(self.network.set_peg((2, 3), PlayerColor.RED))
        self.assertTrue(self.network.add_link((1, 1), (2, 3), PlayerColor.RED))

    def test_remove_correct_link_empty_net(self):
        peg1 = (1, 1)
        peg2 = (2, 3)
        pegs ={peg1,peg2}
        for peg in pegs:
            self.assertTrue(self.network.set_peg(peg, PlayerColor.RED))
        self.assertTrue(self.network.add_link(peg1, peg2, PlayerColor.RED))

        self.assertTrue(self.network.remove_link(peg1, peg2, PlayerColor.RED))
        for peg in pegs:
            self.assertTrue(self.network.remove_peg(peg, PlayerColor.RED))

        # check network is as before
        for color in PlayerColor:
            for peg in pegs:
                self.assertNotIn(peg, self.network._set_pegs[color], f"color is {color}, peg {peg}")
                if not (peg in self.network._sources[color] or peg in self.network._targets[color]) :
                    self.assertIn(peg1, self.network._empty_holes[color], f"color is {color}, , peg {peg}")

        self.assertDictEqual(self.network.networks, self.network._empty_nets, f"empty:\n {self.network._empty_nets}\n net:\n{self.network.networks}")

    def test_remove_correct_link_crossing_links_for_links_to_restore(self):
        # add a link that will cross a crossing link for the test link
        c_pegs = [(2, 2), (3, 4)]
        for peg in c_pegs:
            self.assertTrue(self.network.set_peg(peg, PlayerColor.RED))
        self.assertTrue(self.network.add_link(c_pegs[0], c_pegs[1], PlayerColor.RED))

        net = deepcopy(self.network.networks)

        peg1 = (1, 1)
        peg2 = (2, 3)
        pegs = {peg1, peg2}
        for peg in pegs:
            self.assertTrue(self.network.set_peg(peg, PlayerColor.RED))
        self.assertTrue(self.network.add_link(peg1, peg2, PlayerColor.RED))
        self.assertIsNone(self.network.networks[PlayerColor.BLACK][(3,1)].get((2,3),None))
        self.assertTrue(self.network.remove_link(peg1, peg2, PlayerColor.RED))
        self.assertIsNone(self.network.networks[PlayerColor.BLACK][(3, 1)].get((2, 3), None))

        for peg in pegs:
            self.assertTrue(self.network.remove_peg(peg, PlayerColor.RED))

        # check network is as before
        for color in PlayerColor:
            for peg in pegs:
                self.assertNotIn(peg, self.network._set_pegs[color], f"color is {color}, peg {peg}")
                if not (peg in self.network._sources[color] or peg in self.network._targets[color]):
                    self.assertIn(peg1, self.network._empty_holes[color], f"color is {color}, , peg {peg}")


        self.assertDictEqual(self.network.networks, net,f"\nbefore:\n{net}\n after:\n{self.network.networks}")


if __name__ == '__main__':
    unittest.main()
