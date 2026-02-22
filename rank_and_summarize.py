#!/usr/bin/env python3
"""Build a token-efficient ranking prompt from fetched papers + user interests."""

import json
import sys
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
DIGEST_PATH = SCRIPT_DIR / "latest_digest.json"

ABSTRACT_TRUNCATE = 300  # chars


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"File not found: {path}", file=sys.stderr)
        return None
    except json.JSONDecodeError:
        print(f"Invalid JSON: {path}", file=sys.stderr)
        return None


def truncate(text, max_len):
    if len(text) <= max_len:
        return text
    return text[:max_len].rsplit(" ", 1)[0] + "..."


def main():
    config = load_json(CONFIG_PATH)
    if not config:
        print("No config.json found. Please set up your interests first.")
        return

    digest = load_json(DIGEST_PATH)
    if not digest or not digest.get("papers"):
        print("No papers fetched yet. Run fetch_papers.py first.")
        return

    papers = digest["papers"]
    topics = config.get("topics", [])
    authors = config.get("authors", [])
    categories = config.get("categories", [])
    digest_size = config.get("digest_size", 5)

    # Build compact paper list
    paper_entries = []
    for i, p in enumerate(papers):
        author_str = p["authors"][0] + " et al." if len(p["authors"]) > 1 else (p["authors"][0] if p["authors"] else "Unknown")
        abstract_short = truncate(p.get("abstract", ""), ABSTRACT_TRUNCATE)
        cats = ", ".join(p.get("categories", [])[:3])

        paper_entries.append(
            f"[{i+1}] {p['title']}\n"
            f"    By: {author_str} | Cat: {cats}\n"
            f"    Abstract: {abstract_short}\n"
            f"    Link: {p['link']}"
        )

    papers_block = "\n\n".join(paper_entries)

    today = datetime.now().strftime("%b %d, %Y")

    # Build the prompt
    prompt = f"""USER INTERESTS:
- Topics: {', '.join(topics)}
- Tracked authors: {', '.join(authors) if authors else 'none'}
- Categories: {', '.join(categories)}

PAPERS ({len(papers)} total):

{papers_block}

TASK: Pick the top {digest_size} most relevant papers for this user.

Format your response as:
PAPER: [number]
TITLE: [title]
AUTHORS: [first author] et al.
SUMMARY: [one punchy line — what the paper does and why it matters to this user]
LINK: [link]

Date for header: {today}"""

    print(prompt)


if __name__ == "__main__":
    main()
