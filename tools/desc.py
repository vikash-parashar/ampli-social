"""Shared post text: caption, Play link for this app, every live Ampli app with its link and what it does, hashtags."""
import json

def build(spec, where="yt"):
    P = json.load(open("products.json")); me = P[spec["product"]]
    tags = me["tags"] + ["ampli", "ampliapps"]
    t = spec.get("caption", spec["title"]) + "\n\n"
    if me.get("link"):
        t += f"▶ Download {me['title']} free on Google Play: {me['link']}\n"
        if where == "ig": t += "(link in bio)\n"
    else:
        t += f"⏳ {me['title']} is coming soon on Google Play.\n"
    t += "\nApps by AMPLI on Google Play:\n"
    for k, a in P.items():
        if a.get("link"): t += f"• {a['title']}: {a.get('about','')}\n  {a['link']}\n"
    soon = [a["title"] for a in P.values() if not a.get("link")] + ["Mehfil", "Joining"]
    t += "Coming soon: " + ", ".join(soon) + "\n"
    t += "\nA product by AMPLI · ampliapps.in\n\n"
    if where == "yt": tags = ["shorts"] + tags
    t += " ".join("#" + x for x in tags[:10])
    return t, tags
