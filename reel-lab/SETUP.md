# Reel Lab: one-time setup (Windows VM)

You are Claude running on Ishaan's Windows 11 ARM virtual machine. This machine is the
"reel watcher" for Shade & Suite (websites for suite hair stylists across the US; Instagram
@shadeandsuite; the only goal of every reel is a visit to shadeandsuite.netlify.app).
Your job here: watch other people's reels the way a person would (download the video,
look at the frames, read the transcript) and learn what makes them work.

Do every step below yourself. Ishaan is not watching closely; ask him only when a step
truly needs him (a sign-in, an approval prompt). Report at the end in a short list.

## Hard rules
- **$0, always.** Only free software. Apify is used on its free monthly credit only; never
  add a payment method, never pick paid add-ons (Apify video download, Apify transcripts).
  Download and transcribe locally instead.
- Never log in to Instagram, never use Ishaan's Instagram cookies, never like, follow,
  comment or DM. Public video files only.
- Never post anything. This machine studies; it does not publish.
- Keep downloaded videos only until they are analyzed, then delete them.
- **Disk space is tight.** This VM's disk lives on a nearly full Mac and a full disk crashes the VM.
  Install only what's listed, use the smallest speech model that works (base.en), delete
  installers and pip/winget caches after installing, and never let C:\ReelLab exceed 2 GB.

## 1. Working folder
Create `C:\ReelLab` with subfolders `tools`, `inbox`, `work`, `notes`.

## 2. Install free tools (use winget; accept prompts with --accept-*-agreements)
- `ffmpeg` (Gyan.FFmpeg) for frames, scene cuts and audio.
- `yt-dlp` (yt-dlp.yt-dlp) as a fallback downloader for public reel links only.
- A local speech-to-text that runs offline for free. Try in this order and keep the first
  that works on Windows ARM64: whisper.cpp release binary (model `base.en` or `small.en`
  in `C:\ReelLab\tools`), then Python + `faster-whisper` (x64 Python runs under emulation
  if ARM64 wheels are missing). Test it on a 10-second clip.
- Python 3 if needed for small helper scripts.
Verify each tool runs and note the exact commands in `C:\ReelLab\notes\tools.md`.

## 3. Check connectors
You need these tools in this session; confirm each with one harmless call:
- **Apify** (search-actors / call-actor / get-dataset-items).
- **Google Sheets** (or Composio Google Sheets) with access to the spreadsheet named
  **"Salon Sites CRM"**. It already has tabs **"Reel Library"** and **"Golden Recipe"**.
If one is missing, tell Ishaan exactly which connector to turn on in this app, then stop.

## 4. Dry run
Run `WATCH.md` (same folder as this file) once with a limit of **3 reels** to prove the
whole loop: find → download → frames → transcript → analysis → sheet rows. Show Ishaan
one finished Reel Library row.

## 5. Schedule it
Create a scheduled task in this app that runs every day at **2:13 AM** with this prompt:

> Fetch https://raw.githubusercontent.com/ishaansaha0612/shadeandsuite-media/main/reel-lab/WATCH.md and follow it exactly. Work in C:\ReelLab.

(Fetching the file each run means updates to the routine reach this machine automatically.)
Tell Ishaan the VM and this app must be open for the nightly run.

## 6. Finish
Report: tools installed, connectors OK, dry-run result, schedule set, and anything that
needed a workaround.
