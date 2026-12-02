import json, os, re, urllib.parse, urllib.request

HEADERS = {"User-Agent": "TQNDigitalMuseum/1.0 (historical archive)"}


def wiki_api(lang, params):
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


# 1. Fetch official TQN logo URL from VI & EN Wikipedia (File:Logo CLB Than Quảng Ninh.svg & File:Than Quang Ninh FC logo.svg)
os.makedirs("public", exist_ok=True)
logo_downloaded = False
for lang, fname in [
    ("vi", "File:Logo CLB Than Quảng Ninh.svg"),
    ("en", "File:Than Quang Ninh FC logo.svg"),
    ("vi", "File:Than Quang Ninh.png"),
]:
    try:
        res = wiki_api(lang, {"action": "query", "titles": fname, "prop": "imageinfo", "iiprop": "url|mime|size", "format": "json"})
        for pg in res.get("query", {}).get("pages", {}).values():
            ii = pg.get("imageinfo", [])
            if ii:
                img_url = ii[0]["url"]
                mime = ii[0].get("mime", "")
                print(f"[LOGO FOUND] {lang} {fname} -> {img_url} ({mime})")
                ext = "svg" if "svg" in mime or img_url.endswith(".svg") else "png"
                out_path = os.path.join("public", f"tqn-logo.{ext}")
                req = urllib.request.Request(img_url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                with open(out_path, "wb") as f:
                    f.write(data)
                print(f"  -> Saved {len(data)} bytes to {out_path}")
                if not logo_downloaded:
                    logo_downloaded = True
    except Exception as e:
        print(f"[LOGO ERR] {lang} {fname}: {e}")

# Also download crisp PNG version from Flashscore as backup/favicon
try:
    fs_logo = "https://static.flashscore.com/res/image/data/nuaYH6jT-C4Gy76Mc.png"
    req = urllib.request.Request(fs_logo, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = r.read()
    with open(os.path.join("public", "tqn-logo-fs.png"), "wb") as f:
        f.write(data)
    print(f"[FS LOGO] Saved {len(data)} bytes to public/tqn-logo-fs.png")
except Exception as e:
    print("[FS LOGO ERR]", e)

# 2. Check Wikipedia Cup 2016 & Super Cup 2016 pages for real scorers & minutes!
for lang, title in [
    ("vi", "Giải bóng đá Cúp Quốc gia 2016"),
    ("vi", "Siêu cúp Bóng đá Quốc gia 2016"),
    ("en", "2016 Vietnamese Cup"),
    ("en", "2016 Vietnamese Super Cup"),
]:
    try:
        res = wiki_api(lang, {"action": "parse", "page": title, "redirects": 1, "prop": "wikitext", "format": "json"})
        wt = res.get("parse", {}).get("wikitext", {}).get("*", "")
        print(f"\n[WIKI {lang.upper()}] {title}: len={len(wt)}")
        with open(os.path.join("scripts", f"wiki_{lang}_{re.sub(r'[^a-zA-Z0-9]+','_',title)}.txt"), "w", encoding="utf-8") as f:
            f.write(wt)
    except Exception as e:
        print(f"[WIKI ERR] {lang} {title}: {e}")

# 3. Check how many TQN Wikipedia player pages (EN + VI) have season-by-season Career statistics tables!
wiki_raw = json.load(open("scripts/raw_wiki_and_early_tm.json", encoding="utf-8"))
titles_en = [w["wiki_title"] for w in wiki_raw["wiki_players"]]
has_table_en = []
for i in range(0, len(titles_en), 25):
    q = wiki_api("en", {"action": "query", "titles": "|".join(titles_en[i:i+25]), "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json"})
    for pg in q.get("query", {}).get("pages", {}).values():
        revs = pg.get("revisions", [])
        wt = revs[0]["slots"]["main"]["*"] if revs else ""
        if "career statistics" in wt.lower() and ("2014" in wt or "2015" in wt or "2016" in wt or "2017" in wt or "2018" in wt):
            has_table_en.append(pg["title"])
print(f"\n[WIKI EN] Players with season-by-season Career statistics tables ({len(has_table_en)}):", has_table_en)

# Check VI Wiki too for top TQN players!
players = json.load(open("src/data/players.json", encoding="utf-8"))
vn_titles = [re.sub(r"\s*\(\d{4}\)$", "", p["full_name"]) for p in players if not p["is_foreign"]]
has_table_vi = []
for i in range(0, len(vn_titles), 25):
    q = wiki_api("vi", {"action": "query", "titles": "|".join(vn_titles[i:i+25]), "redirects": 1, "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json"})
    for pg in q.get("query", {}).get("pages", {}).values():
        revs = pg.get("revisions", [])
        wt = revs[0]["slots"]["main"]["*"] if revs else ""
        if ("thống kê sự nghiệp" in wt.lower() or "câu lạc bộ" in wt.lower()) and "than quảng ninh" in wt.lower() and ("2014" in wt or "2015" in wt or "2016" in wt or "2017" in wt or "2018" in wt):
            has_table_vi.append(pg["title"])
print(f"[WIKI VI] Players with season-by-season tables ({len(has_table_vi)}):", has_table_vi)
