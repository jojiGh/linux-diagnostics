
# Linux Diagnostics

A lightweight command-line system diagnostics tool written in Python.

Designed for Linux systems using standard Python libraries and
the Linux `/proc` virtual filesystem, without distribution-specific
dependencies.

## Current features

- System and platform information
- RAM and swap utilization
- Disk usage monitoring
- Configurable diagnostic thresholds
- Color-coded resource statuses
- Dynamic terminal output alignment
- Independent exception handling for memory and disk diagnostics
- Defensive parsing and memory data validation
- Configurable file paths for testing

## Usage

Run on a Linux system with Python 3 installed:

```bash
python3 diagnostics.py
```

## Automated testing

The project uses pytest for automated testing.

Current test coverage includes:

- Resource utilization classification and boundary values
- RAM and swap utilization calculations
- Systems without configured swap
- Invalid memory values and expected exceptions
- Memory data parsing using simulated system files

The current test suite contains 21 passing test cases.

Install pytest in your virtual environment:

```bash
python -m pip install pytest
```

Run the tests:

```bash
python -m pytest -v
```

## Project status

Currently under development.

Planned improvements:

- Extended automated test coverage
- Additional input validation
- Command-line arguments
- Structured report generation

## Dependencies

### Runtime

Python standard library. No external runtime dependencies.

### Development

- pytest
