#!/usr/bin/env python3
"""Output detailed info for a specific paper from the latest digest."""

import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
DIGEST_PATH = SCRIPT_DIR / "latest_digest.json"


def main():
    if len(sys.argv) < 2:
        print("Usage: deep_dive.py <paper_number>")
        print("  paper_number: 1-5 (from the latest digest)")
        sys.exit(1)

    try:
        number = int(sys.argv[1])
    except ValueError:
        print(f"Invalid paper number: {sys.argv[1]}. Please provide a number 1-5.")
        sys.exit(1)

    if number < 1:
        print("Paper number must be at least 1.")
        sys.exit(1)

    try:
        with open(DIGEST_PATH) as f:
            digest = json.load(f)
    except FileNotFoundError:
        print("No digest found. Run fetch_papers.py first to get today's papers.")
        sys.exit(1)
    except json.JSONDecodeError:
        print("Digest file is corrupted. Run fetch_papers.py again.")
        sys.exit(1)

    papers = digest.get("papers", [])
    if not papers:
        print("No papers in the digest. Run fetch_papers.py first.")
        sys.exit(1)

    if number > len(papers):
        print(f"Only {len(papers)} papers available. Pick a number between 1 and {len(papers)}.")
        sys.exit(1)

    paper = papers[number - 1]

    # Format full details for the agent
    authors_str = ", ".join(paper.get("authors", ["Unknown"]))
    categories_str = ", ".join(paper.get("categories", []))

    output = f"""DEEP DIVE — Paper #{number}

TITLE: {paper.get('title', 'Untitled')}

AUTHORS: {authors_str}

CATEGORIES: {categories_str}

PUBLISHED: {paper.get('published', 'Unknown')}

LINK: {paper.get('link', 'No link')}

FULL ABSTRACT:
{paper.get('abstract', 'No abstract available.')}

---
Summarize in one paragraph (4-5 sentences): what the paper does, the key approach, and why it matters."""

    print(output)


if __name__ == "__main__":
    main()
