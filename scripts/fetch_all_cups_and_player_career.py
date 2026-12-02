import asyncio
import json
import os
import re
import time
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

HEADERS = {"User-Agent": "TQNDigitalMuseum/1.0 (historical non-commercial archive)"}
OUT_PATH = os.path.join("scripts", "raw_cups_and_career_tables.json")
CLUB_ID = "36046"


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


def parse_footballboxes(wikitext: str, year: int, competition: str, source_url: str):
    boxes = []
    for m in re.finditer(r"\{\{football ?box[^\n]*([\s\S]*?)\n\}\}", wikitext, re.I):
        blk = m.group(1)
        if "quảng ninh" not in blk.lower() and "quang ninh" not in blk.lower():
            continue

        def get_field(name):
            fm = re.search(rf"\|\s*{name}\s*=\s*([^\n]*(?:\n(?!\s*\|\s*[a-zA-Z0-9_]+\s*=)[^\n]*)*)", blk, re.I)
            return fm.group(1).strip() if fm else ""

        boxes.append(
            {
                "year": year,
                "competition": competition,
                "source_url": source_url,
                "date_raw": get_field("date"),
                "team1_raw": get_field("team1"),
                "team2_raw": get_field("team2"),
                "score_raw": get_field("score"),
                "goals1_raw": get_field("goals1"),
                "goals2_raw": get_field("goals2"),
                "stadium_raw": get_field("stadium"),
                "attendance_raw": get_field("attendance"),
                "referee_raw": get_field("referee"),
                "penaltyscore_raw": get_field("penaltyscore"),
            }
        )
    return boxes


async def scrape_tm_all_comp_perf():
    """Scrape Transfermarkt AFC Cup (2017 & 2020) and National Cup performance tables for TQN."""
    out = {}
    targets = [
        ("AFC Cup", 2017, "AFCC%262016"),
        ("AFC Cup", 2020, "AFCC%262019"),
        ("All_2019", 2019, "%262018"),
        ("All_2020", 2020, "%262019"),
        ("All_2021", 2021, "%262020"),
        ("All_2017", 2017, "%262016"),
        ("All_2018", 2018, "%262017"),
    ]
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="en-US",
        )
        page = await ctx.new_page()
        await page.route(
            "**/*",
            lambda route: route.abort()
            if route.request.resource_type in ("image", "media", "font", "stylesheet")
            else route.continue_(),
        )
        for label, yr, reldata in targets:
            url = f"https://www.transfermarkt.com/than-quang-ninh-fc/leistungsdaten/verein/{CLUB_ID}/reldata/{reldata}/plus/1"
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=25000)
                await asyncio.sleep(1.8)
                soup = BeautifulSoup(await page.content(), "html.parser")
                rows = []
                for tr in soup.select("table.items > tbody > tr"):
                    tds = tr.find_all("td", recursive=False)
                    if len(tds) < 6:
                        continue
                    a = tds[1].select_one("td.hauptlink a")
                    if not a:
                        continue
                    href = a.get("href", "")
                    pid_m = re.search(r"/spieler/(\d+)", href)
                    full_txt = tr.get_text(" ", strip=True).lower()
                    if "not used" in full_txt or "not in squad" in full_txt:
                        continue

                    def pi(idx):
                        if idx >= len(tds):
                            return None
                        s = tds[idx].get_text(" ", strip=True)
                        d = re.sub(r"[^\d]", "", s)
                        return int(d) if d else None

                    apps = pi(5)
                    if not apps:
                        continue
                    rows.append(
                        {
                            "tm_id": pid_m.group(1) if pid_m else a.get_text(strip=True),
                            "tm_name": a.get_text(" ", strip=True),
                            "appearances": apps,
                            "goals": pi(6) or 0,
                            "assists": pi(7) or 0,
                            "yellow_cards": pi(8) or 0,
                            "red_cards": (pi(9) or 0) + (pi(10) or 0),
                            "minutes_played": pi(14),
                        }
                    )
                out[f"{label}_{yr}"] = {"url": url, "rows": rows}
                print(f"[TM {label} {yr}] {len(rows)} players with apps>0")
            except Exception as e:
                print(f"[TM {label} {yr} ERR]", e)
        await browser.close()
    return out


async def main():
    cup_boxes = []
    # 1. Parse already-downloaded 2016 Cup & Super Cup + fetch 2011..2020 VI Wiki Cup pages politely
    cup_pages = [
        (2014, "Cúp Quốc gia", "Giải bóng đá Cúp Quốc gia 2014"),
        (2015, "Cúp Quốc gia", "Giải bóng đá Cúp Quốc gia 2015"),
        (2016, "Cúp Quốc gia", "Giải bóng đá Cúp Quốc gia 2016"),
        (2016, "Siêu Cúp Quốc gia", "Siêu cúp Bóng đá Quốc gia 2016"),
        (2017, "Cúp Quốc gia", "Giải bóng đá Cúp Quốc gia 2017"),
        (2018, "Cúp Quốc gia", "Giải bóng đá Cúp Quốc gia 2018"),
        (2019, "Cúp Quốc gia", "Giải bóng đá cúp quốc gia 2019"),
        (2020, "Cúp Quốc gia", "Giải bóng đá cúp quốc gia 2020"),
    ]
    for yr, comp, title in cup_pages:
        time.sleep(1.2)
        res = wiki_api("vi", {"action": "parse", "page": title, "redirects": 1, "prop": "wikitext", "format": "json"})
        wt = res.get("parse", {}).get("wikitext", {}).get("*", "")
        resolved = res.get("parse", {}).get("title", title)
        src_url = "https://vi.wikipedia.org/wiki/" + urllib.parse.quote(resolved.replace(" ", "_"))
        found = parse_footballboxes(wt, yr, comp, src_url)
        cup_boxes.extend(found)
        print(f"[WIKI CUP {yr} {comp}] len={len(wt)} -> {len(found)} TQN footballboxes")

    # 2. Fetch Wikipedia EN Career Statistics wikitext for our 12 players with tables
    en_table_players = [
        "Vũ Minh Tuấn",
        "Nguyễn Hải Huy",
        "Nguyễn Minh Tùng",
        "Nguyễn Tiến Duy",
        "Nguyễn Hai Long",
        "Hoàng Vũ Samson",
        "Ramon Mesquita",
        "Bùi Ngọc Long",
        "Vũ Hồng Quân",
        "Jardel (footballer, born 1989)",
        "Sergio Castel",
        "Vadim Cemîrtan",
    ]
    time.sleep(1.2)
    q_en = wiki_api(
        "en",
        {
            "action": "query",
            "titles": "|".join(en_table_players),
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
        },
    )
    en_career_wt = {}
    for pg in q_en.get("query", {}).get("pages", {}).values():
        revs = pg.get("revisions", [])
        if revs:
            wt = revs[0]["slots"]["main"]["*"]
            idx = wt.lower().find("career statistics")
            if idx != -1:
                en_career_wt[pg["title"]] = wt[idx : idx + 6000]
    print(f"[WIKI EN CAREER TABLES] extracted {len(en_career_wt)} players")

    # 3. Fetch Wikipedia VI Career Statistics for key TQN players (small polite batches)
    vi_key_players = [
        "Vũ Minh Tuấn",
        "Nguyễn Hải Huy",
        "Mạc Hồng Quân",
        "Nghiêm Xuân Tú",
        "Huỳnh Tuấn Linh",
        "Dương Thanh Hào",
        "Phạm Nguyên Sa",
        "Dương Văn Khoa",
        "Đào Nhật Minh",
        "Nguyễn Xuân Hùng",
        "Bùi Văn Hiếu",
        "Giang Trần Quách Tân",
        "Nguyễn Thanh Hiền",
        "Nguyễn Huy Cường",
        "Lê Bật Hiếu",
        "Nguyễn Văn Việt",
        "Phạm Trung Hiếu",
        "Nguyễn Quang Hải (cầu thủ bóng đá, sinh 1985)",
        "Hà Đức Chinh",
        "Bùi Tiến Dụng",
        "Lê Ngọc Bảo",
        "Trương Văn Thái Quý",
        "Đào Duy Khánh",
        "Đoàn Anh Việt",
        "Nguyễn Hoài Anh",
        "Nguyễn Minh Tùng",
        "Nguyễn Tiến Duy",
        "Nguyễn Hai Long",
    ]
    vi_career_wt = {}
    for i in range(0, len(vi_key_players), 10):
        time.sleep(1.5)
        batch = vi_key_players[i : i + 10]
        q_vi = wiki_api(
            "vi",
            {
                "action": "query",
                "titles": "|".join(batch),
                "redirects": 1,
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "format": "json",
            },
        )
        for pg in q_vi.get("query", {}).get("pages", {}).values():
            revs = pg.get("revisions", [])
            if revs:
                wt = revs[0]["slots"]["main"]["*"]
                for marker in ("thống kê sự nghiệp", "thống kê câu lạc bộ", "career statistics"):
                    idx = wt.lower().find(marker)
                    if idx != -1:
                        vi_career_wt[pg["title"]] = wt[idx : idx + 6000]
                        break
    print(f"[WIKI VI CAREER TABLES] extracted {len(vi_career_wt)} players:", list(vi_career_wt.keys()))

    # 4. Scrape Transfermarkt AFC Cup + All-competition stats
    tm_all = await scrape_tm_all_comp_perf()

    out = {
        "cup_boxes": cup_boxes,
        "en_career_wt": en_career_wt,
        "vi_career_wt": vi_career_wt,
        "tm_all": tm_all,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nSaved all deep Cup + Career tables to {OUT_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
