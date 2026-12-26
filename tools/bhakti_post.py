#!/usr/bin/env python3
"""Post Bhakti Katha reels to the Facebook Page "भक्ति कथा - Bhakti Katha". Stdlib only.
Env BHAKTI_PAGE_TOKEN = Page access token of that page (kept apart from the Ampli token, no Ampli links).
Usage: bhakti_post.py content/bhakti-katha/queue/<id>.json   (json: {"file": "...mp4", "caption": "..."})
Prints the reel id; the workflow then moves the json to posted/."""
import json, os, sys, urllib.request, urllib.parse, urllib.error
V = "v27.0"; G = f"https://graph.facebook.com/{V}"; TOK = os.environ["BHAKTI_PAGE_TOKEN"]

def call(method, url, params=None, data=None, headers=None):
    q = dict(params or {}); q["access_token"] = TOK
    if method == "GET": url += "?" + urllib.parse.urlencode(q); body = None
    else: body = data if data is not None else urllib.parse.urlencode(q).encode()
    h = dict(headers or {})
    if data is not None: h["Authorization"] = f"OAuth {TOK}"
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, method=method, headers=h), timeout=600))
    except urllib.error.HTTPError as e: raise SystemExit(f"meta {method} {url.split('?')[0]} -> {e.code}: {e.read().decode()[:400]}")

def main(spec_path):
    spec = json.load(open(spec_path)); path = spec["file"]
    me = call("GET", f"{G}/me", {"fields": "id,name"}); page = me["id"]
    if "Bhakti" not in me.get("name", ""): raise SystemExit(f"token is not for the Bhakti Katha page: {me.get('name')}")
    vid = call("POST", f"{G}/{page}/video_reels", {"upload_phase": "start"})["video_id"]
    with open(path, "rb") as f: blob = f.read()
    call("POST", f"https://rupload.facebook.com/video-upload/{V}/{vid}", data=blob,
         headers={"offset": "0", "file_size": str(len(blob)), "Content-Type": "application/octet-stream"})
    call("POST", f"{G}/{page}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED", "description": spec["caption"]})
    print(json.dumps({"page": page, "reel": vid}))

if __name__ == "__main__": main(sys.argv[1])
