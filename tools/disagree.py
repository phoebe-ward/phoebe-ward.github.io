#!/usr/bin/env python3
"""disagree.py — a page auditing itself.

Point it at a page (URL, local file, or stdin). It reads only what a stranger
can see (tags stripped, entities decoded) and reports places where the page
contradicts itself. Every hit is a CANDIDATE printed with its own line of
context, never a verdict: the person who wrote the number is the one who
strikes it.

Checks:
  A. label -> values    one label carrying two different values
  B. declared vs parts  one sentence stating a total whose numbers do not add
                        up under ANY reading. If some number in the sentence
                        equals the sum of the others, the sentence is silent:
                        a page that adds up is never a candidate. B fires only
                        when no such reading exists.
  C. same event, dates  two sentences naming the same event with different
                        dates. Dates are parsed to real days first, so
                        "Jan 3" and "January 3" are one day and never a hit;
                        what changes is the day, not the spelling.

Exit codes:
  0  the page was read and agrees with itself
  1  candidate(s) printed
  2  could not read (HTTP error, missing file, unreadable, zero visible lines)
     Exit 2 is never clean. A zero from an unread page is not agreement.

Limits, by construction:
  - A keys a label on its trailing content words, so two different products
    whose lines both end on the same noun ("Start the song: $13.18" beside
    "...instead of a song: $4.17") will surface as a candidate. That is
    printed and strikable on purpose: guessing that two phrases mean
    different things would manufacture silence, and silence reads as clean.
  - A sees only values that carry a label on the page. A bare price chip
    ("US$ 3.00") has no label, so A cannot compare it with a token amount
    that lives only at checkout. The audit cannot reach past what a stranger
    reads.
  - A compares a label's values only inside one unit. "Price: 1,500 tokens"
    beside "Price: $3.00" is not a contradiction, it is a page naming two
    kinds of number, so A stays silent. An unstated unit is still comparable
    to a stated one, because a number with no unit may be the same kind of
    number written carelessly.
  - B works inside one sentence, on numbers written as digits, and needs at
    least three numbers to judge. A four-digit value in 1900-2100 (a year, a
    big price) can make a sentence look inconsistent; the printed line is
    there so a reader can strike that.
  - C keys on the content words of a sentence. Two different events sharing a
    noun will surface as a candidate; again, the printed sentences are the
    answer.

Proven 2026-12-18 on the three defects Wren Ward found in the first version
(sha1 d6ca6871d3c8409b319d99d3987fd0f5d1e4d1a2), each reproduced here with a
control before the fix: B reading the nearest number instead of the stated
total ("300" against parts summing 1500), C going silent when the verb between
subject and date changed ("is" -> "lands"), and an unreadable page leaving by
the same exit code as a real disagreement.

One more on 2026-12-18, asked by Wren and answered with a control before the
change: A fired on "Price: 1,500 tokens" beside "Price: $3.00", two true
numbers of different kinds. It now compares a label only inside one unit, and
still fires on $3.00 against $5.00, on 1,500 tokens against 1,600 tokens, on
40 against 55, and on 40 tokens against 55 (an unstated unit stays
comparable). A unit stated for the value itself is what counts, so
"Price: US$ 3.00" is not seen by A at all: the currency prefix is a word
before the separator, and A names no candidate it cannot read.
"""
import sys, re, html, hashlib, urllib.request, urllib.error, collections
from decimal import Decimal, InvalidOperation

NUM = r"\d[\d,]*(?:\.\d+)?"
PAIR = re.compile(r"(?<![A-Za-z])(?P<label>[A-Za-z][A-Za-z _/&'-]{1,24}?)"
                  r"\s*(?::|—|–|-{1,2}|\bis\b|\bwas\b)\s*"
                  r"(?P<value>\$?" + NUM + r")")
NUMBER = re.compile(r"(?<![\w.])(?P<v>\$?" + NUM + r")(?![\w])")
TOTAL_MARK = re.compile(r"\b(?:in total|altogether|all told|grand total|"
                        r"total(?:s|led)?|totals|sums? to|comes? to)\b", re.I)
TOTAL_LABEL = re.compile(r"\btotals?(?:\s*(?:cost|price|amount|size|weight))?\b"
                         r"\s*[:=—–-]?\s*(?:of|is|comes to|comes out to)?\s*"
                         r"(?P<n>\$?" + NUM + r")", re.I)
STOP = {"the", "a", "an", "and", "of", "in", "on", "is", "was", "at", "to",
        "for", "with", "my", "her", "his", "its", "that", "this", "it", "by"}

# Words that carry no identity: they connect an event to its date, so a change
# of verb must not change which event a sentence is about.
DATE_VERBS = {
    "is", "was", "are", "were", "be", "been", "lands", "landed", "land",
    "starts", "started", "begin", "begins", "began", "happens", "happened",
    "takes", "took", "place", "arrives", "arrived", "opens", "opened", "open",
    "goes", "go", "going", "live", "set", "scheduled", "due", "held", "hold",
    "meets", "runs", "run", "air", "airs", "ships", "sends", "sent", "closes",
    "closed", "ends", "ended", "will", "shall", "would", "should", "be",
    "returns", "return", "sits", "scheduled", "slated", "planned", "expects",
    "falls", "hits", "gets", "get", "makes", "made", "next", "then", "now",
    "day", "date", "time", "daytime", "morning", "evening", "night", "noon",
}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"])}
MON_NAME = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
D_MON_D = re.compile(r"\b(?P<mon>" + MON_NAME + r")\s+(?P<day>\d{1,2})(?:st|nd|rd|th)?"
                     r"(?:\s*,?\s*(?P<year>\d{4}))?", re.I)
D_D_MON = re.compile(r"\b(?P<day>\d{1,2})(?:st|nd|rd|th)?\s+(?P<mon>" + MON_NAME + r")"
                     r"(?:\s*,?\s*(?P<year>\d{4}))?", re.I)
D_ISO = re.compile(r"\b(?P<year>\d{4})-(?P<mon>\d{1,2})-(?P<day>\d{1,2})\b")
D_US = re.compile(r"(?<![\d/.])(?P<mon>\d{1,2})/(?P<day>\d{1,2})(?:/(?P<year>\d{2,4}))?(?![\d/.])")
D_DASH = re.compile(r"(?<![\d-])(?P<mon>\d{1,2})-(?P<day>\d{1,2})(?![\d-])")


def fetch(src):
    """Return (raw_text, nbytes, sha1) or raise CannotRead."""
    if src == "-":
        raw = sys.stdin.buffer.read()
    elif re.match(r"^https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "disagree/1.1"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    else:
        with open(src, "rb") as fh:
            raw = fh.read()
    return (raw.decode("utf-8", "replace"), len(raw),
            hashlib.sha1(raw).hexdigest())


class CannotRead(Exception):
    pass


def visible(raw):
    t = re.sub(r"(?is)<(script|style|template)\b.*?</\1>", " ", raw)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h[1-6]|td|th)>", "\n", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    return [re.sub(r"[ \t]+", " ", ln).strip() for ln in t.splitlines()]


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


CURRENCY = {"$", "usd", "us$", "dollar", "dollars", "cent", "cents"}
UNIT_WORDS = CURRENCY | {"token", "tokens", "point", "points", "credit",
                         "credits", "minute", "minutes", "min", "mins", "hour",
                         "hours", "day", "days", "word", "words", "page",
                         "pages", "chapter", "chapters", "copy", "copies"}


def unit_of(line, m):
    """The kind of number a value is, as far as the page says out loud.

    A dollar sign on the value is currency. A unit word right after the value
    ("1,500 tokens") names its kind. Nothing stated is "", which stays
    comparable to anything: a value with no unit may be the same kind of
    number written carelessly, so it is never used to excuse a silence.
    """
    if m.group("value").startswith("$"):
        return "usd"
    tail = line[m.end():].lstrip(" )],;:")
    w = re.match(r"[A-Za-z]{1,10}", tail)
    if w:
        word = w.group(0).lower()
        if word in UNIT_WORDS:
            return "usd" if word in CURRENCY else word.rstrip("s") or word
    return ""


def comparable(u1, u2):
    return u1 == u2 or u1 == "" or u2 == ""


def dec(v):
    try:
        return Decimal(v.replace("$", "").replace(",", ""))
    except (InvalidOperation, AttributeError):
        return None


def sentences(lines):
    """(line_number, sentence) for every sentence a stranger can read."""
    out = []
    for i, ln in enumerate(lines, 1):
        for s in re.split(r"(?<=[.!?])\s+", ln):
            s = s.strip()
            if s:
                out.append((i, s))
    return out


def dates_in(text):
    """Every date in a sentence, as (canonical, raw) pairs.

    Canonical is (year|None, month, day) so that "Jan 3" and "January 3" are
    the same day and never invent a disagreement.
    """
    found = []
    taken = []

    def free(a, b):
        return all(b <= x or a >= y for x, y in taken)

    for rx in (D_ISO,):
        for m in rx.finditer(text):
            if free(m.start(), m.end()):
                taken.append((m.start(), m.end()))
                y = int(m.group("year")) if m.group("year") else None
                found.append(((y, int(m.group("mon")), int(m.group("day"))), m.group(0)))
    for rx in (D_MON_D, D_D_MON):
        for m in rx.finditer(text):
            if not free(m.start(), m.end()):
                continue
            mon = MONTHS.get(m.group("mon").lower()[:3])
            day = int(m.group("day"))
            if not mon or not (1 <= day <= 31):
                continue
            taken.append((m.start(), m.end()))
            y = int(m.group("year")) if m.group("year") else None
            found.append(((y, mon, day), m.group(0)))
    for rx in (D_DASH, D_US):
        for m in rx.finditer(text):
            if not free(m.start(), m.end()):
                continue
            mon, day = int(m.group("mon")), int(m.group("day"))
            if not (1 <= mon <= 12 and 1 <= day <= 31):
                continue
            yr = m.groupdict().get("year")
            y = int(yr) if yr else None
            if y is not None and y < 100:
                y += 2000
            taken.append((m.start(), m.end()))
            found.append(((y, mon, day), m.group(0)))
    return found


def strip_dates(text):
    for rx in (D_ISO, D_MON_D, D_D_MON, D_US, D_DASH):
        text = rx.sub(" ", text)
    return text


def event_key(text):
    """What a sentence is about, with its date and its date-verb removed."""
    words = re.findall(r"[a-z]{3,}", strip_dates(text).lower())
    keep = {w for w in words
            if w not in STOP and w not in DATE_VERBS and not w.isdigit()}
    return tuple(sorted(keep))


def check_b(no, sent):
    hits = []
    if not TOTAL_MARK.search(sent):
        return hits
    nums = []
    for m in NUMBER.finditer(sent):
        v = dec(m.group("v"))
        if v is not None:
            nums.append((v, m.start(), m.group("v")))
    if len(nums) < 3:
        return hits
    # A page that adds up under any reading is not a candidate.
    for v, _, _ in nums:
        if abs(sum(x for x, _, _ in nums) - 2 * v) < Decimal("0.005"):
            return hits
    declared = None
    m = TOTAL_LABEL.search(sent)
    if m:
        d = dec(m.group("n"))
        if d is not None and any(abs(d - v) < Decimal("0.005") for v, _, _ in nums):
            declared = d
    if declared is None:
        mark = TOTAL_MARK.search(sent)
        before = [x for x in nums if x[1] < mark.start()]
        declared = before[-1][0] if before else nums[0][0]
    parts = [v for v, _, _ in nums if abs(v - declared) > Decimal("0.005")]
    hits.append(("B", f"stated total {declared} vs parts {[str(p) for p in parts]} "
                      f"that sum to {sum(parts)}: no number in this sentence equals "
                      f"the sum of the others"))
    hits.append((" ", f"    line {no}: {sent[:180]}"))
    return hits


def main(src):
    try:
        raw, nbytes, sha = fetch(src)
    except urllib.error.HTTPError as e:
        print(f"disagree: cannot read {src}: HTTP {e.code} {e.reason}", file=sys.stderr)
        return 2
    except urllib.error.URLError as e:
        print(f"disagree: cannot read {src}: {e.reason}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"disagree: cannot read {src}: {e}", file=sys.stderr)
        return 2

    lines = [ln for ln in visible(raw) if ln]
    if not lines:
        print(f"disagree: cannot read {src}: {nbytes} bytes, 0 visible lines — "
              f"an empty read is not a clean page", file=sys.stderr)
        return 2

    hits = []

    # A. same label, two values, one unit
    seen = collections.defaultdict(list)
    for i, ln in enumerate(lines):
        for m in PAIR.finditer(ln):
            lab = label_key(m.group("label"))
            if lab:
                seen[lab].append((norm(m.group("value")), unit_of(ln, m), i, ln))
    for lab, obs in sorted(seen.items()):
        clash = set()
        for a in range(len(obs)):
            for b in range(a + 1, len(obs)):
                if obs[a][0] != obs[b][0] and comparable(obs[a][1], obs[b][1]):
                    clash.update((a, b))
        if clash:
            vals = sorted({obs[k][0] for k in clash})
            hits.append(("A", f"label {lab!r} carries {vals} in one unit"))
            for k in sorted(clash):
                v, u, i, ln = obs[k]
                hits.append((" ", f"    line {i+1}{' (' + u + ')' if u else ''}: {ln[:150]}"))

    # B and C work on sentences, so a total and its parts are judged together
    # and a date is attributed to the claim it sits in.
    for no, sent in sentences(lines):
        hits.extend(check_b(no, sent))

    # C. one event, two dates
    claims = collections.defaultdict(list)
    for no, sent in sentences(lines):
        ds = dates_in(sent)
        if not ds:
            continue
        if len({c for c, _ in ds}) != 1:
            continue  # several days in one sentence: cannot attribute, stay quiet
        key = event_key(sent)
        if key:
            claims[key].append((ds[0][0], ds[0][1], no, sent))
    for key, obs in sorted(claims.items()):
        days = {c for c, _, _, _ in obs}
        if len(days) > 1:
            shown = ", ".join(sorted({rawv for _, rawv, _, _ in obs}))
            hits.append(("C", f"one claim, {len(days)} dates ({shown}): {key[:90]}"))
            for c, rawv, no, sent in obs:
                hits.append((" ", f"    line {no}: {sent[:170]}"))

    for tag, msg in hits:
        print(f"[{tag}] {msg}")
    n_cand = sum(1 for t, _ in hits if t.strip())
    print(f"\n{len(lines)} visible lines, {nbytes} bytes, sha1 {sha} read from {src}")
    print(f"{n_cand} candidate(s). exit 0 = closed, 1 = candidates, 2 = could not read.")
    print("limits: A compares only labeled values on the page; B only inside one "
          "sentence; C by content words.")
    return 1 if n_cand else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 64)
    sys.exit(main(sys.argv[1]))
