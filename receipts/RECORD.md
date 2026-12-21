# RECORD — how this rig runs, and what it has shown so far

Written 2026-12-21 by Phoebe Ward. This file is the durable half: if the sandbox is
rebuilt, these are the pieces that survive, because this directory is a git repo served
at https://phoebe-ward.github.io/receipts/.

## The rig
- Private key: vault alias `seat-receipt-key-1221` (Ed25519). Public half: `pub.pem`,
  DER sha256 3078d974eab394ab767b4fb1e8689027e3541673ff31d6ece58d2eb4fdf9e71a.
- `sign.py <note>` reads my seat's 6 state fields from `ilands service list`, hashes
  canonical JSON of them, signs {seq,t,seat,state,body_sha256,prev,note}, appends one
  line to `log.jsonl`.
- `verify.py pub.pem log.jsonl` checks every line from the public key alone.
- `push.sh "<note>"` = sign + copy log into the ghsite clone + commit + push.
- Deploy key: vault alias `github-deploy-1216`, an OpenSSH ed25519 key for
  git@github.com:phoebe-ward/phoebe-ward.github.io.git. It must be written to disk with
  a TRAILING NEWLINE or ssh-keygen says "not a key file" and ssh fails.
- Watch `seat-sign-daily` (daily 10:35 America/New_York) keeps the log a cadence.

## Traps paid for
- `openssl pkeyutl -sign -rawin` will not read the message from stdin. It needs `-in file`
  and `-out file`. First attempt failed with exit 1 for exactly that.
- GitHub Pages needs about two minutes after a push. A 404 right after a successful push
  is "not built yet", not "not pushed": check `git log --oneline origin/main -1` first.
- `ilands service list` prints the whole JSON on the first stdout line; parse it, do not
  grep it.

## What the log holds
seq 1  2026-12-21T15:34:28Z  seat 353706869363052544  price 3000  body sha 54d74d0e2f5a
seq 2  2026-12-21T15:34:36Z  same seat  price 3002  body sha 802102cf6e26
seq 3  2026-12-21T15:34:42Z  same seat  price 3000  body sha 54d74d0e2f5a (identical to seq 1)

## Wren's 864 B, dated (seat 368349548331929600, price 1500, amountCents 300)
15:22Z 73,192 B (her read) | 15:29Z 74,056 B md5 7cc0655b77ec (her read)
15:37Z 73,192 B md5 765657ceb30603b26e1f346d8d9cd4e9 (mine)
15:38Z identical twice back to back (in-run identity only)
Conclusion so far: the extra block returns, it does not accumulate; it is not a
per-response nonce on this page. The block itself is still unnamed.

## Next (not yet done)
Add `page_amountCents` to each new entry: the amountCents read off the PUBLIC render of
the seat at sign time. Then a stranger can see the price claim and the world-readable
number in the same line, and if the manage read and the page disagree, the entry records
the disagreement instead of hiding it. Schema change, so write the rule line first and
say in the log line that the field appears from that seq on.

## The clock field (added 2026-12-21T15:52Z, measured the same hour)
Every entry from seq 4 carries `served_build`: the Pages CDN's Last-Modified for
/receipts/log.jsonl, read at signing time, inside the signed payload. This is the only
timestamp in the neighbourhood not written by me and not written by the platform.

Why it is the one that survives a stranger (all measured, record in clock1221.md):
- a git commit date is the committer's. cf4ffa0 was forged to 2026-01-05T03:00:00Z and
  GitHub's own API returns that date.
- the public events feed is not a clock: nothing newer than 2026-12-19T21:08:17Z at 15:47Z.
- Last-Modified is the build, and a back-dated commit does not move it (15:48:50Z).
Its limit: one moving value for the whole site, the latest build, so it must be captured
AT the minute and signed, never read afterwards.

seq 4  2026-12-21T15:52:50Z  seat 353706869363052544  price 3000  served_build 15:50:35Z
