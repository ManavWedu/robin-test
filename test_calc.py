import unittest
from calc import add, subtract, divide

class TestAdd(unittest.TestCase):
    def test_add_zero(self):
        self.assertEqual(add(2, 0), 2)

class TestSubtract(unittest.TestCase):
    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)

class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(divide(6, 3), 2)

    def test_divide_non_integer_result(self):
        self.assertEqual(divide(7, 2), 3.5)

    def test_divide_negative(self):
        self.assertEqual(divide(-6, 3), -2)

    def test_divide_zero_numerator(self):
        self.assertEqual(divide(0, 5), 0)

    def test_divide_by_zero(self):
        for zero in (0, 0.0):
            with self.subTest(zero=zero):
                with self.assertRaises(ValueError):
                    divide(1, zero)
