import unittest

from src.evaluation.central_ordering import CentralOrdering


class TestCentralOrdering(unittest.TestCase):
    def setUp(self):
        self.ordering = CentralOrdering(5)

    def test_create_without_parameters(self):
        with self.assertRaises(TypeError):
            ordering = CentralOrdering()

    def test_create_ordering(self):
        self.assertListEqual(
            [(2, 2), (1, 2), (2, 1), (2, 3), (3, 2), (1, 1), (1, 3), (3, 1), (3, 3), (0, 2), (2, 0), (2, 4), (4, 2),
             (0, 1), (0, 3), (1, 0), (1, 4), (3, 0), (3, 4), (4, 1), (4, 3)], self.ordering._sort_order)

        self.assertEqual("Central Ordering", self.ordering.name)

    def test_sort(self):
        free = [(0,0), (4,3), (2,3),(2,2)]

        self.assertListEqual([(2,2),(2,3),(4,3)],self.ordering.sort(free))


if __name__ == '__main__':
    unittest.main()
