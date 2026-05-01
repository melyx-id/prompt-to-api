"""Command-line entry point for prompt-to-api."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .slug import derive_endpoint, derive_function_name, derive_system_prompt
from .template import render


BANNER = r"""
                                                                _   _
   ___ ___ ___ ___ ___ ___    ___ ___       ___ ___ ___    ___| |_| |
  | . |  _| . |  _|  _| -_|  |  _| . |     | .'| . | . |  | _ | . | |
  |  _|_| |___|_| |_| |___|  |___|___|     |__,|  _|___|  |___|___|_|
  |_|                                          |_|

           Turn any prompt into a working API in seconds.
              https://github.com/melyx-id/prompt-to-api
"""

AIGATE_FOOTER = (
    "\nNeed a free OpenAI-compatible key with multi-provider fallback?\n"
    "  -> https://aigatecloud.com\n"
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="prompt-to-api",
        description=(
            "Turn a natural-language prompt into a runnable FastAPI endpoint."
        ),
    )
    p.add_argument(
        "prompt",
        help='Plain English description, e.g. "generate a blog post".',
    )
    p.add_argument(
        "-o",
        "--out",
        default=None,
        help="Output filename (default: derived from the prompt, e.g. generate_blog_api.py).",
    )
    p.add_argument(
        "-e",
        "--endpoint",
        default=None,
        help="Override endpoint slug (default: derived from prompt).",
    )
    p.add_argument(
        "-p",
        "--port",
        type=int,
        default=8000,
        help="Default port the generated server listens on (default: 8000).",
    )
    p.add_argument(
        "--print",
        action="store_true",
        help="Print the generated code to stdout instead of writing a file.",
    )
    p.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress banner / footer.",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.quiet and not args.print:
        print(BANNER)

    endpoint      = args.endpoint or derive_endpoint(args.prompt)
    system_prompt = derive_system_prompt(args.prompt)

    out_path: Path | None = None
    if not args.print:
        filename = args.out or f"{derive_function_name(endpoint)}_api.py"
        out_path = Path(filename)
        if out_path.exists():
            print(
                f"Refusing to overwrite existing file: {out_path}\n"
                f"Pick a different --out or delete it first.",
                file=sys.stderr,
            )
            return 1
    else:
        filename = "generated_api.py"

    code = render(
        prompt=args.prompt,
        endpoint=endpoint,
        system_prompt=system_prompt,
        port=args.port,
        filename=filename,
    )

    if args.print:
        sys.stdout.write(code)
        return 0

    assert out_path is not None
    out_path.write_text(code, encoding="utf-8")

    print(f"  ✓ wrote   {out_path}  ({len(code)} bytes)")
    print(f"  ✓ endpoint POST /{endpoint}")
    print()
    print("Next steps:")
    print(f"  pip install -r requirements.txt   # fastapi uvicorn openai pydantic")
    print(f"  export OPENAI_API_KEY=...          # any OpenAI-compatible key")
    print(f"  python {out_path}")
    print()
    print(f"Then call it:")
    print(
        f"  curl -X POST http://localhost:{args.port}/{endpoint} "
        f"-H 'Content-Type: application/json' "
        f"-d '{{\"input\":\"hello world\"}}'"
    )

    if not args.quiet:
        print(AIGATE_FOOTER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
