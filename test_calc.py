import subprocess
import sys
import unittest
from pathlib import Path

from calc import absolute, add, subtract, multiply, divide, modulo, power, average, minimum, maximum, percentage, evaluate, is_even, is_odd, is_negative


class TestIsEven(unittest.TestCase):
    def test_even_numbers(self):
        for number in (4, 0, -2, 6.0, 10**30):
            with self.subTest(number=number):
                self.assertIs(is_even(number), True)

    def test_other_numbers(self):
        for number in (3, -1, 2.5, 10**30 + 1):
            with self.subTest(number=number):
                self.assertIs(is_even(number), False)


class TestIsOdd(unittest.TestCase):
    def test_odd_numbers(self):
        for number in (3, -1, 7.0, 10**30 + 1):
            with self.subTest(number=number):
                self.assertIs(is_odd(number), True)

    def test_other_numbers(self):
        for number in (4, 0, -2, 2.5, 10**30):
            with self.subTest(number=number):
                self.assertIs(is_odd(number), False)

class TestIsNegative(unittest.TestCase):
    def test_negative_numbers(self):
        for number in (-1, -2.5, -0.001, -(10**30)):
            with self.subTest(number=number):
                self.assertIs(is_negative(number), True)

    def test_other_numbers(self):
        for number in (0, -0.0, 1, 2.5, 10**30):
            with self.subTest(number=number):
                self.assertIs(is_negative(number), False)


class TestAbsolute(unittest.TestCase):
    def test_absolute(self):
        self.assertEqual(absolute(5), 5)
        self.assertEqual(absolute(-5), 5)
        self.assertEqual(absolute(0), 0)
        self.assertEqual(absolute(-3.5), 3.5)


class TestAdd(unittest.TestCase):
    def test_add_zero(self):
        self.assertEqual(add(2, 0), 2)

    def test_add(self):
        self.assertEqual(add(2, 3), 5)

class TestMultiply(unittest.TestCase):
    def test_multiply(self):
        self.assertEqual(multiply(4, -3), -12)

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

class TestModulo(unittest.TestCase):
    def test_modulo(self):
        self.assertEqual(modulo(10, 3), 1)
        self.assertEqual(modulo(6, 3), 0)

    def test_modulo_negative(self):
        self.assertEqual(modulo(-7, 3), 2)
        self.assertEqual(modulo(7, -3), -2)
        self.assertEqual(modulo(-7, -3), -1)

    def test_modulo_float(self):
        self.assertAlmostEqual(modulo(7.5, 2.5), 0.0)
        self.assertAlmostEqual(modulo(5.5, 2.0), 1.5)

    def test_modulo_zero_dividend(self):
        self.assertEqual(modulo(0, 5), 0)

    def test_modulo_by_zero(self):
        for zero in (0, 0.0):
            with self.subTest(zero=zero):
                with self.assertRaises(ValueError):
                    modulo(1, zero)

class TestPower(unittest.TestCase):
    def test_power(self):
        self.assertEqual(power(2, 3), 8)

    def test_invalid_powers(self):
        for a, b in ((0, -1), (-8, 0.5), (9, 9 ** 9), (2.0, 10000)):
            with self.subTest(a=a, b=b):
                with self.assertRaises(ValueError):
                    power(a, b)

class TestAverage(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average([2, 3, 7]), 4.0)
        self.assertIsInstance(average([2, 3, 7]), float)
        self.assertEqual(average([1, 2]), 1.5)

    def test_average_negative(self):
        self.assertEqual(average([-4, -6]), -5.0)
        self.assertEqual(average([-2, 2]), 0.0)

    def test_average_float(self):
        self.assertAlmostEqual(average([0.1, 0.2]), 0.15)
        self.assertAlmostEqual(average([1.5, 2.5, 3.5]), 2.5)

    def test_average_one_item(self):
        self.assertEqual(average([4]), 4.0)
        self.assertIsInstance(average([4]), float)

    def test_average_empty(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            average([])

class TestMinimum(unittest.TestCase):
    def test_minimum(self):
        self.assertEqual(minimum([2, 3, 7]), 2)
        self.assertIsInstance(minimum([2, 3, 7]), int)
        self.assertEqual(minimum([1, 2]), 1)

    def test_minimum_negative(self):
        self.assertEqual(minimum([-4, -6]), -6)
        self.assertEqual(minimum([-2, 2]), -2)

    def test_minimum_float(self):
        self.assertAlmostEqual(minimum([0.1, 0.2]), 0.1)
        self.assertAlmostEqual(minimum([1.5, 2.5, 3.5]), 1.5)

    def test_minimum_one_item(self):
        self.assertEqual(minimum([4]), 4)
        self.assertIsInstance(minimum([4]), int)

    def test_minimum_empty(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            minimum([])

class TestMaximum(unittest.TestCase):
    def test_maximum(self):
        self.assertEqual(maximum([2, 7, 3]), 7)
        self.assertIsInstance(maximum([2, 7, 3]), int)

    def test_maximum_negative(self):
        self.assertEqual(maximum([-4, -6]), -4)
        self.assertEqual(maximum([-2, 2]), 2)

    def test_maximum_float(self):
        self.assertAlmostEqual(maximum([0.1, 0.2]), 0.2)
        self.assertAlmostEqual(maximum([1.5, 3.5, 2.5]), 3.5)

    def test_maximum_one_item(self):
        self.assertEqual(maximum([4]), 4)

    def test_maximum_empty(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            maximum([])

class TestPercentage(unittest.TestCase):
    def test_percentage(self):
        self.assertEqual(percentage(1, 4), 25)
        self.assertEqual(percentage(5, 5), 100)
        self.assertEqual(percentage(0, 5), 0)
        self.assertIsInstance(percentage(1, 4), float)

    def test_percentage_negative(self):
        self.assertEqual(percentage(-25, 100), -25)
        self.assertEqual(percentage(25, -100), -25)
        self.assertEqual(percentage(-1, -4), 25)

    def test_percentage_float(self):
        self.assertAlmostEqual(percentage(1, 3), 100 / 3)
        self.assertAlmostEqual(percentage(0.5, 2.5), 20)

    def test_percentage_zero_total(self):
        for zero in (0, 0.0):
            with self.subTest(zero=zero):
                with self.assertRaisesRegex(ValueError, "zero"):
                    percentage(1, zero)

class TestEvaluate(unittest.TestCase):
    def test_valid_expressions(self):
        cases = {
            "2 + 3 * (4 - 1)": 11,
            "-(2.5 + 1) / 7": -0.5,
            "2 * 3 + 4": 10,
            "10 - 4 - 3": 3,
            "8 / 4 / 2": 1.0,
            "((1 + 2) * (3 + 4))": 21,
            "-3 + +5": 2,
            "--2": 2,
            "2 * -3": -6,
            ".5 + 5.": 5.5,
            "  7  ": 7,
            "2 ^ 3": 8,
            "4 + 2 ^ 2 * 3": 16,
            "2 * 3 ^ 2": 18,
            "8 / 2 ^ 2": 2.0,
            "2 ^ 3 ^ 2": 512,
            "(2 ^ 3) ^ 2": 64,
            "-2 ^ 2": -4,
            "(-2) ^ 2": 4,
            "2 ^ -2": 0.25,
            "2 ^ -1 ^ 2": 0.5,
            "4 ^ 0.5": 2.0,
            "0 ^ 0": 1,
            "1 ^ 9999999999": 1,
            "(-1) ^ 9999999999": -1,
        }
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                self.assertEqual(evaluate(expression), expected)

    def test_result_type(self):
        self.assertIsInstance(evaluate("2 + 3"), int)
        self.assertIsInstance(evaluate("6 / 3"), float)

    def test_long_flat_expression(self):
        self.assertEqual(evaluate("+".join(["1"] * 10000)), 10000)

    def test_invalid_expressions(self):
        cases = [
            "", "   ", "2 +", "* 2", "(2 + 3", "2 + 3)", "()", "1 2",
            "1.2.3", ".", "2(3)", "2 ** 3", "7 // 2", "5 % 2", "1e5",
            "abc", "__import__('os')", "1 / 0", "1 / (2 - 2)",
            "(" * 1000 + "1" + ")" * 1000,
            "-" * 1000 + "1",
            "9" * 400 + ".0",
            "9" * 400 + " / 1",
            "9" * 5000,
            "2 ^", "^ 2", "2 ^ ^ 3",
            "0 ^ -1",
            "(-8) ^ 0.5",
            "9 ^ 9 ^ 9",
            "2.0 ^ 10000",
            "^".join(["1"] * 1000),
        ]
        for expression in cases:
            with self.subTest(expression=expression[:30]):
                with self.assertRaises(ValueError):
                    evaluate(expression)

    def test_friendly_errors(self):
        cases = {
            "": "the expression is empty. Try something like 2 + 3.",
            "   ": "the expression is empty. Try something like 2 + 3.",
            "2 +": "the expression is incomplete. Finish it with a number or a parenthesis.",
            "2 ** 3": "** is not supported. Use ^ for a power, as in 2 ^ 3.",
            "2**3": "** is not supported. Use ^ for a power, as in 2 ^ 3.",
            "7 // 2": "// is not supported. Use / for division.",
            "5 % 2": "% is not supported.",
            "abc": "the name 'abc' is not supported. Use numbers and + - * / ^ and parentheses.",
            "1e5": "scientific notation is not supported. Write the number out in digits.",
            "()": "the parentheses are empty.",
            "(2 + 3": "a closing parenthesis is missing.",
            "2 + 3)": "there is an extra closing parenthesis.",
            "1 2": (
                "a number or parenthesis showed up where an operator was needed. "
                "Write the operator, as in 2 * (3)."
            ),
            "2(3)": (
                "a number or parenthesis showed up where an operator was needed. "
                "Write the operator, as in 2 * (3)."
            ),
            "1.2.3": "1.2.3 is not a single number.",
            "0 ^ -1": "cannot raise zero to a negative power.",
            "(-8) ^ 0.5": (
                "that result is not a real number. "
                "A negative number cannot take a fractional power."
            ),
            "9 ^ 9 ^ 9": "that number is too big to calculate.",
            "(" * 1000 + "1" + ")" * 1000: (
                "this expression is nested too deeply. The limit is 100."
            ),
            "1 / 0": "cannot divide by zero",
        }
        for expression, message in cases.items():
            with self.subTest(expression=expression[:30]):
                with self.assertRaises(ValueError) as caught:
                    evaluate(expression)
                self.assertEqual(str(caught.exception), message)

class TestCommandLine(unittest.TestCase):
    def run_calc(self, *args):
        script = Path(__file__).with_name("calc.py")
        return subprocess.run(
            [sys.executable, str(script), *args], capture_output=True, text=True
        )

    def test_prints_result(self):
        result = self.run_calc("-(2.5 + 1) / 7")
        self.assertEqual((result.returncode, result.stdout), (0, "-0.5\n"))

    def test_prints_power(self):
        result = self.run_calc("4 + 2 ^ 2 * 3")
        self.assertEqual((result.returncode, result.stdout), (0, "16\n"))

    def test_invalid_input(self):
        for expression in ("2 +", "1 / 0", "9 ^ 9 ^ 9", "(-8) ^ 0.5", "*".join(["9" * 1000] * 5)):
            with self.subTest(expression=expression[:30]):
                result = self.run_calc(expression)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr.startswith("error: "))
                self.assertNotIn("Traceback", result.stderr)

    def test_explains_double_star(self):
        result = self.run_calc("2 ** 3")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr,
            "error: ** is not supported. Use ^ for a power, as in 2 ^ 3.\n",
        )
        self.assertNotIn("Traceback", result.stderr)

    def test_wrong_argument_count(self):
        message = 'Give one expression in quotes. Example: python calc.py "2 + 3"\n'
        for args in ((), ("1", "2")):
            with self.subTest(args=args):
                result = self.run_calc(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stderr, message)

if __name__ == "__main__":
    unittest.main()
