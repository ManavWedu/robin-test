import unittest
from calc import add

class TestAdd(unittest.TestCase):
    def test_add_zero(self):
        self.assertEqual(add(2, 0), 2)
