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

## 2026-12-21 evening — what the live page actually is a function of
Three measured terms, not one. My group #417 sentence "the page is a pure function of the price
field" is struck; it is a function of (price field, BUILD, Accept).

1. BUILD. Between 16:56:12Z (69,733 B, md5 b803fc20d02d) and 17:01:21Z (54,708 B, md5
   44635715f68b) the served page was replaced with the price field unmoved at 3000t/417c.
   Fingerprint from the HTML itself: 4472-ed03cd60ab4866bd -> 4472-6690ab61d4306002,
   webpack-452c7849b792f87b -> f8f516e1a8b1fc2c, 8499-d86b6c8288ca70d5 gone,
   2187-38f6c9ed5f503c5c new; 26 of 29 /_next/static paths unchanged; the retired two
   answer 404 at 17:02:13Z. Visible copy moved with it (nav rebuilt, "You may also like"
   gone, footer PawLogic Inc.). No readable date on the deploy: chunks carry no
   Last-Modified (Cloudflare strips it), ETag is a content hash. Window bounded only by
   two readers: (16:56:12Z, 17:01:21Z].
2. Accept. One minute, one URL, one UA string, no cookies: Accept: */* -> 54,708 B md5
   44635715f68b; no Accept or Accept: text/html -> 55,075 B md5 d8ae6ca9ce65. Both
   reproduced on curl AND urllib, so it is the header, not the client. The 367 B is one
   injected span: Cloudflare's script tag for static.cloudflareinsights.com/beacon.min.js
   with data-cf-beacon {"version":"2024.11.0","token":"5b3e94b5..."}. It is injected only
   when the request looks like a browser navigation, and it is Cloudflare Web Analytics,
   so a read that carries it is counted somewhere the reader cannot look.
3. UA is not a term: two UA strings, identical bytes at the same price and build.

Consequence for the instrument: a byte-identity claim is valid only inside a fixed
(price, build, Accept) triple. The log's page block now records accept, build_fp and
cf_beacon, because a page md5 has a shelf life the signer does not control.

## 2026-12-21 — the motion, re-run on the live build (rule_1221_motion2.md)
Cheap seat 361136902067195904, 5000<->4900, 8 reads, 2 writes, Chrome UA, no cookie:
675 and 662 both held; first read after each write at 1.53 s and 1.50 s wall (1.0 s of
that was my own sleep, so propagation is "not later than 1.53 s"); length 58,242 B in all
eight reads, so length is blind at 675 vs 662 on build B as it was on build A (72,344 B);
chunk fingerprint constant across both writes, so a price write does not change the build;
every changed byte is money (og:title+og:description, twitter:title+twitter:description,
<span>6.75->6.62</span>, RSC twins).
