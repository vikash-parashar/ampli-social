#!/usr/bin/env python3
"""Post work/<id>/final.mp4 as a Facebook Reel and an Instagram Reel. Stdlib only.
Env: META_PAGE_TOKEN (Page access token of "Ampli Apps"). Usage: meta.py <spec> <work> [fb|ig|both] [fb_video_id]
Instagram gets its own re-encode (IG rejects some files Facebook accepts).
Prints JSON {"fb": <video id>, "ig": <media id>}."""
import json, os, sys, time, subprocess, urllib.request, urllib.parse, urllib.error

V = "v27.0"
PAGE_ID = "1536620762865221"      # Facebook Page "Ampli Apps"
IG_USER = "17841474399886231"     # Instagram @ampli.apps (Business, linked to the Page)
G = f"https://graph.facebook.com/{V}"

def call(method, url, params=None, data=None, headers=None):
    tok = os.environ["META_PAGE_TOKEN"]
    q = dict(params or {}); q["access_token"] = tok
    full = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(q) if method == "GET" else url
    body = data
    if method == "POST" and data is None:
        body = urllib.parse.urlencode(q).encode()
    h = dict(headers or {})
    if data is not None:
        h["Authorization"] = f"OAuth {tok}"
    req = urllib.request.Request(full, data=body, method=method, headers=h)
    try:
        return json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"meta {method} {url.split('?')[0]} -> {e.code}: {e.read().decode()[:500]}")

def caption(spec, where="fb"):
    import desc as D
    return D.build(spec, where)[0]

def fb_reel(path, text):
    vid = call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "start"})["video_id"]
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        call("POST", f"https://rupload.facebook.com/video-upload/{V}/{vid}", data=f.read(),
             headers={"offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"})
    call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "finish", "video_id": vid,
         "video_state": "PUBLISHED", "description": text})
    return vid

def fb_source(vid):
    for _ in range(40):  # FB needs a moment to process before the source URL exists
        src = call("GET", f"{G}/{vid}", {"fields": "source,status"}).get("source")
        if src: return src
        time.sleep(15)
    raise SystemExit("facebook video has no source url yet")

def ig_safe(path):
    """Re-encode to Instagram's Reels spec (H.264 high@4.1, <=8 Mbps, closed GOP, AAC 48 kHz stereo)."""
    out = path.replace("final.mp4", "ig.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease:in_range=auto:out_range=tv,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30",
        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "medium", "-crf", "21", "-maxrate", "8M", "-bufsize", "16M",
        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-flags", "+cgop", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
        "-movflags", "+faststart", out], check=True)
    subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,bit_rate:stream=codec_name,profile,width,height,pix_fmt,sample_rate",
        "-of", "compact", out], stdout=sys.stderr)
    return out

def ig_reel(path, text):
    path = ig_safe(path); size = os.path.getsize(path)
    cid = call("POST", f"{G}/{IG_USER}/media", {"media_type": "REELS", "upload_type": "resumable",
             "caption": text, "share_to_feed": "true", "thumb_offset": "600"})["id"]
    data = open(path, "rb").read()
    for attempt in range(3):  # Instagram's upload host sometimes answers ProcessingFailedError; a fresh container usually works
        try:
            call("POST", f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}", data=data,
                 headers={"offset": "0", "file_size": str(size)}); break
        except SystemExit as e:
            if attempt == 2: raise
            sys.stderr.write(f"ig upload retry {attempt + 1}: {e}\n"); time.sleep(20)
            cid = call("POST", f"{G}/{IG_USER}/media", {"media_type": "REELS", "upload_type": "resumable",
                     "caption": text, "share_to_feed": "true", "thumb_offset": "600"})["id"]
    for _ in range(60):  # wait up to ~10 min for processing
        st = call("GET", f"{G}/{cid}", {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": raise SystemExit(f"ig processing error: {st.get('status')}")
        time.sleep(10)
    return call("POST", f"{G}/{IG_USER}/media_publish", {"creation_id": cid})["id"]

def main(spec_path, work, which="both", fb_vid=""):
    spec = json.load(open(spec_path)); path = f"{work}/final.mp4"; text = caption(spec); out = {}; ok = True
    try:
        if which in ("fb", "both"): fb_vid = out["fb"] = fb_reel(path, text)
        if which in ("ig", "both"): out["ig"] = ig_reel(path, caption(spec, "ig"))
    except SystemExit as e:
        sys.stderr.write(f"{e}\n"); ok = False
    print(json.dumps(out)); return ok

if __name__ == "__main__":
    a = sys.argv
    sys.exit(0 if main(a[1], a[2], a[3] if len(a) > 3 else "both", a[4] if len(a) > 4 else "") else 1)
