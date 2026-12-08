#!/usr/bin/env python3
"""Validate all relative Markdown links/images and scan the repository for personal paths or secrets."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SECRET_PATTERNS = [
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub personal access token"),
    (r"github_pat_[A-Za-z0-9_]{20,}", "GitHub fine-grained access token"),
    (r"sk-[A-Za-z0-9]{20,}", "API secret key"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"-----BEGIN [A-Z ]+ PRIVATE KEY-----", "Private key block"),
    (r"/home/[A-Za-z0-9_.-]+", "Hardcoded Linux home path"),
    (r"/Users/[A-Za-z0-9_.-]+", "Hardcoded macOS home path"),
    (r"/srv/[A-Za-z0-9_.-]+", "Hardcoded host /srv path"),
    (
        r"<(?:effort-[ab]-workspace|upstream-formalgen|venv|uv-cache|lean-lake-cache|ccx-2\.23)>",
        "Unsanitized host placeholder tag",
    ),
]
TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".lean", ".txt", ".lock", ".html", ".log"}


def check_links() -> list[str]:
    errors = []
    md_files = [
        p
        for p in sorted(ROOT.rglob("*.md"))
        if not any(part in (".git", ".work", ".venv") for part in p.parts)
    ]
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(text):
            raw_target = match.group(1).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = raw_target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (md.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {md.relative_to(ROOT)}: ({raw_target})")
    return errors


def check_hygiene() -> list[str]:
    issues = []
    self_path = Path(__file__).resolve()
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.parts or ".work" in path.parts or ".venv" in path.parts:
            continue
        if not path.is_file() or path.resolve() == self_path:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in ("LICENSE", ".gitignore"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat, label in SECRET_PATTERNS:
            if re.search(pat, text):
                issues.append(f"{label} found in {path.relative_to(ROOT)}")
    return issues


def main() -> None:
    link_errors = check_links()
    hygiene_issues = check_hygiene()
    if link_errors:
        print("LINK ERRORS:")
        for e in link_errors:
            print("  -", e)
    if hygiene_issues:
        print("HYGIENE ISSUES:")
        for h in hygiene_issues:
            print("  -", h)
    if link_errors or hygiene_issues:
        sys.exit(1)
    print("ALL MARKDOWN LINKS VALID AND HYGIENE SCAN CLEAN (0 secrets, 0 personal paths, 0 broken links).")


if __name__ == "__main__":
    main()
