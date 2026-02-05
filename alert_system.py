#!/usr/bin/env python3
"""Fetch and list recent SEC filings for alerting."""

from __future__ import annotations

import argparse
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ATOM_NAMESPACE = {"atom": "http://www.w3.org/2005/Atom"}
SEC_FEEDS = {
    "10-Q": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&CIK=&type=10-Q&owner=include&count=100&output=atom",
    "10-K": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&CIK=&type=10-K&owner=include&count=100&output=atom",
    "8-K": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&CIK=&type=8-K&owner=include&count=100&output=atom",
}


class SecFeedError(RuntimeError):
    """Raised when a feed cannot be retrieved."""


def build_user_agent(user_agent: str | None) -> str:
    if user_agent:
        return user_agent
    return "SEC Alerts Script (example@example.com)"


def fetch_feed(url: str, user_agent: str, timeout: int = 30) -> ET.Element:
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            content = response.read()
    except urllib.error.URLError as exc:
        raise SecFeedError(f"Failed to fetch {url}: {exc}") from exc
    return ET.fromstring(content)


def parse_entries(root: ET.Element, limit: int | None = None) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", ATOM_NAMESPACE):
        title = entry.findtext("atom:title", default="", namespaces=ATOM_NAMESPACE)
        link = entry.find("atom:link[@rel='alternate']", ATOM_NAMESPACE)
        href = link.get("href") if link is not None else ""
        company = extract_company_name(title)
        if company and href:
            entries.append({"company": company, "link": href})
        if limit is not None and len(entries) >= limit:
            break
    return entries


def extract_company_name(title: str) -> str:
    if " - " not in title:
        return title.strip()
    _, company_part = title.split(" - ", 1)
    return company_part.strip()


def render_list(heading: str, entries: list[dict[str, str]]) -> str:
    lines = [heading]
    if not entries:
        lines.append("  (no filings found)")
        return "\n".join(lines)
    for entry in entries:
        lines.append(f"  - {entry['company']}: {entry['link']}")
    return "\n".join(lines)


def build_report(limit: int, user_agent: str) -> str:
    sections = []
    for form_type, url in SEC_FEEDS.items():
        root = fetch_feed(url, user_agent=user_agent)
        entries = parse_entries(root, limit=limit)
        heading = f"{form_type} filings"
        if form_type == "8-K":
            heading = "Other corporate announcements (8-K)"
        sections.append(render_list(heading, entries))
        time.sleep(0.2)
    return "\n\n".join(sections)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate SEC filing alert lists.")
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum filings per list (default: 10)",
    )
    parser.add_argument(
        "--user-agent",
        default=None,
        help="Custom SEC-compliant User-Agent string.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    user_agent = build_user_agent(args.user_agent)
    try:
        report = build_report(limit=args.limit, user_agent=user_agent)
    except SecFeedError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
