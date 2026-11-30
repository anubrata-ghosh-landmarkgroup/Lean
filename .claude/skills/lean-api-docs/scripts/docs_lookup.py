#!/usr/bin/env python3
"""Find official QuantConnect documentation for a LEAN topic, docs path, or API type.

Usage (run from the LEAN repo root):
  python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py search custom indicator
  python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py search "trade fills" --lang python
  python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py url "03 Writing Algorithms/28 Indicators/07 Custom Indicators/02 Define Indicators.html"
  python3 .claude/skills/lean-api-docs/scripts/docs_lookup.py type SimpleMovingAverage IDataQueueHandler OrderType

The Documentation clone is located with $LEAN_DOCS_DIR, falling back to a sibling folder
named "Documentation" next to the LEAN repo.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

LEAN_ROOT = Path(__file__).resolve().parents[4]
DOCS_ROOT = Path(os.environ.get("LEAN_DOCS_DIR", LEAN_ROOT.parent / "Documentation")).resolve()
DOCS_URL = "https://www.quantconnect.com/docs/v2/"
CLASS_REF = "https://www.lean.io/docs/v2/lean-engine/class-reference/"
# Published documentation books; 07 Meta, 08 Drafts, and the home pages are not user-facing docs.
BOOKS = ("01 Cloud Platform", "02 Local Platform", "03 Writing Algorithms",
         "04 Research Environment", "05 Lean CLI", "06 LEAN Engine")
SOURCE_DIRS = ("Common", "Algorithm", "Algorithm.Framework", "Indicators", "Engine", "Brokerages",
               "Logging", "Configuration", "Messaging", "Queues", "Api", "AlgorithmFactory",
               "Research", "Optimizer", "Compression", "ToolBox", "Report")
STOP_WORDS = {"a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "how", "do", "i", "is", "with", "my"}


def strip_number(part):
    head, _, rest = part.partition(" ")
    return rest.strip() if head.isdigit() and rest else part


def docs_url(rel_path):
    """Folder or page-file path (relative to the docs root) -> website URL with optional #anchor."""
    parts = Path(rel_path).parts
    anchor = ""
    if parts and Path(parts[-1]).suffix in (".html", ".php"):
        stem = Path(parts[-1]).stem
        parts = parts[:-1]
        if stem not in ("00",):
            anchor = "#" + stem.replace(" ", "-")
    slug = "/".join(strip_number(p) for p in parts).lower().replace(" ", "-")
    return DOCS_URL + slug + anchor


def read_metadata(folder):
    try:
        values = json.loads((folder / "metadata.json").read_text(encoding="utf-8")).get("values", {})
        return values.get("description", ""), values.get("keywords", "")
    except (OSError, ValueError, AttributeError):
        return "", ""


def sections(folder):
    return sorted(p.name for p in folder.iterdir()
                  if p.suffix in (".html", ".php") and p.stem != "00" and p.is_file())


def search(terms, limit, lang):
    words = [w for w in re.findall(r"[a-z0-9]+", " ".join(terms).lower()) if w not in STOP_WORDS]
    if not words:
        sys.exit("Give at least one meaningful search word.")
    phrase = " ".join(words)
    results = []
    for book in BOOKS:
        for folder, _, files in os.walk(DOCS_ROOT / book):
            folder = Path(folder)
            if "metadata.json" not in files:
                continue
            rel = folder.relative_to(DOCS_ROOT)
            path_text = " ".join(strip_number(p) for p in rel.parts).lower()
            leaf = strip_number(rel.parts[-1]).lower()
            description, keywords = read_metadata(folder)
            description, keywords = description.lower(), keywords.lower()
            score = 0
            for w in words:
                hit = re.compile(r"\b" + re.escape(w)).search
                score += 4 * bool(hit(leaf)) + 2 * bool(hit(path_text)) + 2 * bool(hit(keywords)) + bool(hit(description))
            everything = f"{path_text} {keywords} {description}"
            if not all(re.search(r"\b" + re.escape(w), everything) for w in words):
                score //= 3
            score += 6 * (phrase in leaf) + 3 * (phrase in keywords)
            if score:
                results.append((score, -len(rel.parts), str(rel), folder, description))
    results.sort(reverse=True)

    print(f"Docs root: {DOCS_ROOT}\n")
    if not results:
        print("No documentation pages matched. Try fewer or broader words.")
    for score, _, rel, folder, description in results[:limit]:
        print(f"* {rel}")
        print(f"  web:   {docs_url(rel)}")
        print(f"  local: {folder}")
        if description:
            print(f"  about: {description[:160]}")
        for name in sections(folder)[:12]:
            print(f"    - {name}  ->  {docs_url(os.path.join(rel, name))}")
        print()

    skills_dir = DOCS_ROOT / "skills" / lang
    if skills_dir.is_dir():
        hits = []
        for skill in skills_dir.rglob("SKILL.md"):
            head = skill.read_text(encoding="utf-8", errors="ignore")[:1500].lower()
            score = sum(head.count(w) for w in words)
            if score:
                hits.append((score, skill))
        if hits:
            print(f"Algorithm-writing skills from the docs repo ({lang}):")
            for _, skill in sorted(hits, reverse=True)[:5]:
                print(f"  - {skill}")


def includes(file_path):
    """Resources/ files a page pulls in through PHP includes (where most page content lives)."""
    text = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    return [DOCS_ROOT / "Resources" / m.lstrip("/")
            for m in re.findall(r'DOCS_RESOURCES\s*\.\s*"([^"]+)"', text)]


def url_command(paths):
    for raw in paths:
        p = Path(raw)
        p = p if p.is_absolute() else DOCS_ROOT / p
        if not p.exists():
            print(f"NOT FOUND: {p}")
            continue
        rel = p.resolve().relative_to(DOCS_ROOT)
        print(f"{rel}\n  web:   {docs_url(rel)}\n  local: {p}")
        files = [p] if p.is_file() else [p / s for s in sections(p)]
        for f in files:
            for inc in includes(f):
                print(f"  includes: {inc}{'' if inc.exists() else '  (missing)'}")


TYPE_RE = r"^(\s*)(?:public|internal)\s+(?:(?:static|abstract|sealed|partial|readonly|unsafe|new)\s+)*(class|interface|struct|enum|record)\s+{name}\b"


def find_type(name):
    pattern = re.compile(TYPE_RE.format(name=re.escape(name)), re.M)
    hits = []
    for top in SOURCE_DIRS:
        for f in (LEAN_ROOT / top).rglob("*.cs"):
            if "/bin/" in str(f) or "/obj/" in str(f):
                continue
            text = f.read_text(encoding="utf-8", errors="ignore")
            m = pattern.search(text)
            if not m:
                continue
            ns = re.search(r"^\s*namespace\s+([\w.]+)", text, re.M)
            line = text.count("\n", 0, m.start()) + 1
            hits.append((f.relative_to(LEAN_ROOT), line, ns.group(1) if ns else "", m.group(2), len(m.group(1).expandtabs(4))))
    return hits


def type_command(names):
    for raw in names:
        name = raw.split("<")[0].split(".")[-1]
        hits = find_type(name)
        if not hits:
            print(f"{raw}: no public declaration found in LEAN source\n")
            continue
        # Partial classes span several files: keep one entry per type, preferring <Name>.cs.
        # Hide nested helper types (e.g. Messages.QCAlgorithm) when a top-level type exists.
        top_level = [h for h in hits if h[4] <= 4]
        hits = top_level or hits
        unique = {}
        for h in sorted(hits, key=lambda h: (h[0].name != f"{name}.cs", str(h[0]))):
            unique.setdefault((h[2], h[3], h[4] > 4), h)
        for path, line, ns, kind, indent in list(unique.values())[:3]:
            full = f"{ns}.{name}" if ns else name
            print(f"{full}  ({kind}, {path}:{line})")
            if indent > 4:
                print("  note: nested type; links point at the containing namespace")
            if kind == "enum" or indent > 4:
                cs = f"{CLASS_REF}cs/namespace{ns.replace('.', '_1_1')}.html"
                py = f"{CLASS_REF}py/{ns.replace('.', '/')}/"
            else:
                doxygen_kind = "class" if kind == "record" else kind
                cs = f"{CLASS_REF}cs/{doxygen_kind}{full.replace('.', '_1_1')}.html"
                py = f"{CLASS_REF}py/{full.replace('.', '/')}/"
            print(f"  C# API:     {cs}")
            print(f"  Python API: {py}")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search", help="find documentation pages for a topic")
    s.add_argument("terms", nargs="+")
    s.add_argument("--limit", type=int, default=6)
    s.add_argument("--lang", choices=("python", "csharp"), default="csharp")
    u = sub.add_parser("url", help="convert docs paths to website URLs")
    u.add_argument("paths", nargs="+")
    t = sub.add_parser("type", help="API reference links for LEAN types")
    t.add_argument("names", nargs="+")
    args = parser.parse_args()

    if args.command != "type" and not DOCS_ROOT.is_dir():
        sys.exit(f"Documentation clone not found at {DOCS_ROOT}. Set LEAN_DOCS_DIR to its folder.")
    if args.command == "search":
        search(args.terms, args.limit, args.lang)
    elif args.command == "url":
        url_command(args.paths)
    else:
        type_command(args.names)


if __name__ == "__main__":
    main()
