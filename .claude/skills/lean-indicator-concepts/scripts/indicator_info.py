#!/usr/bin/env python3
"""Gather LEAN implementation facts for a technical indicator or candlestick pattern.

Usage (run from the LEAN repo root):
  python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py RSI
  python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py BollingerBands "keltner" Doji
  python3 .claude/skills/lean-indicator-concepts/scripts/indicator_info.py --list

Accepts a helper name (RSI, BB), a class name (RelativeStrengthIndex), or words from the name
("relative strength"). Prints: category and story from the catalog, class file and base class,
helper method signatures (with defaults), constructor signatures, warm-up period, unit test and
reference-data file, and the official docs page (local path and website URL).
"""
import glob
import os
import re
import sys
from pathlib import Path

LEAN_ROOT = Path(__file__).resolve().parents[4]
SKILL_DIR = Path(__file__).resolve().parents[1]
DOCS_ROOT = Path(os.environ.get("LEAN_DOCS_DIR", LEAN_ROOT.parent / "Documentation")).resolve()
SUPPORTED = DOCS_ROOT / "03 Writing Algorithms" / "28 Indicators" / "01 Supported Indicators"
DOCS_URL = "https://www.quantconnect.com/docs/v2/"
HELPER_FILES = {"indicator": "Algorithm/QCAlgorithm.Indicators.cs", "candle": "Algorithm/CandlestickPatterns.cs"}

os.chdir(LEAN_ROOT)


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def docs_url(rel_path):
    parts = Path(rel_path).parts
    slug = "/".join(p.split(" ", 1)[1] if p.split(" ")[0].isdigit() else p for p in parts)
    return DOCS_URL + slug.lower().replace(" ", "-")


def collect_classes():
    classes = {}
    for f in sorted(glob.glob("Indicators/*.cs") + glob.glob("Indicators/CandlestickPatterns/*.cs")):
        text = read(f)
        for m in re.finditer(r"^\s{4}public\s+((?:(?:abstract|sealed|static|partial)\s+)*)class\s+(\w+)(<[^>]+>)?\s*(?::\s*([^\n{]+))?", text, re.M):
            name = m.group(2)
            if "abstract" in m.group(1) or "static" in m.group(1) or name in classes:
                continue
            classes[name] = {"file": f, "line": line_of(text, m.start()), "base": (m.group(4) or "").strip(),
                             "candle": "CandlestickPatterns" in f}
    return classes


def collect_helpers():
    helpers = {}
    for f in HELPER_FILES.values():
        text = read(f)
        for m in re.finditer(r"^\s+public\s+(\w+)(?:<[^>]+>)?\s+(\w+)\s*\(([^)]*)\)", text, re.M):
            ret, meth, args = m.groups()
            helpers.setdefault(ret, []).append((meth, args.strip(), f, line_of(text, m.start())))
    return helpers


def collect_docs():
    pages = {}
    if not SUPPORTED.is_dir():
        return pages
    for intro in SUPPORTED.rglob("01 Introduction.html"):
        m = re.search(r"Indicators/(?:CandlestickPatterns/)?(\w+)\.cs", read(intro))
        if m:
            pages.setdefault(m.group(1), intro.parent)
    return pages


def collect_catalog():
    rows = {}
    catalog = SKILL_DIR / "references" / "catalog.md"
    if not catalog.exists():
        return rows
    section = ""
    for line in read(catalog).splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and "`" in cells[1] and not set(cells[0]) <= set("-: "):
            for cls in re.findall(r"`(\w+)`", cells[1]):
                rows[cls] = {"section": section, "helper": cells[0], "story": cells[2], "peers": cells[3]}
    return rows


def resolve(query, classes, helpers):
    q = query.strip()
    if q in classes:
        return [q]
    by_helper = [c for c, hs in helpers.items() if c in classes and any(h[0].lower() == q.lower() for h in hs)]
    if by_helper:
        return by_helper
    ci = [c for c in classes if c.lower() == q.lower()]
    if ci:
        return ci
    words = re.findall(r"[a-z0-9]+", q.lower())
    split = {c: " ".join(re.findall(r"[A-Z][a-z0-9]*|[0-9]+", c)).lower() for c in classes}
    return [c for c in classes if all(w in split[c] for w in words)][:8]


def warmup(text):
    m = re.search(r"WarmUpPeriod\s*=>\s*([^;]+);", text)
    if m:
        return m.group(1).strip()
    m = re.search(r"WarmUpPeriod\s*=\s*([^;]+);", text)
    return m.group(1).strip() if m else None


def tests_for(name):
    out = []
    for f in sorted(glob.glob(f"Tests/Indicators/**/{name}Tests.cs", recursive=True)):
        text = read(f)
        data = re.search(r'TestFileName\s*=>\s*"([^"]+)"', text)
        col = re.search(r'TestColumnName\s*=>\s*"([^"]+)"', text)
        out.append((f, data.group(1) if data else None, col.group(1) if col else None))
    return out


def show(name, classes, helpers, docs, catalog):
    info = classes[name]
    text = read(info["file"])
    print(f"=== {name}  ({'candlestick pattern' if info['candle'] else 'indicator'})")
    row = catalog.get(name)
    if row:
        print(f"Category:  {row['section']}")
        print(f"Story:     {row['story']}")
        print(f"Compare:   {row['peers']}")
    print(f"Class:     {info['file']}:{info['line']}  : {info['base']}")
    for meth, args, f, line in helpers.get(name, [])[:4]:
        print(f"Helper:    {meth}({' '.join(args.split())})  [{f}:{line}]")
    for m in list(re.finditer(rf"^\s+public\s+{name}\s*\(([^)]*)\)", text, re.M))[:3]:
        print(f"Ctor:      {name}({' '.join(m.group(1).split())})  [{info['file']}:{line_of(text, m.start())}]")
    wu = warmup(text)
    if wu:
        print(f"WarmUp:    {wu}")
    for f, data, col in tests_for(name):
        ref = (f"  reference data: Tests/TestData/{data}" + (f" (column '{col}')" if col else "")) if data else ""
        print(f"Test:      {f}{ref}")
        print(f"           run: dotnet test Tests/QuantConnect.Tests.csproj --filter \"FullyQualifiedName~QuantConnect.Tests.Indicators.{name}Tests\"")
    page = docs.get(Path(info["file"]).stem)
    if page:
        print(f"Docs:      {docs_url(page.relative_to(DOCS_ROOT))}")
        print(f"           local: {page}")
    print()


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    classes, helpers, docs, catalog = collect_classes(), collect_helpers(), collect_docs(), collect_catalog()
    if args == ["--list"]:
        for c in sorted(classes):
            hs = ",".join(sorted({h[0] for h in helpers.get(c, [])}))
            print(f"{c:45s} {hs:22s} {catalog.get(c, {}).get('section', '-')}")
        return
    for q in args:
        hits = resolve(q, classes, helpers)
        if not hits:
            print(f"=== {q}: no indicator found. Try --list.\n")
        elif len(hits) > 1 and q not in classes and not any(h[0].lower() == q.lower() for c in hits for h in helpers.get(c, [])):
            print(f"=== {q}: several matches: {', '.join(hits)}\n")
        else:
            for name in hits:
                show(name, classes, helpers, docs, catalog)


if __name__ == "__main__":
    main()
