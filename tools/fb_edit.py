"""Rewrite a posted Facebook video's text with today's post text. Usage: fb_edit.py <spec> <fb_video_id>"""
import json, sys
from meta import call, G, caption
spec = json.load(open(sys.argv[1]))
print(call("POST", f"{G}/{sys.argv[2]}", {"description": caption(spec, "fb")}))
