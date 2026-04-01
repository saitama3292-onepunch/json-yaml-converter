# json-yaml-converter

A simple, production-ready CLI tool that converts JSON to YAML and vice versa.

## Features

- **JSON → YAML** conversion
- **YAML → JSON** conversion
- **Auto-detection** of input format (no flags needed)
- Read from **file** or **stdin** (piping)
- Write to **file** or **stdout**
- **Pretty-printed** JSON output with configurable indentation
- **Validate-only** mode (check if input is valid without converting)
- Handles **complex nested structures**, arrays, and special characters

## Installation

### From source

```bash
git clone https://github.com/youruser/json-yaml-converter.git
cd json-yaml-converter
pip install .
```

### Development install

```bash
pip install -e ".[dev]"
```

## Usage

### Basic conversion (auto-detect format)

```bash
# JSON to YAML (auto-detected)
jyc input.json

# YAML to JSON (auto-detected)
jyc input.yaml

# Explicit output file
jyc input.json -o output.yaml
jyc input.yaml -o output.json
```

### Force conversion direction

```bash
# Force JSON → YAML
jyc input.json --to yaml

# Force YAML → JSON
jyc input.yaml --to json
```

### Pipe from stdin

```bash
cat data.json | jyc --to yaml
echo '{"key": "value"}' | jyc --to yaml
cat data.yaml | jyc --to json
```

### Validate only (no conversion output)

```bash
jyc input.json --validate
jyc input.yaml --validate
```

### JSON indentation

```bash
# Compact JSON output
jyc input.yaml --to json --indent 0

# Custom indentation
jyc input.yaml --to json --indent 4
```

### Examples

```bash
# Convert a JSON config to YAML
jyc config.json -o config.yaml

# Convert a docker-compose YAML to JSON
jyc docker-compose.yml -o docker-compose.json

# Quick inline conversion via pipe
echo '{"name": "test", "version": 1}' | jyc --to yaml
# Output:
# name: test
# version: 1

echo -e "name: test\nversion: 1" | jyc --to json
# Output:
# {
#   "name": "test",
#   "version": 1
# }
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0    | Success |
| 1    | General error (file not found, conversion error) |
| 2    | Validation failure |

## Running Tests

```bash
pip install -e ".[dev]"
pytest
pytest --cov=jyc --cov-report=term-missing
```

## License

MIT