import asyncio
import json
import os
import re
import urllib.request
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

CLUB_ID = "36046"
OUT_RAW_TM = os.path.join("scripts", "raw_tm_squads_coaches.json")

# Transfermarkt season_id -> V.League calendar year
# Verified from DOM: saison_id=2020 -> V.League 2021, saison_id=2019 -> V.League 2020 (20 matches!)
TM_SEASON_MAP = [
    (2013, 2014),
    (2014, 2015),
    (2015, 2016),
    (2016, 2017),
    (2017, 2018),
    (2018, 2019),
    (2019, 2020),
    (2020, 2021),
]


def parse_int_or_none(txt: str):
    if not txt:
        return None
    s = txt.strip()
    if s in ("-", "", "Not used during this season", "Not in squad during this season"):
        return None
    m = re.sub(r"[^\d]", "", s)
    return int(m) if m else None


def parse_minutes(txt: str):
    if not txt:
        return None
    s = txt.strip()
    if s in ("-", ""):
        return None
    # Transfermarkt formats 1,780' as "1.780'"
    digits = re.sub(r"[^\d]", "", s)
    return int(digits) if digits else None


def map_position(pos_text: str):
    p = (pos_text or "").lower()
    if "goalkeeper" in p:
        return "GK"
    if any(k in p for k in ("back", "defender", "sweeper")):
        return "DF"
    if any(k in p for k in ("midfield", "winger")):
        # Note: Left/Right Winger in TM can be FW or MF; let's check Attack vs Midfield
        if "winger" in p:
            return "FW"
        return "MF"
    if any(k in p for k in ("forward", "striker", "attack")):
        return "FW"
    return None


def parse_birthdate(txt: str):
    # e.g., "17/06/1999 (20)" -> "1999-06-17"
    m = re.search(r"(\d{2})/(\d{2})/(\d{4})", txt or "")
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return None


async def scrape_kader_season(page, tm_sid: int, vleague_year: int):
    url = f"https://www.transfermarkt.com/than-quang-ninh-fc/kader/verein/{CLUB_ID}/saison_id/{tm_sid}/plus/1"
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    await asyncio.sleep(2.0)
    soup = BeautifulSoup(await page.content(), "html.parser")
    players = []
    for tr in soup.select("table.items > tbody > tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 5:
            continue
        shirt = parse_int_or_none(tds[0].get_text(strip=True))
        # Name & link & position are inside td[1] (inline-table)
        name_a = tds[1].select_one("td.hauptlink a")
        if not name_a:
            continue
        tm_name = name_a.get_text(" ", strip=True)
        tm_href = name_a.get("href", "")
        tm_pid_m = re.search(r"/spieler/(\d+)", tm_href)
        tm_pid = tm_pid_m.group(1) if tm_pid_m else tm_name.lower()

        inline_trs = tds[1].select("table.inline-table tr")
        pos_raw = inline_trs[1].get_text(" ", strip=True) if len(inline_trs) > 1 else ""
        pos_code = map_position(pos_raw)

        img = tds[1].select_one("img")
        photo_url = None
        if img:
            src = img.get("data-src") or img.get("src") or ""
            if src and "default.jpg" not in src and "placeholder" not in src:
                photo_url = src

        birth_date = parse_birthdate(tds[2].get_text(" ", strip=True))
        flags = [
            f.get("title") or f.get("alt")
            for f in tds[3].select("img.flaggenrahmen")
            if f.get("title") or f.get("alt")
        ]
        nationality = flags[0] if flags else None

        players.append(
            {
                "tm_id": tm_pid,
                "tm_name": tm_name,
                "tm_url": ("https://www.transfermarkt.com" + tm_href) if tm_href.startswith("/") else tm_href,
                "season": vleague_year,
                "shirt_number": shirt,
                "position_raw": pos_raw,
                "position": pos_code,
                "birth_date": birth_date,
                "nationality_raw": nationality,
                "photo_url": photo_url,
            }
        )
    print(f"[KADER {vleague_year} (TM {tm_sid})] {len(players)} players")
    return players, url


async def scrape_perf_season(page, tm_sid: int, vleague_year: int):
    # Filter specifically to VIE1 (V.League 1) on Transfermarkt
    url = f"https://www.transfermarkt.com/than-quang-ninh-fc/leistungsdaten/verein/{CLUB_ID}/reldata/VIE1%26{tm_sid}/plus/1"
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    await asyncio.sleep(2.0)
    soup = BeautifulSoup(await page.content(), "html.parser")

    # Map headers dynamically so column order never drifts!
    headers = []
    for th in soup.select("table.items > thead > tr > th"):
        title = th.get_text(" ", strip=True)
        if not title:
            sp = th.select_one("span[title], a[title]")
            title = sp.get("title", "") if sp else ""
        headers.append(title.lower())

    perf_list = []
    for tr in soup.select("table.items > tbody > tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 6:
            continue
        shirt = parse_int_or_none(tds[0].get_text(strip=True))
        name_a = tds[1].select_one("td.hauptlink a")
        if not name_a:
            continue
        tm_name = name_a.get_text(" ", strip=True)
        tm_href = name_a.get("href", "")
        tm_pid_m = re.search(r"/spieler/(\d+)", tm_href)
        tm_pid = tm_pid_m.group(1) if tm_pid_m else tm_name.lower()

        inline_trs = tds[1].select("table.inline-table tr")
        pos_raw = inline_trs[1].get_text(" ", strip=True) if len(inline_trs) > 1 else ""
        pos_code = map_position(pos_raw)

        img = tds[1].select_one("img")
        photo_url = None
        if img:
            src = img.get("data-src") or img.get("src") or ""
            if src and "default.jpg" not in src and "placeholder" not in src:
                photo_url = src

        flags = [
            f.get("title") or f.get("alt")
            for f in tr.select("img.flaggenrahmen")
            if f.get("title") or f.get("alt")
        ]
        nationality = flags[0] if flags else None

        # Detect colspan on "Not used during this season" / "Not in squad"
        full_row_txt = tr.get_text(" ", strip=True).lower()
        if "not used during this season" in full_row_txt or "not in squad" in full_row_txt:
            perf_list.append(
                {
                    "tm_id": tm_pid,
                    "tm_name": tm_name,
                    "tm_url": ("https://www.transfermarkt.com" + tm_href) if tm_href.startswith("/") else tm_href,
                    "season": vleague_year,
                    "shirt_number": shirt,
                    "position_raw": pos_raw,
                    "position": pos_code,
                    "nationality_raw": nationality,
                    "photo_url": photo_url,
                    "appearances": 0,
                    "goals": 0,
                    "assists": 0,
                    "yellow_cards": 0,
                    "red_cards": 0,
                    "minutes_played": 0,
                    "source_url": url,
                }
            )
            continue

        # Standard 15 columns:
        # 0:#, 1:Player, 2:Age, 3:Nat, 4:In squad, 5:Appearances, 6:Goals, 7:Assists,
        # 8:Yellow, 9:2nd Yellow, 10:Red, 11:Sub on, 12:Sub off, 13:PPG, 14:Minutes
        def get_td(idx):
            return tds[idx].get_text(" ", strip=True) if idx < len(tds) else ""

        apps = parse_int_or_none(get_td(5))
        goals = parse_int_or_none(get_td(6))
        assists = parse_int_or_none(get_td(7))
        yellows = parse_int_or_none(get_td(8))
        sec_yellows = parse_int_or_none(get_td(9))
        direct_reds = parse_int_or_none(get_td(10))
        mins = parse_minutes(get_td(14))

        # If player appeared in matches (apps > 0), Transfermarkt uses '-' to mean 0 for goals/cards/assists
        # Wait: for older seasons where TM has NO detailed match reports (apps is None), keep None!
        if apps is not None and apps > 0:
            goals = goals or 0
            assists = assists or 0
            yellows = yellows or 0
            reds = (sec_yellows or 0) + (direct_reds or 0)
        else:
            reds = ((sec_yellows or 0) + (direct_reds or 0)) if (sec_yellows or direct_reds) else None

        perf_list.append(
            {
                "tm_id": tm_pid,
                "tm_name": tm_name,
                "tm_url": ("https://www.transfermarkt.com" + tm_href) if tm_href.startswith("/") else tm_href,
                "season": vleague_year,
                "shirt_number": shirt,
                "position_raw": pos_raw,
                "position": pos_code,
                "nationality_raw": nationality,
                "photo_url": photo_url,
                "appearances": apps,
                "goals": goals,
                "assists": assists,
                "yellow_cards": yellows,
                "red_cards": reds,
                "minutes_played": mins,
                "source_url": url,
            }
        )

    print(f"[PERF  {vleague_year} (TM {tm_sid})] {len(perf_list)} rows (with apps>0: {sum(1 for x in perf_list if (x['appearances'] or 0) > 0)})")
    return perf_list, url


async def scrape_coaches(page):
    url = f"https://www.transfermarkt.com/than-quang-ninh-fc/mitarbeiterhistorie/verein/{CLUB_ID}"
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    await asyncio.sleep(2.0)
    soup = BeautifulSoup(await page.content(), "html.parser")
    coaches = []
    for tr in soup.select("table.items > tbody > tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 6:
            continue
        a = tds[0].select_one("td.hauptlink a")
        name = a.get_text(" ", strip=True) if a else tds[0].get_text(" ", strip=True)
        href = a.get("href", "") if a else ""
        flags = [f.get("title") or f.get("alt") for f in tr.select("img.flaggenrahmen")]
        coaches.append(
            {
                "tm_name": name,
                "tm_url": ("https://www.transfermarkt.com" + href) if href.startswith("/") else url,
                "nationality": flags[0] if flags else "Vietnam",
                "appointed": tds[2].get_text(" ", strip=True),
                "until": tds[3].get_text(" ", strip=True),
                "matches_tm": parse_int_or_none(tds[5].get_text(" ", strip=True)),
            }
        )
    print(f"[COACHES TM] {len(coaches)} rows")
    return coaches


def fetch_wiki_text(lang, title):
    import urllib.parse
    url = f"https://{lang}.wikipedia.org/w/api.php?action=parse&page={urllib.parse.quote(title)}&redirects=1&prop=wikitext&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "TQNDigitalMuseum/1.0 (historical archive)"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode("utf-8"))
        return data.get("parse", {}).get("wikitext", {}).get("*", "")


async def main():
    os.makedirs("scripts", exist_ok=True)
    result = {"kader": {}, "perf": {}, "coaches_tm": [], "wiki_vi_len": 0, "wiki_en_len": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="en-US",
        )
        page = await ctx.new_page()
        await page.route(
            "**/*",
            lambda route: route.abort()
            if route.request.resource_type in ("image", "media", "font", "stylesheet")
            else route.continue_(),
        )

        for tm_sid, vl_yr in TM_SEASON_MAP:
            kader, k_url = await scrape_kader_season(page, tm_sid, vl_yr)
            perf, p_url = await scrape_perf_season(page, tm_sid, vl_yr)
            result["kader"][str(vl_yr)] = {"url": k_url, "players": kader}
            result["perf"][str(vl_yr)] = {"url": p_url, "players": perf}

        result["coaches_tm"] = await scrape_coaches(page)
        await browser.close()

    # Also save VI & EN Wikipedia articles for coach/historical verification
    wt_vi = fetch_wiki_text("vi", "Câu lạc bộ bóng đá Than Quảng Ninh")
    wt_en = fetch_wiki_text("en", "Than Quang Ninh FC")
    result["wiki_vi_len"] = len(wt_vi)
    result["wiki_en_len"] = len(wt_en)
    with open(os.path.join("scripts", "wiki_tqn_vi.txt"), "w", encoding="utf-8") as f:
        f.write(wt_vi)
    with open(os.path.join("scripts", "wiki_tqn_en.txt"), "w", encoding="utf-8") as f:
        f.write(wt_en)

    with open(OUT_RAW_TM, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\nSaved raw Transfermarkt data to {OUT_RAW_TM}")


if __name__ == "__main__":
    asyncio.run(main())
