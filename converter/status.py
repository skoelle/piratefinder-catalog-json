#!/usr/bin/env python3
# Copyright (c) 2026 Stefan Koelle (https://stefankoelle.de)
# Licensed under the MIT License. See LICENSE file in project root for details.
"""Render the published status.json from a generated latest.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .piratefinder_catalog import OUTPUT_SCHEMA, utc_now, write_json


def build(
    payload: dict,
    *,
    run_url: str | None = None,
    updated_at: str | None = None,
) -> dict:
    source = payload.get("source") or {}
    assets: dict[str, dict] = {}
    for key, asset in (payload.get("assets") or {}).items():
        assets[key] = {
            "file": asset.get("file"),
            "size": asset.get("size"),
            "sha256": asset.get("sha256"),
            "counts": asset.get("counts") or {},
        }
    status = {
        "schema": OUTPUT_SCHEMA,
        "updated_at": updated_at or utc_now(),
        "generated_at": payload.get("generated_at"),
        "converter": payload.get("converter") or {},
        "source": {
            "repo": source.get("repo"),
            "tag": source.get("tag"),
            "commit": source.get("commit"),
            "asset": source.get("asset"),
            "sha256": source.get("sha256"),
            "released_at": source.get("released_at"),
            "fetched_at": source.get("fetched_at"),
        },
        "licence": payload.get("licence"),
        "unofficial": payload.get("unofficial", True),
        "assets": assets,
    }
    if run_url:
        status["workflow_run"] = run_url
    return status


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) not in (1, 2, 3):
        print(
            "usage: python -m converter.status <latest.json> [status.json] [run-url]",
            file=sys.stderr,
        )
        return 2
    payload = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    run_url = args[2] if len(args) == 3 else None
    status = build(payload, run_url=run_url)
    if len(args) == 1:
        sys.stdout.write(json.dumps(status, ensure_ascii=False, indent=1) + "\n")
    else:
        write_json(Path(args[1]), status, pretty=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
