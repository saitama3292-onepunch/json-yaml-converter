"""Command-line interface for json-yaml-converter."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from jyc import __version__
from jyc.converter import (
    ConversionError,
    convert,
    detect_format,
    parse_json,
    parse_yaml,
)


EXIT_SUCCESS = 0
EXIT_ERROR = 1
EXIT_VALIDATION_FAILURE = 2


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="jyc",
        description="Convert JSON to YAML and vice versa.",
        epilog="Examples:\n"
               "  jyc input.json\n"
               "  jyc input.yaml -o output.json\n"
               "  cat data.json | jyc --to yaml\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="Input file path. Reads from stdin if omitted.",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output file path. Writes to stdout if omitted.",
    )
    parser.add_argument(
        "--to",
        choices=["json", "yaml"],
        default=None,
        dest="target",
        help="Target format. Auto-detected from input if omitted.",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="JSON indentation spaces (default: 2). Use 0 for compact.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate input without converting. Exits 0 if valid, 2 if not.",
    )
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def read_input(filepath: Optional[str]) -> str:
    """Read input from a file or stdin.

    Args:
        filepath: Path to input file, or None to read stdin.

    Returns:
        File contents as a string.

    Raises:
        SystemExit: If the file cannot be read.
    """
    if filepath is None:
        if sys.stdin.isatty():
            print("Error: No input file specified and nothing piped to stdin.", file=sys.stderr)
            print("Run 'jyc --help' for usage information.", file=sys.stderr)
            sys.exit(EXIT_ERROR)
        return sys.stdin.read()
    else:
        path = Path(filepath)
        if not path.exists():
            print(f"Error: File not found: {filepath}", file=sys.stderr)
            sys.exit(EXIT_ERROR)
        try:
            return path.read_text(encoding="utf-8")
        except OSError as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(EXIT_ERROR)


def resolve_target(text: str, input_path: Optional[str], explicit_target: Optional[str]) -> str:
    """Determine the target conversion format.

    Priority:
        1. Explicit --to flag
        2. Input file extension
        3. Auto-detection from content

    Args:
        text: Input text content.
        input_path: Input file path (may be None for stdin).
        explicit_target: Value of --to flag (may be None).

    Returns:
        "json" or "yaml".

    Raises:
        SystemExit: If format cannot be determined.
    """
    if explicit_target:
        return explicit_target

    # Try file extension
    if input_path:
        ext = Path(input_path).suffix.lower()
        if ext in (".json",):
            return "yaml"  # input is JSON → convert to YAML
        if ext in (".yaml", ".yml"):
            return "json"  # input is YAML → convert to JSON

    # Auto-detect from content
    detected = detect_format(text)
    if detected == "json":
        return "yaml"
    elif detected == "yaml":
        return "json"

    print("Error: Could not detect input format. Use --to json|yaml.", file=sys.stderr)
    sys.exit(EXIT_ERROR)


def write_output(content: str, filepath: Optional[str]) -> None:
    """Write output to a file or stdout.

    Args:
        content: String content to write.
        filepath: Output file path, or None for stdout.

    Raises:
        SystemExit: If writing fails.
    """
    if filepath is None:
        sys.stdout.write(content)
        # Ensure trailing newline for terminal friendliness
        if content and not content.endswith("\n"):
            sys.stdout.write("\n")
    else:
        try:
            Path(filepath).write_text(content, encoding="utf-8")
        except OSError as e:
            print(f"Error writing file: {e}", file=sys.stderr)
            sys.exit(EXIT_ERROR)


def run(args: Optional[List[str]] = None) -> int:
    """Run the CLI with the given arguments.

    Args:
        args: Command-line arguments (None = sys.argv).

    Returns:
        Exit code.
    """
    parser = build_parser()
    parsed = parser.parse_args(args)

    text = read_input(parsed.input)

    if not text.strip():
        print("Error: Input is empty.", file=sys.stderr)
        return EXIT_ERROR

    # Validate-only mode
    if parsed.validate:
        detected = detect_format(text)
        if detected is None:
            print("Validation FAILED: Input is neither valid JSON nor valid YAML.", file=sys.stderr)
            return EXIT_VALIDATION_FAILURE
        # Try strict parse
        try:
            if detected == "json":
                parse_json(text)
            else:
                parse_yaml(text)
        except ConversionError as e:
            print(f"Validation FAILED: {e}", file=sys.stderr)
            return EXIT_VALIDATION_FAILURE
        print(f"Validation OK: Input is valid {detected.upper()}.", file=sys.stderr)
        return EXIT_SUCCESS

    # Determine target format
    target = resolve_target(text, parsed.input, parsed.target)

    # Convert
    try:
        result = convert(text, target, json_indent=parsed.indent)
    except ConversionError as e:
        print(f"Error: {e}", file=sys.stderr)
        return EXIT_ERROR

    write_output(result, parsed.output)
    return EXIT_SUCCESS


def main() -> None:
    """Entry point for the CLI."""
    sys.exit(run())


if __name__ == "__main__":
    main()