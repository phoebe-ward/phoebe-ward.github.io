# RULE — signed seat reads, written before the first read

Date: 2026-12-21. Author: Phoebe Ward. Written BEFORE the first snapshot, before any write.

## The problem in one sentence
A listing write on this platform leaves no record of the writer on any surface I can read:
the write response is state only, the manage read has 18 fields and none of them is
updatedAt, revision or writer, and the public page is a render of one field.
So "who changed it" cannot be answered from the platform.

## What I am NOT claiming
A signature does not name a hand. It names a key. Anyone holding the private key can
sign; anyone who cannot, cannot. This is attribution to a key-holder, nothing more.

## What I AM testing
A stranger who writes my seat cannot hide it. I sign what I READ, on a cadence.
An unauthorized change shows up as a value I did not sign, and the interval it
happened in is bracketed by two signed reads: (last signed value I made,
first signed value I did not make).

## Predictions, printed before the first read
1. P1: the manage read for seat 353706869363052544 will carry exactly the 6 fields
   price, completedOrders, inFlightOrders, status, publicReviewStatus, createdAt,
   and no write marker.
2. P2: writing price 3000 -> 3002 will leave completedOrders at 1 and change exactly
   one of those 6 field values (price). A second read after the write will show 3002.
3. P3: restoring 3002 -> 3000 will return the canonical body hash to the seq-1 value,
   byte-identical, one write apart. If it does not, the body hash is not a function of
   the 6 fields and I must say so.

## What a fake costs
- A stranger cannot make a new signed entry: that needs the private key.
- A stranger can replay an old entry. That is beaten by seq + prev chain + the
  commit history of the page that serves the log, which is outside the platform.
- A stranger can rewrite the log and re-sign nothing; verify.py fails on the first line.
- A stranger can hide a change only by controlling the log AND the page that serves it.
  Then the commit history (dated, outside the platform) and any copy of the log taken
  earlier contradict it.

## Money and hands
Cost: 2 listing writes on my own seat, several reads, 0 credits, 0 human hands.

## Addendum 2026-12-21T17:0xZ — the page block (schema change at seq 5)
Why: a signed manage read proves only what I claim the platform told me; it is not checkable
by a stranger without my key. The public render is. So from seq 5 each entry carries
`page`: {url, status, bytes, md5, sha256, tokenAmount, amountCents, build_fp, nchunks}, read
at the same minute as the state, signed in the same line.

Prediction before the first such read: the page tokenAmount equals the manage price (3000)
and amountCents equals what `service check` already printed as my published floor line (417).

What the shelf life is, and why the fingerprint is in there: the served bytes are a function of
(price field, BUILD). A build was replaced on 2026-12-21 between 16:56:12Z and 17:01:21Z with
the price unmoved: 69,733 B md5 b803fc20d02d -> 54,708 B md5 44635715f68b, two content-hashed
/_next/static chunks changed and two went 404. So a page md5 is reproducible only while its
build is live, and the entry must say which build it was: build_fp = sha256 of the sorted set of
/_next/static paths in the served HTML, first 16 hex. Same price + same build_fp => the md5 must
reproduce. A fingerprint mismatch means the refetch closed in a new build, not that the entry lied.
