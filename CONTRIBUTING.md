# Contributing to llm-output-extract

Thanks for helping. Fixes for replies that are parsed wrongly, new repair cases, more JSON Schema keywords, and docs fixes are all welcome. The [good first issues](https://github.com/metraflaxtech-png/llm-output-extract/labels/good%20first%20issue) are a concrete starting point; comment on one to claim it.

## Quick start

```bash
git clone https://github.com/metraflaxtech-png/llm-output-extract.git
cd llm-output-extract
python3 -m pip install -e ".[dev]"
python3 -m pytest
```

Python 3.9+ is required. The package has no runtime dependencies; please don't add any.

## Project layout

```
src/llm_output_extract/_lenient.py  # forgiving JSON reader and truncation recovery; records repairs
src/llm_output_extract/extract.py   # finds fences, tags, bare JSON, and XML; ranks candidates
src/llm_output_extract/schema.py    # JSON Schema validator
src/llm_output_extract/cli.py       # command-line interface
examples/                           # sample replies, schemas, and outputs used in the README
tests/
```

## Fixing a parsing problem

1. Open an issue with the smallest reply that shows the problem (remove any private data or API keys).
2. Add a test in `tests/` that fails before your fix.
3. Prefer a new named repair over silently changing behavior, so `--report` stays honest.
4. Make sure exact JSON still reports no repairs.
5. Run `python3 -m pytest`.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
