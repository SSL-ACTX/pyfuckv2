#!/usr/bin/python3
import sys
import argparse
import time
import threading
from . import encoder

try:
    import colorama
    colorama.init(autoreset=True)
    C_ERROR = colorama.Fore.RED + colorama.Style.BRIGHT
    C_SUCCESS = colorama.Fore.GREEN + colorama.Style.BRIGHT
    C_INFO = colorama.Fore.YELLOW + colorama.Style.BRIGHT
    C_HIGHLIGHT = colorama.Fore.CYAN + colorama.Style.BRIGHT
    C_RESET = colorama.Style.RESET_ALL
except ImportError:
    C_ERROR = C_SUCCESS = C_INFO = C_HIGHLIGHT = C_RESET = ""

# --- Helper Functions ---

def _print_error(message):
    print(f"{C_ERROR}❌ Error: {message}{C_RESET}", file=sys.stderr)

def _print_success(message):
    print(f"{C_SUCCESS}✅ Success: {message}{C_RESET}", file=sys.stderr)

def _print_info(message):
    print(f"{C_INFO}ℹ️ {message}{C_RESET}", file=sys.stderr)

class Spinner:
    def __init__(self, message="Working..."):
        self.message = message
        self.stop_running = threading.Event()
        self.spinner_thread = threading.Thread(target=self._spin)

    def _spin(self):
        spinner_chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        while not self.stop_running.is_set():
            for char in spinner_chars:
                sys.stderr.write(f"\r{C_HIGHLIGHT}{char}{C_RESET} {self.message}")
                sys.stderr.flush()
                time.sleep(0.1)
                if self.stop_running.is_set():
                    break

    def __enter__(self):
        self.spinner_thread.start()
        return self

    def __exit__(self, exc_type, exc_value, exc_traceback):
        self.stop_running.set()
        self.spinner_thread.join()
        sys.stderr.write("\r" + " " * (len(self.message) + 2) + "\r")
        sys.stderr.flush()

# --- Core Application Logic ---

def _parse_args():
    parser = argparse.ArgumentParser(
        prog="pyfuck",
        description="A Python obfuscator using only **[(+travels)]** characters.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=f"""Examples:
  # Encode a simple string and print to console
  {C_HIGHLIGHT}pyfuck 'print("Hello, world!")'{C_RESET}

  # Encode a source file and save to an output file
  {C_HIGHLIGHT}pyfuck -i my_script.py -o obfuscated.py{C_RESET}

  # Encode from stdin
  {C_HIGHLIGHT}echo "import sys; print(sys.version)" | pyfuck{C_RESET}
  """
    )
    io_group = parser.add_argument_group('I/O Options')
    encoding_group = parser.add_argument_group('Encoding Options')

    io_group.add_argument(
        'source',
        nargs='?',
        default=None,
        help="The Python code string to encode. If not provided, reads from stdin."
    )
    io_group.add_argument(
        '-i', '--input',
        dest='input_file',
        metavar='FILE',
        help="File to read Python code from. Overrides the positional source argument."
    )
    io_group.add_argument(
        '-o', '--output',
        dest='output_file',
        metavar='FILE',
        help="File to write the encoded output to. Prints to stdout by default."
    )
    encoding_group.add_argument(
        '-m', '--mode',
        choices=['string', 'eval', 'exec'],
        default='exec',
        help="Encoding mode:\n"
             "  string: creates an expression evaluating to the source string.\n"
             "  eval: creates an expression that evaluates the source code.\n"
             "  exec: creates an expression that executes the source code (default)."
    )
    encoding_group.add_argument(
        '-v', '--verbose',
        action='store_true',
        help="Show verbose output during the character bootstrapping phase."
    )

    return parser.parse_args(), parser

def _get_input_code(args, parser):
    if args.input_file:
        try:
            with open(args.input_file, 'r') as f:
                return f.read()
        except FileNotFoundError:
            _print_error(f"Input file not found: {args.input_file}")
            sys.exit(1)
        except IOError as e:
            _print_error(f"Could not read input file: {e}")
            sys.exit(1)
    elif args.source:
        return args.source
    elif not sys.stdin.isatty():
        return sys.stdin.read()
    else:
        _print_error("No input code provided.")
        print("Please provide code as a string, via -i, or pipe from stdin.", file=sys.stderr)
        parser.print_help(sys.stderr)
        sys.exit(1)

def _write_output(encoded_code, output_file):
    if output_file:
        try:
            with open(output_file, 'w') as f:
                f.write(encoded_code)
            _print_success(f"Encoded code written to {C_HIGHLIGHT}{output_file}{C_SUCCESS}.")
        except IOError as e:
            _print_error(f"Could not write to file {output_file}: {e}")
            sys.exit(1)
    else:
        print(encoded_code)

def main():
    args, parser = _parse_args()

    input_code = _get_input_code(args, parser)
    if not input_code.strip():
        _print_error("Input code is empty.")
        sys.exit(1)

    encoded_code = ""
    try:
        with Spinner("Encoding..."):
            encoded_code = encoder.encode(input_code, mode=args.mode, verbose=args.verbose)
    except (ValueError, KeyError) as e:
        _print_error(f"Encoding failed: {e}")
        sys.exit(1)
    except Exception as e:
        _print_error(f"An unexpected error occurred: {e}")
        sys.exit(1)

    _write_output(encoded_code, args.output_file)

if __name__ == "__main__":
    main()
