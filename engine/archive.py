"""Fetch public-domain footage and photos for documentaries, and keep a credits list.

Sources (all allowed by the repo's cloud environment):
  * NASA Image and Video Library (images-api.nasa.gov): NASA media is generally not copyrighted.
    Don't use the NASA logo or imply NASA endorses the channel.
  * Wikimedia Commons: only files whose licence is Public domain, CC0, CC BY or CC BY-SA (credit the author).
  * US National Archives catalog: US government records, generally public domain.
Never use footage from other YouTubers, news channels, films or TV shows.
"""
import json, os, re, urllib.parse, urllib.request

UA = {"User-Agent": "InThisTownDocs/1.0 (educational documentary; public-domain media)"}

def _get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)

def _json(url): return json.load(_get(url))

class Credits:
    """Collects one line per source file; written to credits.json and used for the video description."""
    def __init__(self, path):
        self.path = path
        self.items = json.load(open(path)) if os.path.exists(path) else {}
    def add(self, key, **info):
        self.items[key] = info; json.dump(self.items, open(self.path, "w"), indent=1)
    def lines(self):
        out = []
        for k, v in self.items.items():
            out.append(f"{v.get('source')}: {v.get('title', k)} ({k})" + (f", {v['author']}, {v['license']}" if v.get("license") not in (None, "Public domain") else ""))
        return out

# ---------------------------------------------------------------- NASA
def nasa_search(q, media="image", n=20):
    d = _json("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": media}))
    return [it["data"][0] for it in d["collection"]["items"][:n]]

def nasa_fetch(nasa_id, dest_dir, credits=None, media="image", prefer=None):
    """Download one NASA item. Images prefer ~large then ~orig; videos prefer ~medium, ~small, then ~orig."""
    os.makedirs(dest_dir, exist_ok=True)
    prefer = prefer or (["~large.jpg", "~orig.jpg", "~medium.jpg"] if media == "image" else ["~medium.mp4", "~small.mp4", "~orig.mp4", "~mobile.mp4"])
    urls = [it["href"] for it in _json(f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nasa_id)}")["collection"]["items"]]
    pick = next((u for p in prefer for u in urls if u.endswith(p)), None)
    if pick is None: raise RuntimeError(f"no {media} file for {nasa_id}: {urls[:6]}")
    pick = pick.replace("http://", "https://").replace(" ", "%20")
    ext = os.path.splitext(pick)[1]
    out = os.path.join(dest_dir, re.sub(r"[^A-Za-z0-9_.-]", "_", nasa_id) + ext)
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        with _get(pick, timeout=600) as r, open(out, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b)
    if credits is not None:
        meta = nasa_search(nasa_id, media, 3)
        m = next((x for x in meta if x.get("nasa_id") == nasa_id), meta[0] if meta else {})
        credits.add(nasa_id, source="NASA", title=m.get("title", nasa_id), date=m.get("date_created", "")[:10], license="Public domain")
    return out

# ---------------------------------------------------------------- Wikimedia Commons
OK_LICENSES = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? [0-9.]+)", re.I)

def commons_fetch(file_title, dest_dir, credits=None, width=2400):
    """Download a Commons file (e.g. 'File:Titanic in color.png') if its licence is PD, CC0, CC BY or CC BY-SA."""
    os.makedirs(dest_dir, exist_ok=True)
    q = {"action": "query", "titles": file_title, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": width, "format": "json"}
    d = _json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q))
    page = next(iter(d["query"]["pages"].values())); ii = page["imageinfo"][0]; md = ii.get("extmetadata", {})
    lic = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", "")).strip()
    if not OK_LICENSES.match(lic): raise RuntimeError(f"licence not allowed for {file_title}: {lic!r}")
    url = ii.get("thumburl") or ii["url"]
    out = os.path.join(dest_dir, re.sub(r"[^A-Za-z0-9_.-]", "_", file_title.split(":", 1)[-1]))
    if not os.path.exists(out):
        with _get(url, timeout=300) as r, open(out, "wb") as f: f.write(r.read())
    if credits is not None:
        author = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:80]
        credits.add(file_title, source="Wikimedia Commons", title=file_title, author=author, license=lic)
    return out
