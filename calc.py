import math
import re
import sys

# Limit on nested parentheses and stacked signs, well within Python's recursion limit.
MAX_DEPTH = 100

# A number (group 1) or any other single non-space character (group 2).
TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d*)?|\.\d+)|(\S))", re.ASCII)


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


def evaluate(expression):
    """Evaluate an arithmetic expression such as "2 + 3 * (4 - 1)".

    Supports + - * /, parentheses, unary + and -, and decimals.
    Raises ValueError if the expression cannot be evaluated.
    """
    tokens = []
    for number, symbol in TOKEN.findall(expression):
        if number:
            tokens.append(float(number) if "." in number else int(number))
        elif symbol in "+-*/()":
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
