"""Command-line interface for building and previewing the portfolio site."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import sys

from .builder import SiteBuilder


def _cmd_build(args: argparse.Namespace) -> int:
    root_dir = Path(args.root).resolve()
    base_url = args.base_url
    if base_url is None and "SITE_BASE_URL" in os.environ:
        base_url = os.environ["SITE_BASE_URL"]

    builder = SiteBuilder(
        root_dir=root_dir,
        output_dir=Path(args.output).resolve() if args.output else None,
        cache_dir=Path(args.cache_dir).resolve() if args.cache_dir else None,
        base_url=base_url,
        allow_fetch=not args.no_fetch,
        fetch_metadata=not args.no_metadata,
    )
    out = builder.build()
    print(f"Portfolio built successfully -> {out}")
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    root_dir = Path(args.root).resolve()
    output_dir = Path(args.output).resolve() if args.output else (root_dir / "_site")

    if not args.skip_build:
        builder = SiteBuilder(
            root_dir=root_dir,
            output_dir=output_dir,
            cache_dir=Path(args.cache_dir).resolve() if args.cache_dir else None,
            base_url="",
            allow_fetch=not args.no_fetch,
            fetch_metadata=not args.no_metadata,
        )
        builder.build()

    handler = partial(SimpleHTTPRequestHandler, directory=str(output_dir))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Serving {output_dir} at http://{args.host}:{args.port}/ (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="portfolio",
        description="Build and preview the central GitHub Pages portfolio site.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="Repository root directory")
    common.add_argument("--output", default=None, help="Output directory (default: _site)")
    common.add_argument("--cache-dir", default=None, help="Git clone cache directory")
    common.add_argument(
        "--no-fetch",
        action="store_true",
        help="Skip git fetch/clone and use existing local cache only",
    )
    common.add_argument(
        "--no-metadata",
        action="store_true",
        help="Skip GitHub REST API metadata enrichment",
    )

    p_build = sub.add_parser("build", parents=[common], help="Build the static site")
    p_build.add_argument(
        "--base-url",
        default=None,
        help="Override base URL path (e.g. '' for root or '/tuan-github-pages')",
    )
    p_build.set_defaults(func=_cmd_build)

    p_serve = sub.add_parser("serve", parents=[common], help="Build and serve locally")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind host")
    p_serve.add_argument("--port", type=int, default=8000, help="Bind port")
    p_serve.add_argument(
        "--skip-build",
        action="store_true",
        help="Serve existing output directory without rebuilding",
    )
    p_serve.set_defaults(func=_cmd_serve)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
