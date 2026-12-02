import asyncio
import json
import os
import re
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

CLUB_ID = "36046"


def wiki_api(lang, params):
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "TQNDigitalMuseum/1.0 (historical archive)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_wiki_tqn_players():
    res = wiki_api(
        "en",
        {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": "Category:Than Quang Ninh FC players",
            "cmlimit": "500",
            "format": "json",
        },
    )
    titles = [m["title"] for m in res.get("query", {}).get("categorymembers", [])]
    print(f"[WIKI] Fetching {len(titles)} player pages in batches...")
    players = []
    for i in range(0, len(titles), 25):
        batch = titles[i : i + 25]
        q = wiki_api(
            "en",
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "format": "json",
            },
        )
        for pid, page in q.get("query", {}).get("pages", {}).items():
            title = page.get("title", "")
            revs = page.get("revisions", [])
            wt = revs[0]["slots"]["main"]["*"] if revs else ""
            # Extract birth_date, position, years at Than Quang Ninh
            b_m = re.search(r"birth\s*date[^|]*\|(\d{4})\|(\d{1,2})\|(\d{1,2})", wt, re.I)
            birth = f"{b_m.group(1)}-{int(b_m.group(2)):02d}-{int(b_m.group(3)):02d}" if b_m else None
            pos_m = re.search(r"\|\s*position\s*=\s*([^\n]+)", wt, re.I)
            pos = pos_m.group(1).strip() if pos_m else None
            # Find clubs/years lines mentioning Than Quang Ninh
            tqn_years = None
            tqn_apps = None
            tqn_goals = None
            for idx in range(1, 20):
                cm = re.search(rf"\|\s*clubs{idx}\s*=\s*([^\n]+)", wt, re.I)
                if cm and ("than quang ninh" in cm.group(1).lower() or "than quảng ninh" in cm.group(1).lower()):
                    ym = re.search(rf"\|\s*years{idx}\s*=\s*([^\n]+)", wt, re.I)
                    am = re.search(rf"\|\s*caps{idx}\s*=\s*([^\n]+)", wt, re.I)
                    gm = re.search(rf"\|\s*goals{idx}\s*=\s*([^\n]+)", wt, re.I)
                    tqn_years = ym.group(1).strip() if ym else None
                    tqn_apps = am.group(1).strip() if am else None
                    tqn_goals = gm.group(1).strip() if gm else None
            players.append(
                {
                    "wiki_title": title,
                    "clean_name": re.sub(r"\s*\([^)]*\)$", "", title).strip(),
                    "wiki_url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                    "birth_date": birth,
                    "position_raw": pos,
                    "tqn_years_raw": tqn_years,
                    "tqn_caps_raw": tqn_apps,
                    "tqn_goals_raw": tqn_goals,
                }
            )
    return players


async def scrape_tm_transfers_early():
    transfers = []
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
        for tm_sid, vl_yr in [(2013, 2014), (2014, 2015), (2015, 2016)]:
            url = f"https://www.transfermarkt.com/than-quang-ninh-fc/transfers/verein/{CLUB_ID}/saison_id/{tm_sid}"
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await asyncio.sleep(1.8)
            soup = BeautifulSoup(await page.content(), "html.parser")
            cnt = 0
            for tr in soup.select("table.items > tbody > tr"):
                a = tr.select_one("td.hauptlink a")
                if not a:
                    continue
                href = a.get("href", "")
                if "/spieler/" not in href:
                    continue
                pid_m = re.search(r"/spieler/(\d+)", href)
                inline_trs = tr.select("table.inline-table tr")
                pos_raw = inline_trs[1].get_text(" ", strip=True) if len(inline_trs) > 1 else ""
                flags = [f.get("title") or f.get("alt") for f in tr.select("img.flaggenrahmen")]
                transfers.append(
                    {
                        "tm_id": pid_m.group(1) if pid_m else a.get_text(strip=True),
                        "tm_name": a.get_text(" ", strip=True),
                        "tm_url": "https://www.transfermarkt.com" + href if href.startswith("/") else href,
                        "season": vl_yr,
                        "position_raw": pos_raw,
                        "nationality_raw": flags[0] if flags else None,
                    }
                )
                cnt += 1
            print(f"[TM TRANSFERS {vl_yr}] {cnt} rows")
        await browser.close()
    return transfers


def check_coach_dates():
    print("\n=== COACH TRANSITION MATCH DATES ===")
    for yr in (2015, 2016):
        with open(f"src/data/seasons/{yr}.json", "r", encoding="utf-8") as f:
            ms = json.load(f)
        print(f"--- {yr} ---")
        for m in ms:
            if (yr == 2015 and "2015-07-01" <= m["date"] <= "2015-08-25") or (
                yr == 2016 and m["date"] <= "2016-04-15"
            ):
                print(f"  {m['date']} | {m['round']:<8} | vs {m['opponent']:<22} {m['score_tqn']}-{m['score_opp']} ({m['result']})")


async def main():
    check_coach_dates()
    wiki_players = fetch_wiki_tqn_players()
    tm_early = await scrape_tm_transfers_early()
    out = {"wiki_players": wiki_players, "tm_early_transfers": tm_early}
    with open("scripts/raw_wiki_and_early_tm.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(wiki_players)} wiki players & {len(tm_early)} early TM transfer rows.")


if __name__ == "__main__":
    asyncio.run(main())
