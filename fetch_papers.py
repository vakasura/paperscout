#!/usr/bin/env python3
"""Fetch recent papers from the arXiv API based on user interests."""

import json
import sys
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone

SCRIPT_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
DIGEST_PATH = SCRIPT_DIR / "latest_digest.json"

ARXIV_API = "http://export.arxiv.org/api/query"
USER_AGENT = "PaperScout/1.0 (mailto:gaurav@example.com)"
MAX_RESULTS = 30

# arXiv Atom XML namespaces
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


def load_config():
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error reading config.json: {e}", file=sys.stderr)
        sys.exit(1)


def build_query(config):
    """Build an arXiv search query from categories and topics."""
    parts = []

    # Category filter
    categories = config.get("categories", [])
    if categories:
        cat_query = " OR ".join(f"cat:{cat}" for cat in categories)
        parts.append(f"({cat_query})")

    # Topic keywords — search in title and abstract
    topics = config.get("topics", [])
    if topics:
        # Extract key terms from each topic, keep it simple
        for topic in topics[:5]:  # Limit to avoid overly long queries
            words = topic.strip()
            if words:
                parts.append(f'all:"{words}"')

    if not parts:
        # Fallback: broad AI query
        return "cat:cs.AI"

    # Combine: categories AND (topic1 OR topic2 OR ...)
    if categories and topics:
        cat_query = " OR ".join(f"cat:{cat}" for cat in categories)
        topic_query = " OR ".join(f'all:"{t.strip()}"' for t in topics[:5] if t.strip())
        return f"({cat_query}) AND ({topic_query})"

    return " OR ".join(parts)


def fetch_papers(query):
    """Fetch papers from arXiv API."""
    params = urllib.parse.urlencode({
        "search_query": query,
        "start": 0,
        "max_results": MAX_RESULTS,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    })

    url = f"{ARXIV_API}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching from arXiv: {e}", file=sys.stderr)
        return None


def parse_papers(xml_text):
    """Parse arXiv Atom XML into a list of paper dicts."""
    root = ET.fromstring(xml_text)
    papers = []

    for entry in root.findall("atom:entry", NS):
        title_el = entry.find("atom:title", NS)
        summary_el = entry.find("atom:summary", NS)
        published_el = entry.find("atom:published", NS)

        # Get authors
        authors = []
        for author in entry.findall("atom:author", NS):
            name_el = author.find("atom:name", NS)
            if name_el is not None and name_el.text:
                authors.append(name_el.text.strip())

        # Get link (prefer abs link)
        link = ""
        for link_el in entry.findall("atom:link", NS):
            if link_el.get("type") == "text/html":
                link = link_el.get("href", "")
                break
        if not link:
            # Fallback: use id as link
            id_el = entry.find("atom:id", NS)
            if id_el is not None and id_el.text:
                link = id_el.text.strip()

        # Get categories
        categories = []
        for cat_el in entry.findall("atom:category", NS):
            term = cat_el.get("term", "")
            if term:
                categories.append(term)

        # Also check arxiv:primary_category
        primary = entry.find("arxiv:primary_category", NS)
        primary_cat = primary.get("term", "") if primary is not None else ""

        title = title_el.text.strip().replace("\n", " ") if title_el is not None and title_el.text else "Untitled"
        abstract = summary_el.text.strip().replace("\n", " ") if summary_el is not None and summary_el.text else ""
        published = published_el.text.strip() if published_el is not None and published_el.text else ""

        papers.append({
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "link": link,
            "published": published,
            "categories": categories,
            "primary_category": primary_cat,
        })

    return papers


def main():
    config = load_config()

    if not config.get("active", True):
        print("PaperScout is paused. Say 'resume' to reactivate.")
        return

    query = build_query(config)
    xml_text = fetch_papers(query)

    if not xml_text:
        print("Could not reach arXiv right now. Please try again in a few minutes.")
        return

    papers = parse_papers(xml_text)

    if not papers:
        print("No new papers found matching your interests. Try broadening your topics or categories.")
        return

    # Save to latest_digest.json for downstream scripts
    digest_data = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "papers": papers,
    }
    with open(DIGEST_PATH, "w") as f:
        json.dump(digest_data, f, indent=2)

    # Output to stdout for OpenClaw
    print(json.dumps(papers, indent=2))


if __name__ == "__main__":
    main()
