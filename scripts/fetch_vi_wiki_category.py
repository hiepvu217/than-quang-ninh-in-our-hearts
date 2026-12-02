import json, os, re, time, urllib.parse, urllib.request

HEADERS = {"User-Agent": "TQNDigitalMuseum/1.0 (historical non-commercial archive)"}
OUT_VI_CAT = os.path.join("scripts", "raw_wiki_vi_club_tables.json")


def wiki_api(lang, params):
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if "429" in str(e):
                time.sleep(3 * (attempt + 1))
            else:
                return {}
    return {}


def main():
    res = wiki_api(
        "vi",
        {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": "Thể loại:Cầu thủ câu lạc bộ bóng đá Than Quảng Ninh",
            "cmlimit": "500",
            "format": "json",
        },
    )
    titles = [m["title"] for m in res.get("query", {}).get("categorymembers", [])]
    print(f"[VI WIKI CATEGORY] Found {len(titles)} members!")

    # Fetch wikitext + pageimages in polite batches of 15
    pages_out = {}
    for i in range(0, len(titles), 15):
        time.sleep(1.5)
        batch = titles[i : i + 15]
        q = wiki_api(
            "vi",
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "revisions|pageimages",
                "rvprop": "content",
                "rvslots": "main",
                "pithumbsize": "400",
                "format": "json",
            },
        )
        for pg in q.get("query", {}).get("pages", {}).values():
            t = pg.get("title", "")
            revs = pg.get("revisions", [])
            wt = revs[0]["slots"]["main"]["*"] if revs else ""
            thumb = pg.get("thumbnail", {}).get("source")
            if thumb and thumb.lower().endswith(".svg.png"):
                thumb = None
            # Extract all wikitable blocks containing "Than Quảng Ninh" or "V.League"
            tables = []
            for m in re.finditer(r"\{\|[^\n]*wikitable[\s\S]*?\|\}", wt, re.I):
                tb = m.group(0)
                if "than quảng ninh" in tb.lower() or "than quang ninh" in tb.lower():
                    tables.append(tb)
            pages_out[t] = {
                "title": t,
                "clean_name": re.sub(r"\s*\([^)]*\)$", "", t).strip(),
                "photo_url": thumb,
                "tqn_tables": tables,
            }
    with_tbl = [k for k, v in pages_out.items() if v["tqn_tables"]]
    with_img = [k for k, v in pages_out.items() if v["photo_url"]]
    print(f"Extracted {len(pages_out)} VI Wiki players | with TQN season tables: {len(with_tbl)} | with photos: {len(with_img)}")
    print("Players with TQN season tables:", sorted(with_tbl))

    with open(OUT_VI_CAT, "w", encoding="utf-8") as f:
        json.dump(pages_out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
