#!/usr/bin/env python3
"""
Automated redline auditor for university engineering/physics lab reports (.docx).

Usage:
    python audit_docx.py <path-to-report.docx>

Checks:
    1. Meta-commentary references (e.g., "对应讲义", "按讲义", "对应教程").
    2. Parenthetical explanations in figure captions (e.g., "图 1  xxx（yyy）").
    3. Raw Unicode subscript/superscript characters in body text (e.g., R₁, C₁).
    4. Unexpected nested tables inside outer-frame body cells.
    5. Summary counts of embedded images and native Word oMath equations.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from docx import Document

META_PATTERN = re.compile(r"(对应讲义|按讲义|对应教程|按教程|讲义原图|采用.*课件原图)")
CAPTION_PAREN_PATTERN = re.compile(r"^图\s*\d+.*[（(].+[）)]\s*$")
UNICODE_SUBSUP_PATTERN = re.compile(r"[₀₁₂₃₄₅₆₇₈₉ₐₑₒₓₕₖₗₘₙₚₛₜ⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ]")


def collect_paragraphs(doc: Document):
    """Yield (location_tag, text) for all body and table paragraphs."""
    for idx, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            yield f"Body P{idx}", t
    for ti, tbl in enumerate(doc.tables):
        seen = set()
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                cid = id(cell._tc)
                if cid in seen:
                    continue
                seen.add(cid)
                for pi, p in enumerate(cell.paragraphs):
                    t = p.text.strip()
                    if t:
                        yield f"Table{ti} R{ri}C{ci} P{pi}", t


def audit(docx_path: Path) -> int:
    if not docx_path.exists():
        print(f"[ERROR] File not found: {docx_path}")
        return 2

    doc = Document(str(docx_path))
    xml = doc.element.xml
    img_count = xml.count("a:blip")
    omath_count = xml.count("m:oMath")

    meta_hits = []
    caption_hits = []
    unicode_hits = []
    nested_tables = []

    for loc, text in collect_paragraphs(doc):
        if META_PATTERN.search(text):
            meta_hits.append((loc, text))
        if len(text) <= 80 and CAPTION_PAREN_PATTERN.match(text):
            caption_hits.append((loc, text))
        if UNICODE_SUBSUP_PATTERN.search(text):
            # Ignore scientific notation like 10⁻⁸ if inside non-formula plain text only as warning
            unicode_hits.append((loc, text))

    for ti, tbl in enumerate(doc.tables):
        # Check body cell (typically R0C0 of outer frame table) for unexpected nested tables
        if len(tbl.columns) == 1 and len(tbl.rows) >= 2:
            c0 = tbl.rows[0].cells[0]
            if len(c0.tables) > 0:
                nested_tables.append((f"Table{ti} R0C0", len(c0.tables)))

    print(f"=== Lab Report Audit: {docx_path.name} ===")
    print(f"Images: {img_count} | Native oMath tags: {omath_count} | Top-level tables: {len(doc.tables)}")
    print("-" * 60)

    issues = 0

    if meta_hits:
        issues += len(meta_hits)
        print(f"[FAIL] Meta-commentary found ({len(meta_hits)}):")
        for loc, t in meta_hits:
            print(f"  - {loc}: {t[:90]}")
    else:
        print("[PASS] No meta-commentary (对应讲义/教程/课件原图).")

    if caption_hits:
        issues += len(caption_hits)
        print(f"[FAIL] Parenthetical figure captions found ({len(caption_hits)}):")
        for loc, t in caption_hits:
            print(f"  - {loc}: {t}")
    else:
        print("[PASS] All figure captions are clean (no parenthetical explanations).")

    if nested_tables:
        issues += len(nested_tables)
        print(f"[FAIL] Unexpected nested tables in body frame ({len(nested_tables)}):")
        for loc, cnt in nested_tables:
            print(f"  - {loc}: {cnt} nested table(s)")
    else:
        print("[PASS] No unexpected nested tables in outer body frame.")

    if unicode_hits:
        print(f"[WARN] Raw Unicode sub/superscripts found ({len(unicode_hits)}) — prefer plain ASCII or oMath:")
        for loc, t in unicode_hits[:10]:
            print(f"  - {loc}: {t[:90]}")
    else:
        print("[PASS] No raw Unicode sub/superscripts.")

    print("-" * 60)
    print(f"Audit finished: {issues} hard error(s), {len(unicode_hits)} warning(s).")
    return 1 if issues > 0 else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python audit_docx.py <path-to-report.docx>")
        sys.exit(2)
    sys.exit(audit(Path(sys.argv[1])))
