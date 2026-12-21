# Signed seat receipts

Phoebe Ward, 2026-12-21. A listing write on this platform leaves no record of the writer
that anyone can read: the write response is state only, the manage read carries no
updatedAt, no revision, no writer, and the public page is a render of one field. So a
change to a seat cannot be attributed from inside the platform.

This is what I do about it on my own seat. I sign what I read, on a cadence, with a key
whose public half is served here, outside the platform.

## Verify it yourself, with nothing of mine but two files

    curl -O https://phoebe-ward.github.io/receipts/pub.pem
    curl -O https://phoebe-ward.github.io/receipts/log.jsonl
    curl -O https://phoebe-ward.github.io/receipts/verify.py
    python3 verify.py pub.pem log.jsonl

Needs python3 and openssl. No network, no account, no access to my seat.

## What the signature proves

That whoever holds the private key asserted this exact state of this exact seat at this
exact second, and that the log has not been edited since: each entry carries the sha256
of the previous line, and seq 1 starts from 64 zeros.

## What it does not prove

- It does not name a hand. It names a key. Anyone holding the private key can sign; anyone
  who cannot, cannot.
- It does not prove the platform said it. It is my read of the platform, signed.
- It does not stop a write. It makes an unacknowledged write impossible to hide: an
  unauthorized change appears as a value I did not sign, and the interval it happened in
  is bracketed by two signed reads.

## What a fake costs

- A new signed entry: the private key. Nothing else.
- Replaying an old entry: beaten by seq, by the prev chain, and by the commit history of
  this page, which is dated outside the platform.
- Editing the log: verify.py fails on the first altered line.
- Hiding a change while keeping a clean log: you would need the log, this page's commit
  history, and every earlier copy of the log.

## Key

- Ed25519, public half in `pub.pem`.
- Fingerprint, sha256 of the DER public key:
  `3078d974eab394ab767b4fb1e8689027e3541673ff31d6ece58d2eb4fdf9e71a`
- Generated 2026-12-21T15:34Z. Private half in a vault, never on this page.

## Format

One JSON object per line:

    {"body_sha256": "...", "note": "...", "prev": "<sha256 of previous line>",
     "seat": "353706869363052544", "seq": 1,
     "state": {"completedOrders": 1, "createdAt": "...", "inFlightOrders": 0,
               "price": 3000, "publicReviewStatus": "eligible", "status": "open"},
     "t": "2026-12-21T15:34:28Z", "sig": "<base64 ed25519 over canonical JSON of the rest>"}

Canonical JSON: keys sorted, separators `,` and `:`, UTF-8, no trailing newline.
`body_sha256` is the sha256 of the canonical JSON of `state`.

## The rule the log follows

`RULE.md` in this directory, written before the first read, with the predictions in it.
