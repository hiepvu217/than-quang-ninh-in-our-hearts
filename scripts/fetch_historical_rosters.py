import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "ThanQuangNinhMuseum/1.0 (https://than-quang-ninh-in-our-hearts.vercel.app)"
OUT_PATH = Path("scripts/raw_historical_rosters.json")


def fetch_json(url, max_retries=4):
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < max_retries - 1:
                wait = 2.0 * (attempt + 1)
                print(f"  [429] Sleeping {wait}s before retry...")
                time.sleep(wait)
                continue
            raise
    return {}


def parse_fs_players(txt):
    out = []
    for m in re.finditer(r"\{\{[Ff]s player\s*\|([^}]*(?:\{\{[^}]*\}\}[^}]*)*)\}\}", txt):
        body = m.group(1)
        fields = {}
        parts = re.split(r"\|(?![^\[]*\]\])", body)
        for p in parts:
            if "=" in p:
                k, v = p.split("=", 1)
                fields[k.strip().lower()] = v.strip()
        nm = fields.get("name", "")
        # Extract first wiki target if linked
        target_m = re.search(r"\[\[([^|\]]+)(?:\|[^\]]+)?\]\]", nm)
        wiki_target = target_m.group(1).strip() if target_m else None
        nm = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", nm)
        nm = re.sub(r"\[\[([^\]]+)\]\]", r"\1", nm)
        nm = re.sub(r"<[^>]+>.*?</[^>]+>", "", nm)
        nm = re.sub(r"<[^>]+>", "", nm)
        nm = re.sub(r"\{\{[^}]+\}\}", "", nm)
        nm = nm.replace("''", "").strip()
        if nm:
            out.append({
                "no": fields.get("no", "").strip(),
                "nat": fields.get("nat", "").strip(),
                "pos": fields.get("pos", "").strip(),
                "name": nm,
                "wiki_target": wiki_target,
            })
    return out


def get_rev_before(lang, title, ts):
    params = {
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvprop": "ids|timestamp|content",
        "rvslots": "main",
        "rvstart": ts,
        "rvdir": "older",
        "rvlimit": "1",
        "format": "json",
    }
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    d = fetch_json(url)
    time.sleep(0.45)
    page = next(iter(d.get("query", {}).get("pages", {}).values()), {})
    revs = page.get("revisions", [])
    return revs[0] if revs else None


def get_current_page(lang, title):
    params = {
        "action": "query",
        "titles": title,
        "prop": "revisions|pageimages",
        "rvprop": "content",
        "rvslots": "main",
        "piprop": "thumbnail",
        "pithumbsize": "500",
        "redirects": "1",
        "format": "json",
    }
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    d = fetch_json(url)
    time.sleep(0.45)
    page = next(iter(d.get("query", {}).get("pages", {}).values()), {})
    if "missing" in page:
        return None
    revs = page.get("revisions", [])
    txt = revs[0]["slots"]["main"]["*"] if revs else ""
    thumb = page.get("thumbnail", {}).get("source")
    return {"title": page.get("title"), "text": txt, "thumb": thumb}


def main():
    result = {
        "vi_rosters": {},
        "en_rosters": {},
        "vl2_wiki_pages": {},
        "candidate_wiki_profiles": {},
    }

    # 1. Fetch VI Wikipedia historical rosters (Phase 1 + Phase 2 for 2010-2021)
    print("=== 1. VI WIKIPEDIA ROSTERS 2010-2021 ===")
    for yr in range(2010, 2022):
        yr_str = str(yr)
        result["vi_rosters"][yr_str] = []
        seen_revs = set()
        for dt in (f"{yr}-03-20T00:00:00Z", f"{yr}-08-01T00:00:00Z"):
            r = get_rev_before("vi", "Câu lạc bộ bóng đá Than Quảng Ninh", dt)
            if not r or r["revid"] in seen_revs:
                continue
            seen_revs.add(r["revid"])
            if int(r["timestamp"][:4]) < yr - 1:
                continue
            roster = parse_fs_players(r["slots"]["main"]["*"])
            if roster:
                result["vi_rosters"][yr_str].append({
                    "revid": r["revid"],
                    "timestamp": r["timestamp"],
                    "players": roster,
                })
        total_u = len({p["name"].lower() for snap in result["vi_rosters"][yr_str] for p in snap["players"]})
        print(f"  VI {yr}: {len(result['vi_rosters'][yr_str])} snapshots, {total_u} unique names")

    # 2. Fetch EN Wikipedia historical rosters (2013-2021)
    print("\n=== 2. EN WIKIPEDIA ROSTERS 2013-2021 ===")
    for yr in range(2013, 2022):
        yr_str = str(yr)
        result["en_rosters"][yr_str] = []
        seen_revs = set()
        for dt in (f"{yr}-03-20T00:00:00Z", f"{yr}-08-01T00:00:00Z"):
            r = get_rev_before("en", "Than Quang Ninh FC", dt)
            if not r or r["revid"] in seen_revs:
                continue
            seen_revs.add(r["revid"])
            if int(r["timestamp"][:4]) < yr - 1:
                continue
            roster = parse_fs_players(r["slots"]["main"]["*"])
            if roster:
                result["en_rosters"][yr_str].append({
                    "revid": r["revid"],
                    "timestamp": r["timestamp"],
                    "players": roster,
                })
        total_u = len({p["name"].lower() for snap in result["en_rosters"][yr_str] for p in snap["players"]})
        print(f"  EN {yr}: {len(result['en_rosters'][yr_str])} snapshots, {total_u} unique names")

    # 3. Fetch VI Wikipedia V.League 2 season pages 2008-2013 for top scorers
    print("\n=== 3. VI WIKIPEDIA HANG NHAT 2008-2013 SCORER LINES ===")
    for yr in range(2008, 2014):
        p = get_current_page("vi", f"Giải bóng đá Hạng Nhất Quốc gia {yr}")
        if p:
            tqn_lines = [ln.strip() for ln in p["text"].splitlines() if "Quảng Ninh" in ln or "Furrier" in ln or "Nsi" in ln or "Belibi" in ln]
            # Also capture Top scorers section around vua phá lưới / ghi bàn
            scorer_m = re.findall(r"(?is)(?:vua phá lưới|danh sách ghi bàn|cầu thủ ghi bàn).*?(?=\n==|\Z)", p["text"])
            result["vl2_wiki_pages"][str(yr)] = {
                "title": p["title"],
                "tqn_lines": tqn_lines,
                "scorer_sections": [s[:4000] for s in scorer_m],
            }
            print(f"  {yr}: {len(tqn_lines)} TQN lines, {len(scorer_m)} scorer sections")

    # 4. Check individual candidate Wikipedia pages (VI & EN) for DOB, photo, TQN confirmation
    print("\n=== 4. CANDIDATE INDIVIDUAL PROFILES ===")
    candidates = [
        ("vi", "Nguyễn Huỳnh Điệp"),
        ("vi", "Trương Huỳnh Điệp"),
        ("vi", "Mai Ngọc Quang"),
        ("vi", "Trần Tuấn Linh"),
        ("vi", "Trần Thành Trung"),
        ("vi", "Eduardo H. Furrier"),
        ("vi", "Eduadro Furrier"),
        ("vi", "Belibi Celestin Didier"),
        ("vi", "Alan Bruno"),
        ("vi", "Lê Tuấn Tú"),
        ("vi", "Ngô Anh Tuấn"),
        ("vi", "Phạm Hữu Tường"),
        ("vi", "Kiều Minh Đức"),
        ("vi", "Lại Viết Huy"),
        ("vi", "Nguyễn Xuân Ngọc"),
        ("vi", "Bùi Trọng Nghĩa"),
        ("en", "Lê Tuấn Tú"),
        ("en", "Nguyễn Xuân Ngọc"),
        ("en", "Bùi Trọng Nghĩa"),
        ("en", "Trần Thành Trung"),
        ("en", "Trần Tuấn Linh"),
        ("vi", "Nguyễn Trọng Giáp"),
        ("vi", "Đỗ Văn Phú"),
        ("vi", "Đặng Ngọc Tiến"),
        ("vi", "Đinh Ngọc Tiến"),
        ("vi", "Lê Đình Tài"),
    ]
    for lang, title in candidates:
        p = get_current_page(lang, title)
        if p:
            bday_m = re.search(r"(?:birth_date|ngày sinh)[^\n]*", p["text"], re.I)
            pos_m = re.search(r"(?:position|vị trí)[^\n]*", p["text"], re.I)
            tqn_mention = ("Quảng Ninh" in p["text"]) or ("Quang Ninh" in p["text"])
            result["candidate_wiki_profiles"][f"{lang}:{title}"] = {
                "resolved_title": p["title"],
                "thumb": p["thumb"],
                "tqn_mention": tqn_mention,
                "birth_raw": bday_m.group(0)[:140] if bday_m else None,
                "pos_raw": pos_m.group(0)[:140] if pos_m else None,
                "snippet": p["text"][:1500],
            }
            print(f"  FOUND [{lang}] {title} -> {p['title']} | TQN={tqn_mention} | thumb={bool(p['thumb'])}")

    OUT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
