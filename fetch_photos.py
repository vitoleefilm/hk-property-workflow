#!/usr/bin/env python3
"""
Fetch real news/press photographs of Hong Kong buildings, companies, and people:
1. Extract exact press photos (`og:image` / `twitter:image`) from news article URLs.
2. Search Bing Images (`images/async`) and Wikimedia Commons for any building/company/person.
"""
import argparse
import html as html_lib
import json
import os
import re
import subprocess
import time
import urllib.parse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
WIKI_UA = "HKPropertyWorkflowTool/1.0 (https://github.com/local-tool; contact@local.invalid)"

def extract_og_images(article_url):
    out = subprocess.run(
        ["curl", "-sS", "-L", "--max-time", "15", "-A", UA, "-H", "Accept-Language: zh-HK,zh-TW;q=0.9", article_url],
        capture_output=True, text=True, timeout=20
    ).stdout
    urls = []
    for pat in [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)["\']',
    ]:
        for m in re.finditer(pat, out, re.I):
            u = html_lib.unescape(m.group(1)).strip()
            if u.startswith("http") and u not in urls:
                urls.append(u)
    return [{"url": u, "src": "og:image"} for u in urls]

def search_bing_async(query, limit=10):
    url = "https://www.bing.com/images/async?" + urllib.parse.urlencode({
        "q": query,
        "first": 1,
        "count": 20,
        "mmasync": 1,
    })
    out = subprocess.run(
        ["curl", "-sS", "-L", "--max-time", "15", "-A", UA, "-H", "Accept-Language: zh-HK,zh-TW;q=0.9,en;q=0.8", url],
        capture_output=True, text=True, timeout=20
    ).stdout
    urls = []
    for m in re.finditer(r'm="(\{[^"]*?murl[^"]*?\})"', out):
        try:
            obj = json.loads(html_lib.unescape(m.group(1)))
            u = obj.get("murl", "")
            if u.startswith("http") and not any(skip in u.lower() for skip in ["bing.com", "favicon", "shutterstock", "istockphoto", "gettyimages", "alamy", "123rf", "dreamstime"]):
                urls.append({"url": u, "src": "bing"})
        except Exception:
            pass
    seen = set()
    dedup = []
    for item in urls:
        if item["url"] not in seen:
            seen.add(item["url"])
            dedup.append(item)
    return dedup[:limit]

def search_wikimedia(query, limit=6):
    p = urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "6",
        "srlimit": limit,
        "format": "json",
    })
    out = subprocess.run(["curl", "-sS", "-L", "--max-time", "15", "-A", WIKI_UA, f"https://commons.wikimedia.org/w/api.php?{p}"], capture_output=True, text=True, timeout=20).stdout
    if not out.strip().startswith("{"):
        return []
    titles = [x["title"] for x in json.loads(out).get("query", {}).get("search", [])]
    if not titles:
        return []
    time.sleep(0.6)
    p2 = urllib.parse.urlencode({
        "action": "query",
        "titles": "|".join(titles),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 1280,
        "format": "json",
    })
    out2 = subprocess.run(["curl", "-sS", "-L", "--max-time", "15", "-A", WIKI_UA, f"https://commons.wikimedia.org/w/api.php?{p2}"], capture_output=True, text=True, timeout=20).stdout
    if not out2.strip().startswith("{"):
        return []
    res = []
    for pg in json.loads(out2).get("query", {}).get("pages", {}).values():
        ii = pg.get("imageinfo", [{}])[0]
        if ii.get("mime", "").startswith("image/") and ii.get("width", 0) >= 600:
            res.append({"url": ii.get("thumburl") or ii.get("url"), "src": "wikimedia"})
    return res

def download_first_valid(candidates, out_path, min_bytes=20000):
    from PIL import Image
    for c in candidates:
        tmp = out_path + ".tmp"
        ua = WIKI_UA if c["src"] == "wikimedia" else UA
        try:
            res = subprocess.run(
                ["curl", "-sS", "-L", "--max-time", "12", "-A", ua, c["url"], "-o", tmp],
                capture_output=True, timeout=15
            )
            if res.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) >= min_bytes:
                with Image.open(tmp) as im:
                    w, h = im.size
                    if w >= 450 and h >= 280:
                        im.convert("RGB").save(out_path, "JPEG", quality=93)
                        os.remove(tmp)
                        return {"saved": out_path, "w": w, "h": h, "url": c["url"], "src": c["src"]}
        except Exception:
            pass
        if os.path.exists(tmp):
            os.remove(tmp)
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", help="Search keywords for building, company, or person")
    ap.add_argument("--article-url", help="Extract press og:image directly from a news article URL")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cands = []
    if args.article_url:
        cands.extend(extract_og_images(args.article_url))
    if args.query:
        cands.extend(search_bing_async(args.query, limit=10))
        if len(cands) < 3:
            cands.extend(search_wikimedia(args.query, limit=5))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    info = download_first_valid(cands, args.out)
    if info:
        print(json.dumps(info, ensure_ascii=False))
    else:
        print(json.dumps({"error": "no valid high-res image found", "tried": len(cands)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
