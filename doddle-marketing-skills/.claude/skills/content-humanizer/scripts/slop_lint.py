#!/usr/bin/env python3
"""Deterministic AI-slop, cadence, and fact-preservation linter for 2027 content.

Stdlib only — zero external dependencies.

Usage:
  python3 scripts/slop_lint.py <draft.md> [--json]
  python3 scripts/slop_lint.py <rewritten.md> --compare <original.md> [--json]
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Dict, List, Set

LEXICAL_TELLS = [
    r"\bdelve(?:s|d|ing)?\b",
    r"\btapestry\b",
    r"\bin today'?s fast-paced\b",
    r"\bin the ever-evolving\b",
    r"\bit(?:'s| is) important to note\b",
    r"\bit(?:'s| is) worth noting\b",
    r"\bgame[- ]changer\b",
    r"\bunlock(?:s|ed|ing)? the power\b",
    r"\bleverage(?:s|d|ing)?\b",
    r"\bseamlessly\b",
    r"\bholistic\b",
    r"\bnavigate the (?:complex )?landscape\b",
    r"\blet'?s dive (?:right )?in\b",
    r"\btestament to\b",
    r"\bpivotal\b",
    r"\bparamount\b",
    r"\bsynerg(?:y|istic)\b",
    r"\bcutting[- ]edge\b",
    r"\brobust\b",
    r"\btransformative\b",
    r"\bdeep dive\b",
    r"\bin conclusion\b",
    r"\bto summarize\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\brealm of\b",
    r"\bembark on\b",
]

SYNTACTIC_PATTERNS = [
    ("binary_contrast", r"\b(?:it(?:'s| is) not (?:just )?about|not only .{3,40} but also|doesn'?t just .{3,40}[;—-] it)\b"),
    ("throat_clearing", r"^(?:in this (?:article|guide|post)|welcome to|whether you(?:'re| are) a)\b"),
    ("filler_opener", r"^(?:when it comes to|at the end of the day|in a world where)\b"),
]

VAGUE_SUPERLATIVES = re.compile(
    r"\b(?:significantly (?:improves?|increases?|reduces?|boosts?)|dramatically (?:improves?|increases?|reduces?)|"
    r"industry[- ]leading|best[- ]in[- ]class|unparalleled|proven to|skyrocket(?:s|ed|ing)?|revolutioniz(?:e|es|ed|ing))\b",
    re.I,
)

FACT_NUM_RE = re.compile(r"(?:\$|€|£|₹)?\b\d+(?:[.,]\d+)?%?(?:\s*(?:ms|s|x|k|m|b|kb|mb|gb|days?|months?|years?))?\b", re.I)
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")


def _strip_frontmatter_and_code(text: str) -> str:
    text = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|\Z)", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return text


def _extract_sentences(prose: str) -> List[str]:
    lines = []
    for ln in prose.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("|") or s.startswith(">"):
            continue
        s = re.sub(r"^[-*+]\s+", "", s)
        s = re.sub(r"^\d+\.\s+", "", s)
        lines.append(s)
    joined = " ".join(lines)
    raw = re.split(r"(?<=[.!?])\s+", joined)
    return [s.strip() for s in raw if len(s.split()) >= 2]


def _extract_facts(text: str) -> Dict[str, Set[str]]:
    clean = _strip_frontmatter_and_code(text)
    nums = {m.group(0).lower() for m in FACT_NUM_RE.finditer(clean) if len(m.group(0)) >= 2 or "%" in m.group(0)}
    urls = {m.group(0).rstrip(".,;:") for m in URL_RE.finditer(clean)}
    return {"numbers": nums, "urls": urls}


def lint_text(text: str) -> Dict:
    clean = _strip_frontmatter_and_code(text)
    lines = clean.splitlines()
    words = re.findall(r"\b\w+\b", clean)
    word_count = len(words)

    lexical_hits = []
    syntactic_hits = []
    vague_claims = []

    bold_bullet_streak = 0
    max_bold_streak = 0

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            bold_bullet_streak = 0
            continue

        # Bold lead-in bullet streak check
        if re.match(r"^[-*+]\s+\*\*[^*]+\*\*\s*[:—-]", stripped):
            bold_bullet_streak += 1
            max_bold_streak = max(max_bold_streak, bold_bullet_streak)
        else:
            bold_bullet_streak = 0

        for pat in LEXICAL_TELLS:
            for m in re.finditer(pat, stripped, re.I):
                lexical_hits.append({"line": idx, "phrase": m.group(0)})

        for label, pat in SYNTACTIC_PATTERNS:
            for m in re.finditer(pat, stripped, re.I):
                syntactic_hits.append({"line": idx, "type": label, "match": m.group(0)})

        if VAGUE_SUPERLATIVES.search(stripped) and not re.search(r"\d|https?://", stripped):
            vague_claims.append({"line": idx, "excerpt": stripped[:120]})

    if max_bold_streak >= 4:
        syntactic_hits.append(
            {"line": 0, "type": "bold_bullet_streak", "match": f"{max_bold_streak} consecutive bold-label bullets"}
        )

    em_dashes = clean.count("—") + clean.count(" -- ")
    em_dash_per_100 = round((em_dashes / word_count) * 100, 2) if word_count else 0.0
    if word_count >= 100 and em_dash_per_100 > 1.5:
        syntactic_hits.append(
            {"line": 0, "type": "em_dash_overuse", "match": f"{em_dashes} em-dashes ({em_dash_per_100}/100 words)"}
        )

    sentences = _extract_sentences(clean)
    lengths = [len(s.split()) for s in sentences]
    if len(lengths) >= 2:
        mean_len = sum(lengths) / len(lengths)
        variance = sum((x - mean_len) ** 2 for x in lengths) / len(lengths)
        std_len = math.sqrt(variance)
    else:
        mean_len = float(lengths[0]) if lengths else 0.0
        std_len = 0.0

    # Composite slop score (0 = clean human, 100 = heavy AI slop)
    score = 0
    score += min(45, len(lexical_hits) * 6)
    score += min(30, len(syntactic_hits) * 8)
    score += min(15, len(vague_claims) * 5)
    if len(lengths) >= 6 and std_len < 5.0:
        score += 10
    score = min(100, score)

    tier = "Human-grade" if score <= 15 else ("Needs polish" if score <= 35 else "AI slop")
    return {
        "word_count": word_count,
        "sentence_count": len(lengths),
        "avg_sentence_words": round(mean_len, 1),
        "burstiness_std": round(std_len, 2),
        "em_dash_per_100_words": em_dash_per_100,
        "slop_score": score,
        "tier": tier,
        "lexical_hits": lexical_hits,
        "syntactic_hits": syntactic_hits,
        "vague_claims": vague_claims,
    }


def compare_facts(original_text: str, rewritten_text: str) -> Dict:
    orig = _extract_facts(original_text)
    rew = _extract_facts(rewritten_text)
    dropped_nums = sorted(orig["numbers"] - rew["numbers"])
    dropped_urls = sorted(orig["urls"] - rew["urls"])
    return {
        "dropped_numbers": dropped_nums,
        "dropped_urls": dropped_urls,
        "dropped_facts": dropped_nums + dropped_urls,
    }


def main():
    parser = argparse.ArgumentParser(description="Deterministic AI-slop and fact-preservation linter.")
    parser.add_argument("target", type=Path, help="Markdown or text file to lint")
    parser.add_argument("--compare", type=Path, default=None, help="Original draft to check fact preservation against")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.target.exists():
        sys.exit(f"ERR: File not found: {args.target}")

    text = args.target.read_text(encoding="utf-8")
    result = lint_text(text)

    if args.compare:
        if not args.compare.exists():
            sys.exit(f"ERR: Compare file not found: {args.compare}")
        orig_text = args.compare.read_text(encoding="utf-8")
        result["baseline_slop_score"] = lint_text(orig_text)["slop_score"]
        result.update(compare_facts(orig_text, text))

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print(
        f"[{result['tier']}] slop_score={result['slop_score']}/100 | "
        f"burstiness_std={result['burstiness_std']} | "
        f"words={result['word_count']} | "
        f"lexical={len(result['lexical_hits'])} syntactic={len(result['syntactic_hits'])} vague={len(result['vague_claims'])}"
    )
    for h in result["lexical_hits"][:10]:
        print(f"  LEX line {h['line']}: {h['phrase']}")
    for h in result["syntactic_hits"][:10]:
        print(f"  SYN line {h['line']} ({h['type']}): {h['match']}")
    for v in result["vague_claims"][:10]:
        print(f"  VAGUE line {v['line']}: {v['excerpt']}")
    if args.compare:
        print(
            f"  COMPARE: baseline={result['baseline_slop_score']} -> now={result['slop_score']} | "
            f"dropped_facts={len(result['dropped_facts'])}"
        )


if __name__ == "__main__":
    main()
