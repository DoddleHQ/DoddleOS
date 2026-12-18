#!/usr/bin/env python3
"""2027 RAG-window & citable answer-block checker for local HTML/Markdown drafts.

Complements `dseo citability` with 2027 retrieval checks:
1. ~180-word RAG chunk entity anchoring rate (requires --entity)
2. 35-65 word self-contained answer-block count (zero dangling openers + concrete datum)
3. Unanchored / dangling paragraph list for targeted passage rewrites

Stdlib only — zero external dependencies.

Usage:
  python3 scripts/rag_window_check.py <draft.md|page.html> [--entity "Brand or Topic"] [--json]
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Dict, List

DANGLING_OPEN_RE = re.compile(
    r"^(?:this|that|these|those|it|its|they|their|he|she|we|however|also|furthermore|moreover|"
    r"additionally|therefore|thus|consequently|as mentioned|as noted|above|below)\b",
    re.I,
)
DATUM_RE = re.compile(r"(?:\$|€|£|₹)?\d+(?:[.,]\d+)?%?|https?://|\b(?:19|20)\d{2}\b")


def _to_plain_blocks(text: str, is_html: bool) -> List[str]:
    if is_html:
        text = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
        blocks = re.findall(r"<(?:p|li|blockquote|td)[^>]*>(.*?)</(?:p|li|blockquote|td)>", text, flags=re.S | re.I)
        cleaned = [html.unescape(re.sub(r"<[^>]+>", " ", b)) for b in blocks]
        return [" ".join(b.split()) for b in cleaned if len(b.split()) >= 8]

    # Markdown / plain text
    text = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|\Z)", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    raw_blocks = re.split(r"\n\s*\n", text)
    out = []
    for b in raw_blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith("|")]
        if not lines:
            continue
        joined = " ".join(re.sub(r"^[-*+]\s+|\d+\.\s+", "", ln) for ln in lines)
        if len(joined.split()) >= 8:
            out.append(joined)
    return out


def analyze(text: str, is_html: bool = False, entity: str = "", chunk_words: int = 180) -> Dict:
    blocks = _to_plain_blocks(text, is_html=is_html)
    all_words = " ".join(blocks).split()

    # 1. RAG chunks (~180 words each)
    chunks = [" ".join(all_words[i : i + chunk_words]) for i in range(0, len(all_words), chunk_words)] if all_words else []
    entity_anchored = None
    unanchored_chunks = []
    if entity and chunks:
        ent_re = re.compile(re.escape(entity.strip()), re.I)
        anchored = 0
        for idx, ch in enumerate(chunks, start=1):
            if ent_re.search(ch):
                anchored += 1
            else:
                unanchored_chunks.append({"chunk_index": idx, "preview": ch[:110]})
        entity_anchored = round((anchored / len(chunks)) * 100, 1)

    # 2. Citable 35-65 word self-contained answer blocks
    citable_blocks = 0
    dangling_blocks = []
    for idx, b in enumerate(blocks, start=1):
        wc = len(b.split())
        is_dangling = bool(DANGLING_OPEN_RE.match(b))
        has_datum = bool(DATUM_RE.search(b))
        if is_dangling:
            dangling_blocks.append({"block_index": idx, "words": wc, "preview": b[:110]})
        if (35 <= wc <= 65) and (not is_dangling) and has_datum:
            citable_blocks += 1

    return {
        "total_words": len(all_words),
        "candidate_blocks": len(blocks),
        "rag_chunk_count": len(chunks),
        "chunk_size_words": chunk_words,
        "entity": entity or None,
        "entity_anchored_chunk_pct": entity_anchored,
        "unanchored_chunks": unanchored_chunks[:10],
        "citable_40_60w_blocks": citable_blocks,
        "dangling_opener_blocks": len(dangling_blocks),
        "dangling_examples": dangling_blocks[:5],
    }


def main():
    parser = argparse.ArgumentParser(description="Check 2027 RAG-window entity anchoring and citable answer blocks.")
    parser.add_argument("target", type=Path, help="Local HTML or Markdown file")
    parser.add_argument("--entity", default="", help="Primary entity/brand/topic name")
    parser.add_argument("--chunk-words", type=int, default=180)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.target.exists():
        sys.exit(f"ERR: File not found: {args.target}")

    text = args.target.read_text(encoding="utf-8", errors="replace")
    is_html = args.target.suffix.lower() in (".html", ".htm")
    report = analyze(text, is_html=is_html, entity=args.entity, chunk_words=args.chunk_words)

    if args.json:
        print(json.dumps(report, indent=2))
        return

    ent_str = f"{report['entity_anchored_chunk_pct']}%" if report["entity_anchored_chunk_pct"] is not None else "n/a (pass --entity)"
    print(
        f"[RAG CHECK] words={report['total_words']} chunks={report['rag_chunk_count']} | "
        f"entity_anchored={ent_str} | citable_40_60w_blocks={report['citable_40_60w_blocks']} | "
        f"dangling_openers={report['dangling_opener_blocks']}"
    )


if __name__ == "__main__":
    main()
