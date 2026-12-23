# robin-test

A small calculator that evaluates arithmetic expressions. It needs Python 3 and no other packages.

## Command line

Pass the whole expression as one quoted argument:

```console
$ python calc.py "2 + 3 * (4 - 1)"
11
$ python calc.py "-(2.5 + 1) / 7"
-0.5
$ python calc.py "1 / 0"
error: cannot divide by zero
```

The exit status is 0 on success, 1 if the expression cannot be evaluated and 2 if the number of arguments is wrong.

## Python

```python
from calc import evaluate

evaluate("2 + 3 * (4 - 1)")  # 11
evaluate("6 / 3")            # 2.0
```

`evaluate` raises `ValueError` if the expression cannot be evaluated. The `add`, `subtract`, `multiply` and `divide` functions can also be called directly.

## What is supported

- `+`, `-`, `*`, `/` with the usual precedence, and parentheses
- Unary `+` and `-`
- Whole numbers and decimals, with optional spaces

Powers, `%`, scientific notation (`1e5`) and implied multiplication (`2(3)`) are not supported. Nesting of parentheses and unary signs is limited to 100 levels.

Decimals use ordinary floating-point arithmetic, so `0.1 + 0.2` gives `0.30000000000000004`. Division always returns a decimal.

## Tests

```console
$ python -m unittest
```
