"""Run the synthetic NEXO reconciliation from the command line."""
import json
import sys
from pathlib import Path
from .reconcile import reconcile, InvalidRecordError


def main():
    if len(sys.argv) != 2:
        print("Usage: python -m nexo_demo examples/demo.json", file=sys.stderr)
        return 2
    try:
        input_data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        result = reconcile(input_data)
    except (OSError, ValueError, InvalidRecordError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
