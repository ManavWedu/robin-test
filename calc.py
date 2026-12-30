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
        raise ValueError("cannot raise zero to a negative power.")
    if isinstance(a, int) and isinstance(b, int) and abs(a) > 1:
        # Check before calculating: a huge power would hang or use up memory.
        if b > MAX_POWER_BITS / math.log2(abs(a)):
            raise ValueError("that number is too big to calculate.")
    try:
        result = a ** b
    except OverflowError:
        raise ValueError("that number is too big to calculate.") from None
    if isinstance(result, complex):
        raise ValueError(
            "that result is not a real number. A negative number cannot take a fractional power."
        )
    return result


def average(numbers):
    if len(numbers) == 0:
        raise ValueError("cannot average an empty list")
    return sum(numbers) / len(numbers)


def minimum(numbers):
    if len(numbers) == 0:
        raise ValueError("cannot find the minimum of an empty list")
    return min(numbers)


def maximum(numbers):
    if len(numbers) == 0:
        raise ValueError("cannot find the maximum of an empty list")
    return max(numbers)


def percentage(part, total):
    if total == 0:
        raise ValueError("total cannot be zero")
    return part / total * 100


def is_even(number):
    return number % 2 == 0


def is_odd(number):
    return number % 2 == 1


def is_negative(number):
    return number < 0


def _tokenize(expression):
    """Split an expression into numbers and operator characters.

    Character positions are used only to tell a few common mistakes apart,
    such as "**", "//", a name, scientific notation, and "1.2.3".
    """
    matches = list(TOKEN.finditer(expression))
    tokens = []
    for index, match in enumerate(matches):
        number, symbol = match.group(1), match.group(2)
        if number:
            start, end = match.start(1), match.end(1)
            if end < len(expression) and expression[end] in "eE":
                raise ValueError(
                    "scientific notation is not supported. Write the number out in digits."
                )
            if (
                index + 1 < len(matches)
                and matches[index + 1].group(1)
                and matches[index + 1].start(1) == end
                and expression[end] == "."
            ):
                end = matches[index + 1].end(1)
                nxt = index + 2
                while (
                    nxt < len(matches)
                    and matches[nxt].group(1)
                    and matches[nxt].start(1) == end
                    and expression[matches[nxt].start(1)] == "."
                ):
                    end = matches[nxt].end(1)
                    nxt += 1
                raise ValueError(f"{expression[start:end]} is not a single number.")
            tokens.append(float(number) if "." in number else int(number))
            continue
        start, end = match.start(2), match.end(2)
        nxt = matches[index + 1] if index + 1 < len(matches) else None
        # "2 ** 3" and "2**3" are the same mistake: two stars in a row. Same for //.
        if symbol == "*" and nxt and nxt.group(2) == "*":
            raise ValueError("** is not supported. Use ^ for a power, as in 2 ^ 3.")
        if symbol == "/" and nxt and nxt.group(2) == "/":
            raise ValueError("// is not supported. Use / for division.")
        if symbol == "%":
            raise ValueError("% is not supported.")
        if symbol.isalpha() or symbol == "_":
            name_end = end
            while name_end < len(expression) and (
                expression[name_end].isalnum() or expression[name_end] == "_"
            ):
                name_end += 1
            name = expression[start:name_end]
            raise ValueError(
                f"the name {name!r} is not supported. "
                "Use numbers and + - * / ^ and parentheses."
            )
        if symbol not in "+-*/^()":
            raise ValueError(
                f"the character {symbol!r} is not supported. "
                "Use numbers and + - * / ^ and parentheses."
            )
        tokens.append(symbol)
    return tokens


def evaluate(expression):
    """Evaluate an arithmetic expression such as "2 + 3 * (4 - 1)".

    Supports + - * / ^ (power), parentheses, unary + and -, and decimals.
    Raises ValueError if the expression cannot be evaluated.
    """
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("the expression is empty. Try something like 2 + 3.")
    tokens.reverse()  # so that pop() returns the next token

    try:
        result = _sum(tokens, 0)
        if tokens:
            leftover = tokens[-1]
            if leftover == ")":
                raise ValueError("there is an extra closing parenthesis.")
            if leftover == "(" or not isinstance(leftover, str):
                raise ValueError(
                    "a number or parenthesis showed up where an operator was needed. "
                    "Write the operator, as in 2 * (3)."
                )
            raise ValueError(f"expected a number or parenthesis, found {leftover!r}.")
        finite = not isinstance(result, float) or math.isfinite(result)
    except OverflowError:
        finite = False
    if not finite:
        raise ValueError("that number is too big to calculate.")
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
        raise ValueError("this expression is nested too deeply. The limit is 100.")
    if not tokens:
        raise ValueError(
            "the expression is incomplete. Finish it with a number or a parenthesis."
        )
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
        if tokens and tokens[-1] == ")":
            raise ValueError("the parentheses are empty.")
        result = _sum(tokens, depth + 1)
        if not tokens or tokens.pop() != ")":
            raise ValueError("a closing parenthesis is missing.")
        return result
    if token == ")":
        raise ValueError("there is an extra closing parenthesis.")
    if isinstance(token, str):
        raise ValueError(f"expected a number or parenthesis, found {token!r}.")
    return token


def main(args):
    if len(args) != 1:
        print(
            'Give one expression in quotes. Example: python calc.py "2 + 3"',
            file=sys.stderr,
        )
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
