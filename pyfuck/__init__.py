#!/usr/bin/python3
"""
Pyfuck: Obfuscate Python code using only **[(+travels)]** characters.
"""

# The set of allowed characters in the output.
base = set("+travels[]()")

from .encoder import encode
