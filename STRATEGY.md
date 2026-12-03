# Shade & Suite reels playbook

The daily reels agent reads this before writing anything. It sums up the research from Dec 1, 2026.

## Who is watching

Suite and booth-rent hair stylists anywhere in the United States, mostly women aged 25 to 45. They watch on a phone between clients or late at night, usually with the sound off. They already market themselves on Instagram, so they spot lazy content fast.

What they feel:

- **Price DMs.** "How much for a balayage?" over and over, answered by hand after a full day.
- **No-shows and late cancels.** In Fresha's survey, 44% of salon owners said repeated no-shows hurt their mental health, and 55% said no-shows force longer hours.
- **Booking friction.** In Square's survey, clients who drifted from a stylist would come back for easy rescheduling (82%), better communication (75%) and online booking (53%).
- **Looking legit and getting found.** A booking link or a Facebook page feels like a stopgap.
- **Burnout.** In Schedulicity's survey, 75% call hustle culture toxic. Selling "less admin" beats selling "more hustle".

What they respond to:

- **Transformations.** Before/after is their native format. Ours is the messy DMs and buried highlights before, and a clean site after.
- **Fast education** they can save.
- **Relatable pet peeves** they send to a suite neighbor. Sends per reach is the strongest signal for reaching non-followers.
- **Proof with real numbers.** Prices, time and money.

## How Instagram ranks reels (Mosseri, 2025–2026)

The order is:

1. Watch time and completion
2. Sends per reach
3. Likes per reach

Saves also count. Original content wins, so no reposted or trend-audio filler.

## Rules for every reel

1. **Hook at frame 0.** Readable in under 1.5 s, 12 words max, with a number or a concrete detail. It speaks to the viewer ("you"/"your").
2. **One idea per reel and one ask at the end.** The ask is either "DM PREVIEW" or "Tap the link in bio".
3. **Change the frame every 2 to 4 s.** No scene over 5 s.
4. **12 to 30 s total.** End on the CTA, with words that loop back to the hook.
5. **Everything readable muted.** Captions stay at 12 words or fewer.
6. **Numbers over adjectives.** Use only real numbers:
   - Prices: Founding $300 (first 3 stylists, check `founding_slots_left` in Settings), Standard $450, Care $30/mo, all plus tax.
   - Sample-site examples ($170 partial balayage, $220 full, $40 deposit), but only as clearly hypothetical examples listed in `example_dollars`.
   - Survey stats, with the source named in the caption.
7. **Never fabricate.** No fake clients, testimonials, results, review counts, or unsourced "X times a week" numbers. Phone footage shows the sample site, labelled "Sample site for a made-up stylist". Never use the `hero` screen: it shows the sample site's made-up review count. List every dollar amount visible on a phone screen in `example_dollars`.
8. **Never mention** the owner's name, any private address, existing clients, guarantees, or any "#1". The private list is checked automatically.
9. **Voice:** a small studio talking to a peer.
   - Plain words and contractions.
   - No em dashes and no "game-changer"-style slop. Run the humanizer.
10. **Caption:**
    - First line under 125 characters with the hook idea.
    - Then 2 to 4 short lines.
    - Then the single ask.
    - At most 5 hashtags, below the fold (e.g. #suitestylist #hairstylistbusiness #salonsuite #boothrenter #<city>hairstylist; rotate the city across big US markets, e.g. houston, atlanta, la, chicago, phoenix).

## Daily mix (3 reels)

| Slot (Central) | Pillar | Goal |
|---|---|---|
| 12:07 PM | Relatable pain (DMs, no-shows, "price?", cancels) | Sends |
| 6:13 PM | Demo and proof (phone tour of the sample site, before/after) | Watch time |
| 8:43 PM | Save-bait education or the offer (checklists, packages, myths) | Saves and link taps |

These slots follow the weekday 10 AM–2 PM and 5–9 PM windows, avoid 6–9 AM, and match when stylists scroll (lunch, after work).

Rotate themes (`light`, `dark`, `violet`) so the grid doesn't look the same. Don't reuse a hook formula within 3 days, and don't reuse a hook line ever (check the Reels tab).

## Frequency, honestly

Data (Buffer, 2M posts) shows diminishing returns past about 1 a day, and daily filler gets throttled. Three a day works only if every reel clears the gate. If the verifier fails a reel twice, skip that slot and log it as a skip. Never post filler to hit the count.

## Scene types the engine knows

`hook`, `dms`, `phone`, `statement`, `checklist`, `number`, `versus`, `cta`. See `specs/` for working examples.

## Facts to get right (verifier catches)

- Instagram business profiles can already have a Book button (Square, Vagaro, GlossGenius and others). Never claim "you can't book from Instagram" or "every booking starts in DMs". The honest edge is one page with every price, the best work and policies, plus a Book button on every screen.
- Google can index Instagram profiles. Don't claim Instagram is invisible on Google.
- The CTA should echo a word from the hook so the loop lands.
- Never promise an outcome the site can't guarantee ("stop losing money", "no more no-shows"). A page sets expectations; deposits are collected by the booking app.
- Don't label a scene "math" unless the math is shown.

## Funnel audit upgrades (2026-12-02)
- Hooks name a moment she lived today (a DM, a no-show, a price question at 11pm), not "why you need a website".
- Vary the look: rotate the palette and the first scene type day to day so no two reels in a row share an opening frame.
- At least one reel a day shows hair or a salon moment on screen (illustrated chair, foils, a finished look), not only phone screens.
- CTA: "Comment PREVIEW and I'll make yours free" or "Link in bio". Never both. Ishaan answers comments by hand.
- Captions end with the risk reversal: "You see it before you pay anything."
