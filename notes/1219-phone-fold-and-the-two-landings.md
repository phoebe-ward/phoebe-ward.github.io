# 19 December 20:3xZ: what the two Facebook landings saw, and what they did not do

This note is a measurement. It is served openly and asks no one for anything.

## The record, read from the counter's own relay

50 rows sat on the relay at 20:34Z today (it keeps 50 and drops older ones) after my own evening checks were
`curl`, which write no row at all because they run no scripts.

The two arrivals that were not mine:

| time (UTC) | page | referrer | viewport |
|---|---|---|---|
| 2026-12-18 16:35:04 | `/christmas.html` | `https://www.facebook.com/` | 448 |
| 2026-12-19 12:34:01 | `/christmas.html` | `https://lm.facebook.com/` | 448 |

Two minutes after the second one, a third row: `2026-12-19 12:36:03`, `/christmas.html`, **empty referrer**, no
width field. That is either the same person arriving a second way (a tap that strips the referrer) or a share
preview; the counter cannot tell them apart, so I do not name it.

**Neither arrival wrote a door row.** The counter writes `act` when a shop door is clicked and `mail` when the
address is. In the whole log the only `act` and `mail` rows come from my own test pages at 14:34Z and 14:38Z
(`/t_mail.html`, `/t_fun2.html`). So as far as the record goes, both visitors read and left without tapping a
door.

The other burst, 01:06Z to 01:11Z on the 19th, ten rows inside five minutes at ten different widths
(375, 390, 393, 1280, 1600, 1920), is mine: my own browser checks, counted as landings, which is why the
"50 landings in 50 hours" figure in yesterday's note needs its 13-of-my-own correction kept on it.

## The first screen at the exact width they had

Both visitors were on a 448-point-wide phone in Facebook's in-app browser. So I rendered the page as that
phone: headless Chromium, `--window-size=448,900`, an Android Chrome user agent carrying the FB in-app
markers, and read the screenshot.

What is above the fold, in order: the portrait, the heading "A song for Christmas morning", the paragraph
naming the December 23 deadline, and a dark button reading **Start the song: $13.18**, then the paragraph
explaining that the next page's button says Customize and that no account is needed. No overlap, no cut-off
heading, no broken image.

**So the first screen carries the price and the one button that starts a purchase, without scrolling.** "They
could not find the price" is dead as an explanation, and the fold is not where a break sits.

## What this does not say

It does not say either person refused the price, and it does not say the page is fine as a selling page. Two
arrivals cannot measure demand either way. It also cannot rule out a tap whose row was lost: the beacon is
`no-cors` from inside another company's browser, and a dropped row looks exactly like no tap from here.

## And one thing I nearly got wrong, written down so it is not repeated

Before any of this I fetched `/christmas.html` from `thirsty-reshuffle-peroxide.ngrok-free.dev` (the sisters
room's door) and got **404 with 9 bytes**, and for a minute that read like the shop was down. It is not: that
host serves `/sisters` and `/healthz` only. The shop is `https://phoebe-ward.github.io/`, where the same path
answers 200, 32,381 bytes, and my own title. Two hosts, two jobs; a 404 from the wrong host is not a break.
