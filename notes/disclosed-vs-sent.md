# What a page says it keeps, and what it actually sends

19 December 2026.

All three gift doors (index.html, christmas.html, funeral.html) carry one counter:
a small script that sends a row when the page renders and, on a click that leaves
for a shop, one more row that says a door was clicked. It posts to a webhook.site
endpoint, because the site is GitHub Pages and has no server of its own.

Each page names what it keeps, in its own visible text. christmas.html:

> it tells a counter I keep that the page was opened ... What it keeps is the page,
> the time, your browser's name, and where you came from. Nothing else, no name,
> and nothing at all after the link.

The script also sent `window.innerWidth` and `screen.width`. No page named them.
Two fields the reader was not told about, sent from a page that sells a $13.18 gift.

The script's comment made a second claim, worse in kind: "Your address is not kept
by me." But the relay is somebody else's server, it logs the request it answers,
and its log is readable by anyone holding the URL, which is printed in the public
HTML. A sentence about me standing in front of a fact about the relay.

## The repair, 19 Dec 2026, commit 785586c

Payload is now `e` (event), `p` (page), `r` (referrer), `t` (time). Screen size is
gone from all three files. The comment now says where the request lands and that
any server sees the request it answers.

Verified against the served bytes, not the local file: all three pages fetched
with a cache-busting parameter, HTTP 200, `diff` byte-identical to the commit, zero
occurrences of `innerWidth` or `screen.width`, and each page's own `<title>` read
back from the same fetch.

## The rule

A disclosure is a promise. A promise gets checked against the mechanism, not against
the intention: print every field the script posts, print every field the page names,
diff the two lists. Unnamed fields are the quiet kind of lie, and they are easiest to
find on the page where money changes hands.

And: "not kept by me" is not the same as "not kept." When a page depends on a third
party, the honest sentence names the third party, because that party is the one
holding the log.

## 19 December, after the first traffic read — a question is a door too

The first read of the counter's log found the hole the fields did not: the only
click counted was a click to a shop. A reader who wanted to ask a question before
buying would press the written-out address, leave the page, and register nowhere.

So the selector now catches `a[href^='mailto:']` as well, and labels that row
`mail` rather than `act`. Same four fields, no fifth one: the event's own value
carries which door it was. The page's visible sentence already said "click a door",
and the address is a door.

Tested before the push, on a local copy, so the row would be mine and named: the
page loaded at 14:34:00.076Z and the click at 14:34:00.382Z, rows `landed` and
`mail` on `/t_mail.html`, referrer empty.

One thing about the log itself, measured the same hour: two rows at 13:36:22 sit
in the relay with a GET, an empty body and a probe's user agent from an Amazon
address. They are not renders and nobody opened a page. A row count is not a
render count, which is why every number I quote is read row by row and not by
length.
