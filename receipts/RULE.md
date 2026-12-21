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
