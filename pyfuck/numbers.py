#!/usr/bin/python3

# --- 1. Construct Digits ---
# Optimized for length:
# 0: +all([[]])  -> int(0). str(...) -> '0'
# 1: +all([])    -> int(1). str(...) -> '1'
_digits = {}
_digits[0] = '+all([[]])'
_digits[1] = '+all([])'

base_one = 'all([])'
for i in range(2, 10):
    # We simply sum 'all([])' i times.
    # No extra parenthesis needed; + binds tighter than string concatenation if used correctly,
    _digits[i] = "+".join([base_one] * i)

def get_digit_code(d):
    """Returns the expression for a single digit (0-9)."""
    return _digits[d]


def get_int_code(n):
    """
    Return Python expression for integer n.
    For n < 10, returns the direct math expression (shortest).
    For n >= 10, constructs string "n" and evals it.
    """
    if n < 10:
        return _digits[n]
    else:
        # Construct integer via string concatenation: eval("str(1)+str(0)") -> 10
        s_parts = []
        for d in str(n):
            # We wrap each digit in str().
            # _digits[d] is safe to pass to str().
            # e.g. str(+all([])) -> '1'. str(all([])+all([])) -> '2'.
            s_parts.append("str(" + _digits[int(d)] + ")")

        inner = "+".join(s_parts)
        return "eval(" + inner + ")"
