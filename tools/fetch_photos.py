"""Real photos from Wikimedia Commons, with their licences written down.

    python tools/fetch_photos.py search            list candidates for every slot
    python tools/fetch_photos.py preview           small thumbnails of the candidates, to look at
    python tools/fetch_photos.py get slot=N ...    keep candidate N for a slot

Only public domain, CC0, CC BY and CC BY-SA files are listed. Every download goes into its own new folder.
Kept photos are re-saved as JPEG into assets/photos/ with assets/photos/CREDITS.md beside them.
"""
import json
import re
import sys
import tempfile
import time
from html import unescape
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets" / "raw"
KEEP = ROOT / "assets" / "photos"
FOUND = RAW / "candidates.json"
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "video-asset-fetcher/1.0"}  # generic on purpose: no personal details

SLOTS = {
    "earth": ["The Blue Marble Apollo 17"],
    "vacuum": ["vintage vacuum cleaner", "old Hoover vacuum cleaner", "Staubsauger Museum alt"],
    "bouquet": ["bouquet of roses", "bunch of tulips bouquet", "florist bouquet wrapped"],
    "pizza": ["pizza margherita", "pepperoni pizza", "whole pizza on plate"],
    "mints": ["starlight mints", "peppermint candy", "mint sweets"],
    "alarm": ["fire alarm pull station", "fire alarm break glass call point", "pull down fire alarm handle"],
}
OK_LICENCE = re.compile(r"^(public domain|pd|cc0|cc[ -]by([ -]sa)?[ -]\d)", re.I)


def clean(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html or "")).split())


def get(url, **kw):
    for wait in (0, 5, 15, 30):
        time.sleep(wait or 1)
        r = requests.get(url, headers=HEADERS, timeout=60, **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
    raise SystemExit("Wikimedia keeps answering 429 (too many requests); try again later")


def search():
    found = {}
    for slot, queries in SLOTS.items():
        rows, seen = [], set()
        for query in queries:
            pages = get(API, params={
                "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 30,
                "gsrsearch": f"filetype:bitmap {query}", "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280}).json().get("query", {}).get("pages", {})
            kept = 0
            for page in sorted(pages.values(), key=lambda p: p.get("index", 0)):
                info = page["imageinfo"][0]
                meta = {k: v.get("value", "") for k, v in info.get("extmetadata", {}).items()}
                licence = meta.get("LicenseShortName", "")
                if page["title"] in seen or kept >= 4 or not OK_LICENCE.match(licence) or re.search(r"nc|nd", licence, re.I):
                    continue
                if info["mime"] not in ("image/jpeg", "image/png") or info["width"] < 900:
                    continue
                seen.add(page["title"])
                kept += 1
                rows.append({"title": page["title"], "licence": licence, "licence_url": meta.get("LicenseUrl", ""),
                             "author": clean(meta.get("Artist"))[:120] or "unknown", "page": info["descriptionurl"],
                             "url": info.get("thumburl") or info["url"], "size": [info["width"], info["height"]]})
        found[slot] = rows[:12]
        print(f"== {slot}")
        for i, r in enumerate(found[slot]):
            print(f"  {i:2} {r['licence']:14} {r['size'][0]}x{r['size'][1]}  {r['title'][5:75]}  | {r['author'][:30]}")
    RAW.mkdir(parents=True, exist_ok=True)
    FOUND.write_text(json.dumps(found, indent=1), encoding="utf-8")


def download(url, label):
    folder = Path(tempfile.mkdtemp(prefix=f"{label}-", dir=RAW))
    path = folder / ("image" + (".png" if url.lower().endswith(".png") else ".jpg"))
    path.write_bytes(get(url).content)
    return path


def preview(picks):
    """preview slot=0,2,3 ... : thumbnails of only those candidates, slowly, to stay within the limits."""
    from PIL import ImageDraw
    found = json.loads(FOUND.read_text(encoding="utf-8"))
    wanted = [(p.split("=")[0], [int(n) for n in p.split("=")[1].split(",")]) for p in picks]
    sheet = Image.new("RGB", (6 * 240, len(wanted) * 220), "white")
    cache = RAW / "previews"
    cache.mkdir(parents=True, exist_ok=True)
    for row, (slot, numbers) in enumerate(wanted):
        for col, i in enumerate(numbers):
            small = cache / f"{slot}-{i}.png"
            x, y = col * 240, row * 220
            ImageDraw.Draw(sheet).text((x + 8, y + 6), f"{slot} {i}", fill="black")
            if not small.exists():
                time.sleep(4)
                try:
                    im = Image.open(download(re.sub(r"/\d+px-", "/330px-", found[slot][i]["url"]), f"preview-{slot}"))
                    im = im.convert("RGB")
                except (requests.HTTPError, OSError, SystemExit) as err:
                    print(slot, i, "skipped:", type(err).__name__)
                    continue
                im.thumbnail((232, 190))
                im.save(small)
            sheet.paste(Image.open(small), (x + 4, y + 24))
    (ROOT / "out").mkdir(exist_ok=True)
    sheet.save(ROOT / "out" / "photo_candidates.png")
    print("out/photo_candidates.png")


def keep(choices):
    found = json.loads(FOUND.read_text(encoding="utf-8"))
    KEEP.mkdir(parents=True, exist_ok=True)
    index = KEEP / "photos.json"
    photos = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
    for choice in choices:
        slot, number = choice.split("=")
        r = found[slot][int(number)]
        im = Image.open(download(r["url"], slot)).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(KEEP / f"{slot}.jpg", quality=90)
        photos[slot] = {k: r[k] for k in ("title", "author", "licence", "licence_url", "page")}
        print(slot, "->", r["title"])
    index.write_text(json.dumps(photos, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# Photo credits", "", "All from Wikimedia Commons. Resized (and in the video, cropped and framed).", ""]
    lines += [f"- **{slot}**: [{p['title'][5:]}]({p['page']}) by {p['author']}, "
              f"{p['licence']}{' (' + p['licence_url'] + ')' if p['licence_url'] else ''}" for slot, p in sorted(photos.items())]
    (KEEP / "CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "search"
    if command == "search":
        search()
    elif command == "preview":
        preview(sys.argv[2:])
    else:
        keep(sys.argv[2:])
