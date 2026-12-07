"""Automated quality gate for a rendered reel. The independent verifier agent
runs this first, then looks at the frames itself.

usage: python3 verify.py spec.json out_dir/   -> prints JSON, exit 1 on FAIL
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "tools")

# Private names and places live outside this public repo, in
# ~/.shadeandsuite/private.json  {"banned": [["regex", "reason"], ...]}
PRIVATE = os.path.expanduser("~/.shadeandsuite/private.json")
BANNED = [
    (r"guarantee", "no guarantees"),
    (r"\b#1\b|number one|best in texas", "unprovable superlative"),
    (r"\b\d+\s?% (more|increase)", "invented stat"),
    (r"\bmy clients? (said|says|told)|testimonial", "invented testimonial"),
    (r"\bai[- ]generated|chatgpt", "off-brand"),
]
PRICE_TRUTH = {"300": "Founding", "450": "Standard", "30": "Care"}
ALLOWED_NUMBERS = {"300", "450", "30", "3", "1", "2", "24", "7", "15", "40", "5", "48", "10", "945", "287", "0"}


def probe(mp4):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4],
                         capture_output=True, text=True).stdout
    return json.loads(out)


def loudness(mp4):
    r = subprocess.run(["ffmpeg", "-i", mp4, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = re.search(r"mean_volume: (-?[\d.]+)", r)
    mx = re.search(r"max_volume: (-?[\d.]+)", r)
    return float(mean.group(1)) if mean else None, float(mx.group(1)) if mx else None


def frames(mp4, every=0.5):
    d = "/tmp/vf_" + os.path.basename(mp4)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", f"fps={1/every},scale=270:480", os.path.join(d, "%04d.png")])
    return [np.asarray(Image.open(os.path.join(d, f)).convert("L"), dtype=np.float32) for f in sorted(os.listdir(d))]


def all_text(spec):
    bits = []
    for sc in spec["scenes"]:
        for k in ("kicker", "headline", "caption", "sub", "title", "text", "label", "above", "button", "label_text"):
            if sc.get(k):
                bits.append(str(sc[k]))
        for k in ("lines", "items", "big"):
            bits += [str(x) for x in sc.get(k, [])]
        for m in sc.get("messages", []):
            bits.append(m[1])
        for k in ("a", "b"):
            if sc.get(k):
                bits.append(sc[k]["title"])
                bits += sc[k]["items"]
    return bits


def run_tool(path, text, extra=()):
    r = subprocess.run([sys.executable, path, "--json", *extra, "-"], input=text, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"error": r.stderr[-300:]}


def main(spec_path, out_dir):
    spec = json.load(open(spec_path))
    rid = spec["id"]
    mp4 = os.path.join(out_dir, rid + ".mp4")
    fails, warns, info = [], [], {}

    if not os.path.exists(mp4):
        print(json.dumps({"id": rid, "verdict": "FAIL", "fails": ["video not rendered"]})); sys.exit(1)
    if os.path.getmtime(spec_path) > os.path.getmtime(mp4) + 1:
        fails.append("spec was edited after the video was rendered: re-render first")
    p = probe(mp4)
    v = next((s for s in p["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    dur = float(p["format"]["duration"])
    info["duration"] = round(dur, 2)
    if not v or v["width"] != 1080 or v["height"] != 1920:
        fails.append("video must be 1080x1920")
    if v and v.get("codec_name") != "h264":
        fails.append("video codec must be h264")
    if v and eval(v.get("r_frame_rate", "0/1")) < 29:
        fails.append("frame rate under 30")
    if not a:
        fails.append("no audio track")
    if not 7 <= dur <= 45:
        fails.append(f"duration {dur:.1f}s outside 7-45s")
    elif not 12 <= dur <= 32:
        warns.append(f"duration {dur:.1f}s outside the 12-32s sweet spot")
    if os.path.getsize(mp4) > 90 * 1024 * 1024:
        fails.append("file over 90 MB")

    mean, mx = loudness(mp4)
    info["loudness"] = {"mean_db": mean, "max_db": mx}
    if mean is None or mean < -32:
        fails.append("audio is near silent")
    if mx is not None and mx > -0.3:
        warns.append("audio may clip")

    fr = frames(mp4)
    if fr:
        bg = np.median(fr[0])
        ink = np.mean(np.abs(fr[0] - bg) > 40)
        info["frame0_ink"] = round(float(ink), 4)
        if ink < 0.015:
            fails.append("frame 0 has no hook text on screen")
        # change every ~3s
        stale = 0
        for i in range(1, len(fr)):
            diff = np.mean(np.abs(fr[i] - fr[i - 1]))
            stale = stale + 1 if diff < 0.4 else 0
            if stale >= 8:
                fails.append(f"frame barely changes for 4s around {i * 0.5:.1f}s")
                break
        blank = [i * 0.5 for i, f in enumerate(fr) if f.std() < 3]
        if blank:
            fails.append(f"blank frames at {blank[:3]}")

    # content rules
    scenes = spec["scenes"]
    # a result-first opener (phone scene with a headline) counts as the hook
    hook_lines = scenes[0].get("lines", [])
    if scenes[0]["type"] == "phone" and scenes[0].get("headline"):
        hook_lines = [scenes[0]["headline"]]
    elif scenes[0]["type"] != "hook":
        fails.append("first scene must be the hook")
    if scenes[-1]["type"] != "cta":
        fails.append("last scene must be the single call to action")
    hook_words = sum(len(l.split()) for l in hook_lines)
    if hook_words > 12:
        fails.append(f"hook is {hook_words} words (max 12)")
    for i, sc in enumerate(scenes):
        if sc["dur"] > 5.0:
            warns.append(f"scene {i} lasts {sc['dur']}s (over 5s holds attention poorly)")
        if sc.get("caption") and len(sc["caption"].split()) > 12:
            fails.append(f"scene {i} caption over 12 words")
    text = "\n".join(all_text(spec))
    post_caption = spec.get("post", {}).get("caption", "")
    blob = (text + "\n" + post_caption).lower()
    banned = list(BANNED)
    if os.path.exists(PRIVATE):
        banned += [tuple(x) for x in json.load(open(PRIVATE)).get("banned", [])]
    else:
        fails.append("private banned list missing (~/.shadeandsuite/private.json)")
    for pat, why in banned:
        if re.search(pat, blob):
            fails.append(f"banned content: {why}")
    for num in re.findall(r"\$(\d+)", text + post_caption):
        if num not in PRICE_TRUTH and int(num) not in spec.get("example_dollars", []):
            fails.append(f"price ${num} is not a real Shade & Suite price")
    if "—" in text + post_caption or "–" in text + post_caption:
        warns.append("em/en dash in copy (reads machine-written)")
    ctxt = " ".join(scenes[-1].get("big", []) + [scenes[-1].get("sub", ""), scenes[-1].get("button", "")]).lower()
    asks = [x for x in ("preview", "link in bio", "link in our bio", "comment") if x in ctxt]
    if not asks:
        warns.append("CTA scene has no clear ask (DM PREVIEW or link in bio)")

    SCREEN_DOLLARS = {"prices": [220, 170, 85, 55, 65, 45], "steps": [40], "gallery": []}
    for sc in scenes:
        for scr in sc.get("screens", []):
            missing = [d for d in SCREEN_DOLLARS.get(scr, []) if d not in spec.get("example_dollars", [])]
            if missing:
                fails.append(f"phone screen '{scr}' shows ${missing} but example_dollars doesn't list them")
        if sc["type"] == "phone" and "hero" in sc.get("screens", []):
            fails.append("phone scene uses the hero screen (shows the sample site's made-up review count)")
    # the instagram-agent-skill tools
    hs = run_tool(os.path.join(TOOLS, "ig-reel", "hookscore.py"), " ".join(hook_lines))
    try:
        score = hs[0]["score"] if isinstance(hs, list) else hs.get("score", hs.get("results", [{}])[0].get("score"))
    except Exception:
        score = None
    info["hookscore"] = score
    if isinstance(score, (int, float)) and score < 45:
        warns.append(f"hookscore {score} (aim for 50+)")
    det = run_tool(os.path.join(TOOLS, "ig-human", "detect.py"), text + "\n" + post_caption)
    info["human_score"] = det.get("human_score")
    slop = det.get("checks", {}).get("SLOP DENSITY", {})
    if slop.get("score", 100) < 40:
        fails.append("stock AI phrasing: " + slop.get("detail", ""))
    if post_caption:
        cap = run_tool(os.path.join(TOOLS, "ig-caption", "caption.py"), post_caption)
        info["caption_checks"] = {c["check"]: c["status"] for c in cap.get("checks", [])}
        if len(cap.get("hashtags", [])) > 5:
            fails.append("more than 5 hashtags")
        for c in cap.get("checks", []):
            if c["status"] == "FAIL":
                warns.append(f"caption {c['check']}: {c['detail']}")
    else:
        fails.append("no post caption")

    verdict = "FAIL" if fails else "PASS"
    out = dict(id=rid, verdict=verdict, fails=fails, warnings=warns, info=info)
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(out_dir, rid + "_auto.json"), "w"), indent=1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
