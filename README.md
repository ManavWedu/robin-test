# robin-test

A small calculator that evaluates arithmetic expressions. It needs Python 3 and no other packages.

## Command line

Pass the whole expression as one quoted arguments:

```console
$ python calc.py "2 + 3 * (4 - 1)"
11
$ python calc.py "-(2.5 + 1) / 7"
-0.5
$ python calc.py "4 + 2 ^ 2 * 3"
16
$ python calc.py "1 / 0"
error: cannot divide by zero
$ python calc.py "2 ** 3"
error: ** is not supported. Use ^ for a power, as in 2 ^ 3.
```

The exit status is 0 on success, 1 if the expression cannot be evaluated and 2 if the number of arguments is wrong.

## Python

```python
from calc import evaluate

evaluate("2 + 3 * (4 - 1)")  # 11
evaluate("6 / 3")            # 2.0
```

`evaluate` raises `ValueError` if the expression cannot be evaluated. The `add`, `subtract`, `multiply`, `divide` and `power` functions can also be called directly.

## What is supported

- `+`, `-`, `*`, `/` with the usual precedence, and parentheses
- Powers with `^`, which bind tighter than `*` and `/` and group from the right: `2 ^ 3 ^ 2` is `2 ^ (3 ^ 2)`
- Unary `+` and `-`. A power is applied before a sign in front of it: `-2 ^ 2` is `-4` and `(-2) ^ 2` is `4`
- Whole numbers and decimals, with optional spaces

`**`, `%`, scientific notation (`1e5`) and implied multiplication (`2(3)`) are not supported. Nesting of parentheses, unary signs and chained powers is limited to 100 levels. Whole-number powers are limited to about 100,000 bits (roughly 30,000 digits), although by default Python will not print a whole number longer than 4,300 digits.

Decimals use ordinary floating-point arithmetic, so `0.1 + 0.2` gives `0.30000000000000004`. Division always returns a decimal.

## Tests

```console
$ python -m unittest
```
