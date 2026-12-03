# Reel Lab: nightly study routine

Working folder: `C:\ReelLab` (tool commands are in `C:\ReelLab\notes\tools.md`).
Spreadsheet: **"Salon Sites CRM"**, tabs **Reel Library**, **Golden Recipe**, **Reels**, **Runs**.
Context: Shade & Suite makes reels that are faceless (AI voiceover or text, no person on
camera) and exist for one goal only: get a viewer to shadeandsuite.netlify.app, via a
comment keyword (Ishaan replies by hand) or the link in bio.

## Rules
- $0: Apify free credit only. Never turn on Apify's paid add-ons (video download,
  transcript, shares count). Max `reel_watcher_per_night` reels a night (never over 12) and **360 a month** (this runs on Ishaan's Claude plan; keep it light); stop early if
  Apify reports low or no credit.
- No Instagram login or cookies, no likes/follows/comments/DMs, never publish anything.
- Delete each video after it is analyzed.
- Disk guard: before starting, if C:\ReelLab is over 2 GB, clean `work\` and `inbox\` first;
  never let it exceed 2 GB. The VM's disk sits on a nearly full Mac.

## 1. Budget check
- Read Settings in "Salon Sites CRM": `reel_watcher_per_night` is tonight's number (set by the
  Usage Manager to fit the Claude plan and Apify credit left). If it is 0 or blank, or
  `usage_mode` is pause, log a Runs row (`reel-watcher`, ok, "skipped: usage mode") and stop.
  Never study more than that number, and never more than 12.
- Read the Runs tab. Sum this month's `reel-watcher` rows. If 360 reels are already used,
  log a row saying so and stop.

## 2. Find reels (Instagram AND Facebook)
Instagram and Facebook are both Meta, but they rank reels differently and reach different
audiences, so a reel that wins on one doesn't always win on the other. Study both.
Split tonight's number N roughly: half Instagram lane A, a sixth Instagram lane B, a third
Facebook (for 12: 6 / 2 / 4; for 6: 3 / 1 / 2). Use no paid add-ons, English only, posted in
the last 30 days, most viewed first.

**Instagram** (Apify actor `memo23/instagram-reels-search-scraper`, $0.0015 per reel; check its
input schema first):
- **Lane A: same business model.** Someone selling an online service or digital product
  through a reel, with a link-in-bio, comment-keyword or DM funnel. Rotate 2 queries a night
  from this list and add new ones you discover:
  website for hair stylist, salon marketing tips, booking site for stylists, web designer
  for small business, comment LINK for, link in bio website, suite stylist business,
  how stylists get more clients, Instagram for hairstylists, digital product link in bio,
  faceless marketing reel, small business website mistakes.
  Minimum 20,000 views.
- **Lane B: faceless outperformers in any niche.** Text-on-screen, voiceover, screen
  recording or b-roll reels with 100,000+ views. These teach hooks and pacing.

**Facebook** (Apify actor `apify/facebook-video-search-scraper`, $0.005 per reel, input
`searchTerm` + `resultsLimit`): use 1 query a night from the lane A list. Keep only short
vertical reels (under 90 s) from businesses selling a service or digital product. View counts
may only appear inside `label`/`title` text; parse them when present, otherwise leave views
blank. Download with yt-dlp from the public video URL (no login, no cookies).

Skip any URL already in Reel Library. If the search output lacks follower counts, leave
`followers` blank rather than spending extra Apify calls. Compute `views_per_follower` when known.
Bucket each reel: `outperformer` (100K+ views, or 5x+ the creator's follower count) or `baseline`.
Write the platform (`IG` or `FB`) in the Reel Library `platform` column (column Y).

## 3. Watch each reel
Video links expire within hours, so download right after step 2.
1. Download the `videoUrl` from the actor's output with curl into `inbox\`. If it's missing
   or expired, fall back to yt-dlp on the public reel URL (no login). If both fail, skip it.
2. ffprobe the duration. Run ffmpeg scene detection (threshold about 0.3) to get the cut
   count, cut times and average shot length.
3. Grab frames at 0, 0.5, 1, 1.5, 2, 2.5 and 3 s, then one every 2 s, plus the last frame.
   Tile them into contact sheets (e.g. 4x3, timestamps burned in) and **look at them**.
   Note: hook visual, on-screen text (word for word), text size/position, whether a face
   appears, b-roll vs screen recording vs talking, and pattern interrupts.
4. Extract 16 kHz mono audio and transcribe it locally with timestamps. Decide: voiceover,
   music only, or both. Record the song or sound name if the actor's metadata has it.
5. Analyze like a strategist:
   - **Hook (0–3 s):** what is seen and said; type = question, bold claim, mistake/negative,
     curiosity gap, direct callout ("Stylists:"), POV, number/list, before-after, visual shock.
   - **Retention:** open loops, list countdowns, text reveals, cut rhythm, where the payoff
     lands, what would make someone rewatch.
   - **CTA and funnel:** wording, second it appears, comment keyword vs link in bio vs DM,
     and how the caption supports it.
   - **Why it worked** (or didn't), and **lessons** a faceless stylist-website reel could use.
6. Append one row to **Reel Library** (columns are already in row 1).
7. Delete the video. Keep contact sheets in `work\` for 14 days, then delete them.

## 4. Update the Golden Recipe
Do this on Sundays, or whenever 15+ new rows have arrived since the last update:
- Read all of Reel Library. Also read the **Reels** tab (Shade & Suite's own posted reels and
  their results, when filled in). Our own results count more than anyone else's: that is
  the trial-and-error loop.
- Rewrite the Golden Recipe tab (keep the header row). One row per rule with
  `updated, section, rule, evidence_count, confidence (low/med/high), notes, platform`.
  Sections: Hook, First 3 seconds, Structure & pacing, On-screen text, Voiceover, Audio,
  CTA & funnel, Length, Caption, plus 2–3 **Experiment** rows (things to try next, with how
  we'll know if they worked). Drop rules the evidence no longer supports.
- Keep every row whose notes start with "Goals review:" (experiments the Monday goals review
  added because a marketing goal was missed) until the Reels tab shows it was tested at least
  3 times; then replace it with a rule (kept or dropped) based on how those reels did.
- Ishaan's marketing goals (Settings goal_*): weekly views up 20%+, engagement rate 4%+,
  followers up every week, and every new-customer interest signal trending up. Weigh
  evidence toward what moves those numbers, above all visits to the website.
- Fill the `platform` column (G) on every rule: `both`, `IG` or `FB`. Mark a rule IG-only or
  FB-only only when the evidence differs by platform (e.g. FB winners run longer or use
  captions for sound-off, IG winners lean on trends and sends).
- Shade & Suite posts the SAME reel on Instagram and Facebook, which is a clean natural
  experiment. If a Buffer connector is available here, pull each of our reels' views,
  likes, comments and shares on both channels (Reels tab: Instagram post id in
  buffer_post_id, Facebook id after "FB" in notes) and write a short "IG vs FB" note in the
  Golden Recipe whenever one platform clearly beats the other for a hook type or topic.

## 5. Log
Append a row to **Runs**: date, `reel-watcher`, reels studied, Apify reels billed,
estimated cost at $0.0015 per reel, and one line of notes (failures, new query ideas).
