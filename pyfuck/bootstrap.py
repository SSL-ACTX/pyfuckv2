#!/usr/bin/python3
from . import numbers

# A global context for bootstrapping to avoid passing maps everywhere.
CTX = {
    'char_map': {},
    'func_cache': {},
    'verbose': False
}

def _register(char, expr):
    """Registers a character if it's not already known."""
    if char not in CTX['char_map']:
        CTX['char_map'][char] = expr
        if CTX['verbose']:
            print(f"[Verbose] Learned '{char}' -> {expr[:80]}...")


def _str_index(base_expr, idx):
    """Helper to create an index expression, e.g., base[<int_expr>]."""
    return base_expr + "[" + numbers.get_int_code(idx) + "]"


def _get_str_expr_bootstrap(s):
    """
    A limited version of get_str_expr for use only during bootstrapping.
    It can only form strings from characters already in the map.
    This will fail if a character is not available.
    """
    parts = []
    for c in s:
        if c in CTX['char_map']:
            parts.append(CTX['char_map'][c])
        else:
            raise ValueError(f"Bootstrapper needs char '{c}', but it's not available yet.")
    return "+".join(parts)


def bootstrap_chars(verbose=False):
    """
    Discover and register a base set of characters and functions.

    This is the core of the obfuscation process, building up a usable
    character set from nothing but the allowed base characters in a stable order.

    Returns:
        (dict, dict): A tuple of (CHAR_MAP, FUNC_CACHE).
    """
    CTX['char_map'].clear()
    CTX['func_cache'].clear()
    CTX['verbose'] = verbose

    # STAGE 1: Get the absolute minimum characters from builtins
    s_str = "str(str)"
    for c, i in {'<':0, 'c':1, 'l':2, 'a':3, 's':4, ' ':6, "'":7, 't':9, 'r':10, '>':12}.items():
        _register(c, _str_index(s_str, i))

    s_eval = "str(eval)"
    for c, i in {'b':1, 'u':2, 'i':3, '-':6, 'f':10, 'n':12, 'o':16, 'e':19, 'v':20}.items():
        _register(c, _str_index(s_eval, i))

    _register('(', _str_index("str(())", 0))
    _register(')', _str_index("str(())", 1))
    _register('[', _str_index("str([])", 0))
    _register(']', _str_index("str([])", 1))

    # STAGE 2: Learn prerequisites for chr()
    expr_float_str = _get_str_expr_bootstrap("float")
    one = numbers.get_digit_code(1)
    expr_float_call = f"{expr_float_str}+{CTX['char_map']['(']}+str({one})+{CTX['char_map'][')']}"
    _register('.', _str_index("str(eval(" + expr_float_call + "))", 1))

    expr_str_dot_count = f"{_get_str_expr_bootstrap('str')}+{CTX['char_map']['.']}+{_get_str_expr_bootstrap('count')}"
    _register('h', _str_index("str(eval(" + expr_str_dot_count + "))", 4))

    # STAGE 3: Learn chr(). This unlocks the ability to generate any character.
    expr_chr_str = _get_str_expr_bootstrap("chr")
    CTX['func_cache']['chr'] = "eval(" + expr_chr_str + ")"
    if verbose:
        print(f"[Verbose] Learned func 'chr' -> {CTX['func_cache']['chr']}")

    # STAGE 4: Learn any remaining useful characters using chr() as a reliable fallback.
    def learn_char(char):
        if char not in CTX['char_map']:
            char_ord = ord(char)
            int_code = numbers.get_int_code(char_ord)
            _register(char, f"{CTX['func_cache']['chr']}({int_code})")

    for char_to_learn in "xdmpygz": # No longer need '*'
        learn_char(char_to_learn)

    # STAGE 5: Learn the exec() function now that 'x' is guaranteed to be available.
    expr_exec_str = _get_str_expr_bootstrap("exec")
    CTX['func_cache']['exec'] = "eval(" + expr_exec_str + ")"
    if verbose:
        print(f"[Verbose] Learned func 'exec' -> {CTX['func_cache']['exec']}")

    return CTX['char_map'], CTX['func_cache']
