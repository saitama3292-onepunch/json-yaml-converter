"""Core conversion logic for JSON <-> YAML."""

import json
from typing import Any, Optional

import yaml


class ConversionError(Exception):
    """Raised when a conversion or parsing operation fails."""
    pass


def parse_json(text: str) -> Any:
    """Parse a JSON string into a Python object.

    Args:
        text: JSON-formatted string.

    Returns:
        Parsed Python object.

    Raises:
        ConversionError: If the string is not valid JSON.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ConversionError(f"Invalid JSON: {e}") from e


def parse_yaml(text: str) -> Any:
    """Parse a YAML string into a Python object.

    Args:
        text: YAML-formatted string.

    Returns:
        Parsed Python object.

    Raises:
        ConversionError: If the string is not valid YAML.
    """
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as e:
        raise ConversionError(f"Invalid YAML: {e}") from e


def to_json(data: Any, indent: int = 2) -> str:
    """Serialize a Python object to a JSON string.

    Args:
        data: Python object to serialize.
        indent: Number of spaces for indentation. Use 0 for compact output.

    Returns:
        JSON-formatted string.
    """
    if indent <= 0:
        return json.dumps(data, ensure_ascii=False, sort_keys=False)
    return json.dumps(data, indent=indent, ensure_ascii=False, sort_keys=False)


def to_yaml(data: Any) -> str:
    """Serialize a Python object to a YAML string.

    Args:
        data: Python object to serialize.

    Returns:
        YAML-formatted string.
    """
    return yaml.dump(
        data,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
    )


def detect_format(text: str) -> Optional[str]:
    """Attempt to detect whether the input text is JSON or YAML.

    Strategy:
        - Try JSON first (stricter grammar).
        - If JSON fails, try YAML.
        - If both fail, return None.

    Note: Because valid JSON is also valid YAML, we try JSON first so that
    JSON input is always detected as JSON.

    Args:
        text: Input string.

    Returns:
        "json", "yaml", or None if neither could be parsed.
    """
    stripped = text.strip()
    # JSON objects/arrays start with { or [
    if stripped and stripped[0] in ('{', '['):
        try:
            parse_json(text)
            return "json"
        except ConversionError:
            pass

    # Try YAML
    try:
        result = parse_yaml(text)
        # If YAML parsed it as a plain string identical to input, it's
        # probably not structured YAML — but we'll still accept it since
        # it *is* valid YAML (a scalar).
        if result is not None:
            return "yaml"
    except ConversionError:
        pass

    # Last resort: maybe it's JSON that doesn't start with { or [
    try:
        parse_json(text)
        return "json"
    except ConversionError:
        pass

    return None


def convert(text: str, target_format: str, json_indent: int = 2) -> str:
    """Convert input text to the target format.

    If target_format is "yaml", the input is parsed as JSON and emitted as YAML.
    If target_format is "json", the input is parsed as YAML and emitted as JSON.

    Args:
        text: Input text (JSON or YAML).
        target_format: "json" or "yaml".
        json_indent: Indentation for JSON output.

    Returns:
        Converted string.

    Raises:
        ConversionError: On parse errors.
        ValueError: If target_format is invalid.
    """
    if target_format not in ("json", "yaml"):
        raise ValueError(f"target_format must be 'json' or 'yaml', got '{target_format}'")

    if target_format == "yaml":
        data = parse_json(text)
        return to_yaml(data)
    else:
        data = parse_yaml(text)
        return to_json(data, indent=json_indent)