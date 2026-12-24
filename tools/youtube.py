#!/usr/bin/env python3
"""Upload work/<id>/final.mp4 to YouTube (Shorts if 9x16). Stdlib only.
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Usage: youtube.py <spec> <work>"""
import json, os, sys, urllib.request, urllib.parse, urllib.error

CLIENT_ID = "961467669419-vg43b8612c99c9bp6kqn8e8nnme5i451.apps.googleusercontent.com"  # GCP "Ampli", client "ampli-social"

def token():
    e = {k: os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")}
    if not e["YT_CLIENT_ID"].endswith(".apps.googleusercontent.com"):  # client ID is public; fall back to ours
        e["YT_CLIENT_ID"] = CLIENT_ID
    d = urllib.parse.urlencode({"client_id": e["YT_CLIENT_ID"], "client_secret": e["YT_CLIENT_SECRET"],
        "refresh_token": e["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    try:
        return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
    except urllib.error.HTTPError as x:  # Google's error body names the problem, never the secret
        sys.stderr.write(f"youtube token refresh failed {x.code}: {x.read().decode()[:300]}\n"
            f"(client_id len {len(e['YT_CLIENT_ID'])} ends .apps.googleusercontent.com: {e['YT_CLIENT_ID'].endswith('.apps.googleusercontent.com')}, "
            f"secret len {len(e['YT_CLIENT_SECRET'])} starts GOCSPX: {e['YT_CLIENT_SECRET'].startswith('GOCSPX')}, "
            f"refresh len {len(e['YT_REFRESH_TOKEN'])} starts 1//: {e['YT_REFRESH_TOKEN'].startswith('1//')})\n")
        raise SystemExit(1)

def main(spec_path, work):
    spec = json.load(open(spec_path)); prod = json.load(open("products.json"))[spec["product"]]
    tags = prod["tags"] + ["ampli"]
    desc = spec.get("caption", "") + "\n\n"
    if prod["link"]: desc += f"{prod['title']} on Google Play: {prod['link']}\n"
    desc += "A product by AMPLI · ampliapps.in\n\n" + " ".join("#" + t for t in tags)
    body = {"snippet": {"title": spec["title"][:100], "description": desc, "tags": tags, "categoryId": "28" if spec["product"] != "dnd" else "20"},
            "status": {"privacyStatus": spec.get("privacy", "public"), "selfDeclaredMadeForKids": False}}
    at = token(); path = f"{work}/final.mp4"; size = os.path.getsize(path)
    req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(body).encode(), method="POST", headers={"Authorization": f"Bearer {at}",
        "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = urllib.request.urlopen(req).headers["Location"]
    with open(path, "rb") as f:
        up = urllib.request.Request(loc, data=f.read(), method="PUT", headers={"Authorization": f"Bearer {at}", "Content-Type": "video/mp4"})
        vid = json.load(urllib.request.urlopen(up))["id"]
    print(vid); return vid

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
