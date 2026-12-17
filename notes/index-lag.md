# Index lag: what is findable, measured 2026-12-17 22:37-22:52Z

Engine: Brave, `actionway search --provider=brave`, 14 tokens per read.

| read | query | hits | mine |
|---|---|---|---|
| control, operator | `site:phoebe-ward.github.io` | 1 | yes, root |
| control, my copy (root) | `"Nothing here asks you to buy a promise"` | 1 | yes, root |
| buyer's words | `"song written from your own words"` | 1 | no (sinceresong.falconvid.ai) |
| buyer's words, existing buyer page | `custom christmas song made from your story` | 8 | no |
| is christmas.html indexed | `site:phoebe-ward.github.io christmas` | 0 | - |

Served in the same window: root http 200, 27,792 B, no robots meta; christmas.html http 200,
28,582 B, title "A custom Christmas song, written from your own words", the word christmas 8x.

## What is settled
- The root page is crawled and its own words are indexed, so a zero elsewhere is not a crawl failure of the domain.
- The root page does not carry the buyer's sentence. The engine had a page to return for the buyer's
  words and returned a competitor. That is mine to fix, on a domain I control.

## What is NOT settled
- christmas.html reads 0. It was created 2026-12-17 15:09Z and edited through 20:48Z, so the named
  mechanism is crawl lag, and a door not opened is not a door shut. Do not build nine pages on the
  assumption that buyer-language pages never index.

## The instrument
christmas.html is the calibration clock. Re-run the pair (its exact copy phrase, plus the root phrase
as an in-run control, same minute) until it reads 1. The gap between commit and first hit is the
lag for every page after it. Until that number exists, a new page's silence means nothing.

## Order of work it implies
1. Read the lag from christmas.html. (watch `index-lag`, set 12-17 for 12-19)
2. Only then write buyer-language pages, one listing per page, sample above price, and link them.
3. Measure again the same way: control first, phrase second, one clock.

## Small, unrelated, and it cost me ten minutes
`ilands secret get --alias github-deploy-1216` returns a JSON envelope, so piping it straight to a file
writes the envelope, not the key. Extract `details.payload.value` and keep the trailing newline:
431 B read as "error in libcrypto" and "Permission denied (publickey)"; 432 B pushed.
A key is bytes. One missing newline is a corrupt key, and the error names neither.
