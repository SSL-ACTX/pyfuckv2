#!/usr/bin/python3
from . import bootstrap
from . import numbers

try:
    from tqdm import tqdm
except ImportError:
    def tqdm(iterable, *args, **kwargs):
        return iterable

def encode(s, mode='exec', verbose=False):
    """
    Encodes a Python source string into a Pyfuck string.

    Args:
        s (str): The Python code to encode.
        mode (str): 'string', 'eval', or 'exec'.
        verbose (bool): If True, prints diagnostic info during bootstrapping.

    Returns:
        str: The obfuscated code.
    """
    char_map, func_cache = bootstrap.bootstrap_chars(verbose=verbose)

    def get_str_expr(text):
        """Return Python expression evaluating to the string `text`."""
        parts = []
        iterable = tqdm(text, desc="Encoding", unit="char") if len(text) > 100 else text
        for c in iterable:
            if c in char_map:
                parts.append(char_map[c])
            else:
                char_ord = ord(c)
                int_code = numbers.get_int_code(char_ord)
                parts.append(f"{func_cache['chr']}({int_code})")
        return "+".join(parts)

    if not s:
        code = "str()"
    else:
        code = get_str_expr(s)

    if mode == 'eval':
        return "eval(" + code + ")"
    elif mode == 'exec':
        return f"{func_cache['exec']}({code})"

    return code
