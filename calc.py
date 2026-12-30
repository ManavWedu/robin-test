import math
import re
import sys

# Limit on nested parentheses, stacked signs and chained powers, well within Python's recursion limit.
MAX_DEPTH = 100

# Limit on the size of a whole-number power (about 30,000 digits).
MAX_POWER_BITS = 100_000

# A number (group 1) or any other single non-space character (group 2).
TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d*)?|\.\d+)|(\S))", re.ASCII)


def absolute(a):
    return abs(a)


def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        raise ValueError("cannot divide by zero")
    return a / b


def modulo(a, b):
    if b == 0:
        raise ValueError("cannot divide by zero")
    return a % b


def power(a, b):
    if a == 0 and b < 0:
        raise ValueError("cannot divide by zero")
    if isinstance(a, int) and isinstance(b, int) and abs(a) > 1:
        # Check before calculating: a huge power would hang or use up memory.
        if b > MAX_POWER_BITS / math.log2(abs(a)):
            raise ValueError("number too large")
    try:
        result = a ** b
    except OverflowError:
        raise ValueError("number too large") from None
    if isinstance(result, complex):
        raise ValueError("result is not a real number")
    return result


def average(numbers):
    if len(numbers) == 0:
        raise ValueError("cannot average an empty list")
    return sum(numbers) / len(numbers)


def minimum(numbers):
    if len(numbers) == 0:
        raise ValueError("cannot find the minimum of an empty list")
    return min(numbers)


def percentage(part, total):
    if total == 0:
        raise ValueError("total cannot be zero")
    return part / total * 100


def evaluate(expression):
    """Evaluate an arithmetic expression such as "2 + 3 * (4 - 1)".

    Supports + - * / ^ (power), parentheses, unary + and -, and decimals.
    Raises ValueError if the expression cannot be evaluated.
    """
    tokens = []
    for number, symbol in TOKEN.findall(expression):
        if number:
            tokens.append(float(number) if "." in number else int(number))
        elif symbol in "+-*/^()":
            tokens.append(symbol)
        else:
            raise ValueError(f"unexpected character {symbol!r}")
    tokens.reverse()  # so that pop() returns the next token

    try:
        result = _sum(tokens, 0)
        if tokens:
            raise ValueError(f"unexpected {tokens[-1]!r}")
        finite = not isinstance(result, float) or math.isfinite(result)
    except OverflowError:
        finite = False
    if not finite:
        raise ValueError("number too large")
    return result


def _sum(tokens, depth):
    result = _product(tokens, depth)
    while tokens and tokens[-1] in ("+", "-"):
        operation = add if tokens.pop() == "+" else subtract
        result = operation(result, _product(tokens, depth))
    return result


def _product(tokens, depth):
    result = _operand(tokens, depth)
    while tokens and tokens[-1] in ("*", "/"):
        operation = multiply if tokens.pop() == "*" else divide
        result = operation(result, _operand(tokens, depth))
    return result


def _operand(tokens, depth):
    if depth > MAX_DEPTH:
        raise ValueError("expression is nested too deeply")
    if not tokens:
        raise ValueError("incomplete expression")
    token = tokens.pop()
    if token == "+":
        return _operand(tokens, depth + 1)
    if token == "-":
        return -_operand(tokens, depth + 1)
    tokens.append(token)
    return _power(tokens, depth)


def _power(tokens, depth):
    base = _atom(tokens, depth)
    if tokens and tokens[-1] == "^":
        tokens.pop()
        # The exponent may be signed or another power, so ^ groups from the right.
        return power(base, _operand(tokens, depth + 1))
    return base


def _atom(tokens, depth):
    token = tokens.pop()
    if token == "(":
        result = _sum(tokens, depth + 1)
        if not tokens or tokens.pop() != ")":
            raise ValueError("missing closing parenthesis")
        return result
    if isinstance(token, str):
        raise ValueError(f"unexpected {token!r}")
    return token


def main(args):
    if len(args) != 1:
        print('usage: python calc.py "EXPRESSION"', file=sys.stderr)
        return 2
    try:
        # print is inside the try: Python refuses to print extremely long integers.
        print(evaluate(args[0]))
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
