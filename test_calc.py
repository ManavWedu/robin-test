import unittest
from calc import add, subtract, multiply

class TestAdd(unittest.TestCase):
    def test_add_zero(self):
        self.assertEqual(add(2, 0), 2)

class TestSubtract(unittest.TestCase):
    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)

class TestMultiply(unittest.TestCase):
    def test_multiply(self):
        self.assertEqual(multiply(4, 3), 12)
