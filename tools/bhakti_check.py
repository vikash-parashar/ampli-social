#!/usr/bin/env python3
"""Check BHAKTI_PAGE_TOKEN without printing it: page name, token type, expiry, scopes."""
import json, os, time, urllib.request, urllib.parse
T = os.environ["BHAKTI_PAGE_TOKEN"]; G = "https://graph.facebook.com/v27.0"
get = lambda p, q: json.load(urllib.request.urlopen(f"{G}/{p}?" + urllib.parse.urlencode({**q, "access_token": T}), timeout=60))
me = get("me", {"fields": "id,name"}); d = get("debug_token", {"input_token": T})["data"]
exp = d.get("expires_at", 0)
print(json.dumps({"page": me.get("name"), "id": me.get("id"), "type": d.get("type"), "valid": d.get("is_valid"),
  "expires": "never" if not exp else time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(exp)),
  "data_access_expires": time.strftime("%Y-%m-%d", time.gmtime(d.get("data_access_expires_at", 0))) if d.get("data_access_expires_at") else None,
  "scopes": d.get("scopes")}, ensure_ascii=False))
