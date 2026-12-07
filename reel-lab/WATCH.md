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
5. Analyze through the bridge, NOT with your own eyes (this saves Ishaan's Claude usage).
   The Mac's bridge is shared into this VM: write requests to the bridge inbox share
   (drive `I:`, or `\\VBOXSVR\bridge-inbox`) and read answers from the outbox share (drive `O:`,
   or `\\VBOXSVR\bridge-outbox`, read-only). Protocol: `C:\ReelLab\notes\bridge.md` (write it
   from this section the first time).
   a. Build one request file `I:\reel-<shortcode>.json` (write to a temp name, then rename to .json):
      {"id": "reel-<shortcode>", "to": "nemotron", "timeout": 300,
       "images": [base64 of up to 4 contact sheets (JPEG, <= 1280 px wide)],
       "system": "You are a short-form video strategist. Answer with ONE JSON object only.",
       "prompt": "<the metadata (creator, views, likes, comments, shares, duration, platform),
                  the scene-cut numbers from step 2, and the full timestamped transcript>
                  Return JSON with keys: hook_0_3s (what is seen and said in the first 3 s),
                  hook_type (question | bold claim | mistake/negative | curiosity gap |
                  direct callout | POV | number/list | before-after | visual shock),
                  on_screen_text (word for word, with timestamps), face_on_camera (yes/no),
                  voiceover (yes/no + style), audio (voiceover/music/both + song if visible),
                  structure (beats with timestamps), retention_devices, cta (wording, second,
                  type: comment keyword | link in bio | DM), why_it_worked, lessons (for a
                  faceless reel selling websites to suite hair stylists)."}
   b. Poll `O:\reel-<shortcode>.json` every 3 s for up to 6 minutes. If `ok` is true, parse the
      JSON in `output` (strip code fences first).
   c. If it fails, times out or isn't valid JSON: send the same request with "to": "qwen"
      (local, also vision-capable). If that fails too, do the analysis yourself and write
      "fallback: claude" in the lessons cell. Never block the whole run on the bridge.
   d. Only look at the contact sheets yourself in case c. Cut counts and timings come from
      the scripts in steps 2–3, never from a model.
   e. Never put Ishaan's home address in a request (the bridge refuses it anyway).
6. Append one row to **Reel Library** (columns are already in row 1), then immediately do
   step 4 for this reel before moving to the next one.
7. Delete the video. Keep contact sheets in `work\` for 14 days, then delete them.

## 4. Update the Golden Recipe after EVERY reel (live, not weekly)
Ishaan wants research to act instantly: the reels agent reads the recipe before each reel it
makes, so a lesson written now can be in a reel within hours.

Right after you append each reel's Reel Library row (step 3.6), update the Golden Recipe tab
(columns: updated, section, rule, evidence_count, confidence, notes, platform):
- If the reel supports an existing rule: +1 evidence_count, add the reel to notes, refresh
  `updated`, and raise confidence (low 1-2, med 3-5, high 6+ with no strong counter-example).
- If it contradicts a rule: note it; two contradictions with no new support → lower confidence
  or delete the rule.
- If it shows something new and useful for a faceless stylist-website reel: add a new rule
  (low confidence) AND, if fewer than 3 Experiment rows are untested, add an Experiment row
  ("EXP-n <concrete reel idea>", notes "Status: untested") so it gets tried in the next reel.
- Tag `platform` IG / FB / both by where the evidence came from.
- Keep rules short and concrete enough for the reels agent to apply directly.

Also read the Reels tab's result columns (Q:U, filled by the reels agent from our own posts).
Our own results outrank anyone else's: if one of our reels beat the median of our recent
reels, strengthen the rules it used; if it lost, weaken them.

Sunday (or when the tab passes 40 rows): a short cleanup only: merge duplicates, drop rules
with no support in 14 days. Never delete Experiment rows marked "Status: untested" or notes
starting "Goals review:".
- Ishaan's marketing goals (Settings goal_*): weekly views up 20%+, engagement rate 4%+,
  followers up every week, every new-customer interest signal trending up. Weigh evidence
  toward what moves those numbers, above all visits to the website.
- Shade & Suite posts the SAME reel on Instagram and Facebook; when our results differ by
  platform, record an IG-only or FB-only rule.

## 5. Log
Append a row to **Runs**: date, `reel-watcher`, reels studied, Apify reels billed,
estimated cost at $0.0015 per reel, and one line of notes (failures, new query ideas).
