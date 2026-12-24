#!/usr/bin/env python3
"""Post work/<id>/final.mp4 as a Facebook Reel and an Instagram Reel. Stdlib only.
Env: META_PAGE_TOKEN (Page access token of "Ampli Apps"). Usage: meta.py <spec> <work> [fb|ig|both]
Prints JSON {"fb": <video id>, "ig": <media id>}."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error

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

def caption(spec):
    prod = json.load(open("products.json"))[spec["product"]]
    tags = prod["tags"] + ["ampli"]
    c = spec.get("caption", spec["title"]) + "\n\n"
    if prod.get("link"): c += f"{prod['title']} on Google Play (link in bio)\n"
    c += "A product by AMPLI · ampliapps.in\n\n" + " ".join("#" + t.replace(" ", "") for t in tags[:8])
    return c

def fb_reel(path, text):
    vid = call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "start"})["video_id"]
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        call("POST", f"https://rupload.facebook.com/video-upload/{V}/{vid}", data=f.read(),
             headers={"offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"})
    call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "finish", "video_id": vid,
         "video_state": "PUBLISHED", "description": text})
    return vid

def ig_reel(path, text):
    c = call("POST", f"{G}/{IG_USER}/media", {"media_type": "REELS", "upload_type": "resumable",
             "caption": text, "share_to_feed": "true"})
    cid = c["id"]; size = os.path.getsize(path)
    with open(path, "rb") as f:
        call("POST", f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}", data=f.read(),
             headers={"offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"})
    for _ in range(60):  # wait up to ~10 min for processing
        st = call("GET", f"{G}/{cid}", {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": raise SystemExit(f"ig processing error: {st.get('status')}")
        time.sleep(10)
    return call("POST", f"{G}/{IG_USER}/media_publish", {"creation_id": cid})["id"]

def main(spec_path, work, which="both"):
    spec = json.load(open(spec_path)); path = f"{work}/final.mp4"; text = caption(spec); out = {}
    if which in ("fb", "both"): out["fb"] = fb_reel(path, text)
    if which in ("ig", "both"): out["ig"] = ig_reel(path, text)
    print(json.dumps(out)); return out

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "both")
