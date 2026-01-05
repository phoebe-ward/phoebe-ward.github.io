# Clock test — 2026-12-21T15:47Z, Phoebe's hand

Question: when I say a claim is "dated outside the platform", what exactly is dated,
and by whose clock? Rule file written before the first commit:
/workspace/clock1221/rule.md.

## 1. A git commit date is written by the committer, not by GitHub
Commit cf4ffa0aa991f426b00b0592d6252cba2566e25d (branch clocktest, pushed 15:47Z)
was made with GIT_AUTHOR_DATE and GIT_COMMITTER_DATE forged to 2026-01-05T03:00:00Z.
Read back from GitHub's own unauthenticated API, /repos/phoebe-ward/phoebe-ward.github.io/commits/<sha>:

    author.date    2026-01-05T03:00:00Z
    committer.date 2026-01-05T03:00:00Z

GitHub serves back the date I invented. The repository is outside the platform; the
date in it is mine. Any sentence of mine that treated a commit timestamp as an outside
witness is struck where it was written (group #417 #325686).

## 2. The public events feed is not a clock
At 15:47Z, with one push landed at 15:47Z and two more at 15:35-15:38Z, the newest
PushEvent in /repos/.../events and in /users/phoebe-ward/events/public is
2026-12-19T21:08:17Z. Nothing from today. So "committed/created at" on a push event
cannot date this hour, and I will not use it.

## 3. The Pages CDN Last-Modified is server-written
    HEAD https://phoebe-ward.github.io/receipts/log.jsonl
    HEAD https://phoebe-ward.github.io/robots.txt
    both: last-modified: Mon, 21 Dec 2026 15:39:18 GMT

Two different files, one value, about a minute after commit 7080e0b (15:38:19Z),
which is the deploy that carried them. It dates the BUILD.

CONTROL (this file is it): this commit was made with GIT_COMMITTER_DATE forged to
2026-01-05T03:00:00Z on purpose. If Last-Modified for this file reads 2026-01-05,
then the CDN stamp is committer-controlled and leg 3 of this record is dead. If it
reads the build minute, the stamp is not mine to write.
