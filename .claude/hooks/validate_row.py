#!/usr/bin/env python3
"""Claude Code PostToolUse hook — blocks non-conforming ASICS triage CSV writes.

Wire up in .claude/settings.json:

{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {"type": "command", "command": "python3 .claude/hooks/validate_row.py"}
        ]
      }
    ]
  }
}

Reads the tool-call payload as JSON on stdin. Exit code 2 with stderr text feeds the
violations back to the agent so it can self-correct without a human in the loop.

This is the layer that would have caught the BMTC Wikipedia citation. Prompts ask
politely; a non-zero exit does not.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))

from validate import validate  # noqa: E402


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # never block on a payload we cannot parse

    path = (payload.get("tool_input", {}).get("file_path")
            or payload.get("tool_input", {}).get("path", ""))

    if not path.endswith(".csv") or "questions" in os.path.basename(path):
        return 0
    if not os.path.exists(path):
        return 0

    errs = validate(path)
    if errs:
        print(
            "ASICS schema violations in %s — fix these and rewrite the file.\n"
            "Do NOT delete rows to make the check pass; revert bad rows to "
            "'Pending fetch' with a blank citation and blank Confidence.\n" % path,
            file=sys.stderr,
        )
        for e in errs:
            print("  " + e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())