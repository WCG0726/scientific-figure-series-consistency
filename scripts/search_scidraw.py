#!/usr/bin/env python3
"""Search SciDraw metadata (author, license, DOI) without downloading assets."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://scidraw.io/api/v1/drawings/"
LICENSE_LABELS = {
    "cc-by": "CC-BY 4.0",
    "cc0": "CC0 1.0",
}
LICENSE_URLS = {
    "cc-by": "https://creativecommons.org/licenses/by/4.0/",
    "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
}


def fetch(params):
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "scientific-figure-skill/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def normalize(item):
    author = item.get("primary_author") or {}
    license_key = str(item.get("license") or "")
    license_label = LICENSE_LABELS.get(license_key, license_key)
    license_url = LICENSE_URLS.get(license_key, "")
    year = str(item.get("created_at") or "")[:4]
    doi = item.get("doi") or ""
    slug = item.get("slug") or ""
    source_url = f"https://scidraw.io/drawing/{slug}" if slug else ""
    image_url = item.get("image_url") or ""
    if image_url.startswith("http://"):
        image_url = "https://" + image_url[len("http://"):]
    citation_target = f"https://doi.org/{doi}" if doi else source_url
    citation = (
        f"{author.get('full_name', 'Unknown')} ({year}). {item.get('name', 'Untitled')} "
        f"[Illustration]. {license_label}. SciDraw.io. {citation_target}"
    )
    return {
        "id": item.get("id"),
        "name": item.get("name"),
        "slug": slug,
        "author": author.get("full_name"),
        "year": year,
        "license": license_label,
        "license_url": license_url,
        "doi": doi,
        "source_url": source_url,
        "image_url": image_url,
        "image_type": item.get("image_type"),
        "is_vector": item.get("is_vector"),
        "category": item.get("category_slug"),
        "citation": citation,
        "license_check": "verify per-asset license before reuse; CC-BY requires attribution",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="search words")
    parser.add_argument("--category", help="SciDraw category slug, e.g. cell or other")
    parser.add_argument("--author", help="author name filter")
    parser.add_argument("--vector-only", action="store_true", help="keep only SVG vector results")
    parser.add_argument("--limit", type=int, default=20, help="number of results (default 20)")
    parser.add_argument("--out", help="write JSON to this path")
    args = parser.parse_args()

    params = {"limit": max(1, min(args.limit, 100))}
    if args.query:
        params["search"] = args.query
    if args.category:
        params["category"] = args.category
    if args.author:
        params["author"] = args.author
    if args.vector_only:
        params["is_vector"] = "true"

    try:
        payload = fetch(params)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"SciDraw lookup failed: {exc}", file=sys.stderr)
        return 1

    items = payload.get("results", payload) if isinstance(payload, dict) else payload
    records = [normalize(item) for item in items if isinstance(item, dict)]
    if args.vector_only:
        records = [
            record for record in records
            if record.get("is_vector") and str(record.get("image_type", "")).lower() == "svg"
        ]
    records = records[:max(1, min(args.limit, 100))]
    result = {
        "schema_version": "scientific-scidraw-search/v1",
        "query": params,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "count": len(records),
        "next_cursor": payload.get("next") if isinstance(payload, dict) else None,
        "results": records,
        "usage_note": "This tool returns metadata only. Review each license and record attribution before reuse.",
    }
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(output)
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
