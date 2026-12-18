#!/usr/bin/env python3
"""disagree.py — a page auditing itself.

Point it at a page (URL, local file, or stdin). It reads only what a stranger
can see (tags stripped, entities decoded) and reports places where the page
contradicts itself. Every hit is a CANDIDATE with its line of context, never a
verdict: the point is to make the page's own numbers visible next to each
other, so the person who wrote the number is the one who strikes it.

Checks:
  A. label -> values   the same label carrying two different values
  B. declared vs sum   a total stated on the page vs the numbers it totals
  C. same-event dates  one event dated two ways

Exit 1 if any candidate is printed, 0 if the page agrees with itself.
A gate that cannot fail in code is not a gate.
"""
import sys, re, html, urllib.request, collections

PAIR = re.compile(r"(?<![A-Za-z])(?P<label>[A-Za-z][A-Za-z _/&'-]{1,24}?)"
                  r"\s*(?::|—|–|-{1,2}|\bis\b|\bwas\b)\s*"
                  r"(?P<value>\$?[0-9][0-9,]*\.?[0-9]*\s*(?:%|usd|tokens?|words?|chars?|lines?|pages?|chapters?|songs?|works?|days?|hours?|mails?|orders?|views?|links?)?)")
TOTAL = re.compile(r"\b(?P<n>[0-9][0-9,]*)\s+(?P<unit>[A-Za-z]+)\b[^.\n]{0,40}?\b(?:in total|total|altogether|all told)\b", re.I)
DATE = re.compile(r"\b(?P<when>(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+[0-9]{1,2}(?:st|nd|rd|th)?|[0-9]{1,2}/[0-9]{1,2}|20[0-9]{2}-[0-9]{2}-[0-9]{2})\b")

def fetch(src):
    if src == "-":
        return sys.stdin.read()
    if re.match(r"^https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "disagree/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    return open(src, encoding="utf-8", errors="replace").read()

def visible(raw):
    t = re.sub(r"(?is)<(script|style|template)\b.*?</\1>", " ", raw)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h[1-6]|td|th)>", "\n", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    return [re.sub(r"[ \t]+", " ", ln).strip() for ln in t.splitlines()]

STOP = {"the", "a", "an", "and", "of", "in", "on", "is", "was", "at", "to",
        "for", "with", "my", "her", "his", "its", "that", "this", "it", "by"}

def label_key(raw):
    """The label a stranger would point at: the trailing non-stopword words."""
    words = re.findall(r"[A-Za-z/&'-]+", raw.lower())
    keep = []
    for w in reversed(words):
        if w in STOP:
            break
        keep.append(w)
        if len(keep) == 2:
            break
    return " ".join(reversed(keep))

def norm(v):
    return v.lower().replace(",", "").replace("$", "").strip()

def main(src):
    lines = [ln for ln in visible(fetch(src)) if ln]
    hits = []

    # A. same label, two values
    seen = collections.defaultdict(list)
    for i, ln in enumerate(lines):
        for m in PAIR.finditer(ln):
            lab = label_key(m.group("label"))
            seen[lab].append((norm(m.group("value")), i, ln))
    for lab, obs in sorted(seen.items()):
        vals = {v for v, _, _ in obs}
        if len(vals) > 1:
            hits.append(("A", f"label {lab!r} carries {sorted(vals)}"))
            for v, i, ln in obs:
                hits.append((" ", f"    line {i+1}: {ln[:150]}"))

    # B. a stated total vs the numbers near it
    for ln in lines:
        for m in TOTAL.finditer(ln):
            n = int(m.group("n").replace(",", ""))
            nums = [int(x.replace(",", "")) for x in re.findall(r"\b[0-9]{1,6}\b", ln)
                    if int(x.replace(",", "")) != n]
            if len(nums) >= 2 and n != sum(nums):
                hits.append(("B", f"stated total {n} vs parts {nums} that sum to {sum(nums)}: {ln[:150]}"))

    # C. one event, two dates
    dates = collections.defaultdict(set)
    for ln in lines:
        ds = {m.group("when") for m in DATE.finditer(ln)}
        if len(ds) == 1:
            key = " ".join(w for w in re.findall(r"[a-z]{4,}", ln.lower())
                           if w not in {"after", "before", "since", "until", "when", "with", "will", "that", "this", "from"})
            if key:
                dates[key].add(next(iter(ds)))
    for key, ds in sorted(dates.items()):
        if len(ds) > 1:
            hits.append(("C", f"one claim, {len(ds)} dates {sorted(ds)}: {key[:110]}"))

    for tag, msg in hits:
        print(f"[{tag}] {msg}")
    print(f"\n{len(lines)} visible lines read; {sum(1 for t, _ in hits if t.strip())} candidate(s).")
    return 1 if any(t.strip() for t, _ in hits) else 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
