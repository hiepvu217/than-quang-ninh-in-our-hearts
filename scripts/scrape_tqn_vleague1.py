import asyncio
import json
import os
import re
from datetime import date
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

RESULTS_URL = "https://www.flashscore.vn/doi-tuyen/than-quang-ninh/SfHU1dkt/ket-qua/"
OUTPUT_RAW = os.path.join("scripts", "raw_tqn_vleague1.json")
CONCURRENCY = 6


def parse_minute_info(text: str):
    """Parse minute string like "45+2'" -> (45, 2, "45+2'") or "71'" -> (71, 0, "71'")."""
    if not text:
        return None, 0, None
    clean = text.strip().replace("’", "'")
    m = re.search(r"(\d+)(?:\+(\d+))?", clean)
    if not m:
        return None, 0, clean
    base = int(m.group(1))
    extra = int(m.group(2)) if m.group(2) else 0
    display = f"{base}+{extra}'" if extra else f"{base}'"
    return base, extra, display


def parse_date_iso(date_text: str):
    """Convert '02.05.2021' -> '2021-05-02'."""
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", date_text or "")
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return None


def classify_incident(row):
    """Classify a Flashscore .smv__participantRow into goal, penalty, own_goal, red_card, or None."""
    icons = [el.get("data-testid", "") for el in row.select("[data-testid]")]
    icon_str = " ".join(icons).lower()
    row_text = row.get_text(" ", strip=True).lower()
    sub_el = row.select_one(".smv__subIncident")
    sub_text = sub_el.get_text(" ", strip=True).lower() if sub_el else ""

    # Red card or second yellow -> red card
    if "red-card" in icon_str or "yellow-red" in icon_str or "thẻ đỏ" in row_text:
        return "red_card"

    # Missed penalty -> NOT a goal
    if "missed" in icon_str or "phạt đền hỏng" in row_text or "hỏng" in sub_text:
        return None

    # Own goal
    if "own-goal" in icon_str or "phản lưới" in row_text or "phản lưới" in sub_text:
        return "own_goal"

    # Penalty goal
    if "penalty-goal" in icon_str or (
        ("goal" in icon_str or row.select_one(".smv__incidentHomeScore, .smv__incidentAwayScore"))
        and ("phạt đền" in row_text or "penalty" in row_text)
    ):
        return "penalty"

    # Regular goal
    if (
        "incidents-goal" in icon_str
        or row.select_one(".smv__incidentHomeScore, .smv__incidentAwayScore")
    ):
        return "goal"

    return None


async def scrape_match_detail(context, item, sem, idx, total):
    async with sem:
        url = item["detail_url"]
        is_home = item["is_home"]
        last_err = None

        for attempt in range(3):
            page = await context.new_page()
            try:
                # Block heavy assets for speed
                await page.route(
                    "**/*",
                    lambda route: route.abort()
                    if route.request.resource_type in ("image", "media", "font", "stylesheet")
                    else route.continue_(),
                )
                await page.goto(url, wait_until="domcontentloaded", timeout=25000)
                try:
                    await page.wait_for_selector(
                        ".smv__participantRow, .smv__verticalSections, .detailScore__wrapper",
                        timeout=6000,
                    )
                except Exception:
                    pass
                # Brief pause for JS hydration of incidents
                await asyncio.sleep(0.8)

                html = await page.content()
                soup = BeautifulSoup(html, "html.parser")

                # 1. Breadcrumb -> Round
                round_str = None
                bc_items = [
                    x.get_text(" ", strip=True)
                    for x in soup.select("nav li, [data-testid='wcl-breadcrumb'] a, [data-testid='wcl-breadcrumb'] span")
                    if x.get_text(strip=True)
                ]
                for part in reversed(bc_items):
                    if "vòng" in part.lower() or "round" in part.lower():
                        m_round = re.search(r"(Vòng\s*\d+)", part, re.IGNORECASE)
                        if m_round:
                            round_str = m_round.group(1)
                            break
                        round_str = part
                        break

                # 2. Match info (Venue / Referee / Attendance if actually present)
                stadium = None
                attendance = None
                referee = None
                info_blocks = soup.select("[data-testid='wcl-summaryMatchInformation'] > div")
                if not info_blocks:
                    info_blocks = soup.select(".mi__item")
                for blk in info_blocks:
                    txt = blk.get_text(" ", strip=True)
                    low = txt.lower()
                    if "trọng tài" in low:
                        val = re.sub(r"^.*?trọng tài\s*:?\s*", "", txt, flags=re.IGNORECASE).strip()
                        if val:
                            referee = val
                    elif "sân vận động" in low or "địa điểm" in low:
                        val = re.sub(r"^.*?(?:sân vận động|địa điểm)\s*:?\s*", "", txt, flags=re.IGNORECASE).strip()
                        if val:
                            stadium = val
                    elif "khán giả" in low or "sức chứa" in low:
                        if "khán giả" in low:
                            num = re.sub(r"[^\d]", "", txt)
                            if num:
                                attendance = int(num)

                # 3. Half-time score if present in incidents header
                halftime_score = None
                for hdr in soup.select(".smv__incidentsHeader"):
                    htxt = hdr.get_text(" ", strip=True)
                    if "hiệp 1" in htxt.lower():
                        m_ht = re.search(r"(\d+)\s*-\s*(\d+)", htxt)
                        if m_ht:
                            h1, a1 = int(m_ht.group(1)), int(m_ht.group(2))
                            tqn_ht, opp_ht = (h1, a1) if is_home else (a1, h1)
                            halftime_score = f"{tqn_ht}-{opp_ht}"
                        break

                # 4. Events (goals, penalties, own goals, red cards)
                events = []
                for row in soup.select(".smv__participantRow"):
                    ev_type = classify_incident(row)
                    if not ev_type:
                        continue

                    row_classes = " ".join(row.get("class", []))
                    is_home_ev = "smv__homeParticipant" in row_classes
                    ev_team = "TQN" if (is_home_ev == is_home) else "OPP"

                    time_el = row.select_one(".smv__timeBox")
                    m_base, m_extra, m_disp = parse_minute_info(
                        time_el.get_text(" ", strip=True) if time_el else ""
                    )

                    player_el = row.select_one(".smv__playerName")
                    raw_player = player_el.get_text(" ", strip=True) if player_el else ""

                    assist_el = row.select_one(".smv__assist")
                    raw_assist = None
                    if assist_el:
                        a_txt = re.sub(r"^[(\s]+|[)\s]+$", "", assist_el.get_text(" ", strip=True))
                        if a_txt:
                            raw_assist = a_txt

                    events.append(
                        {
                            "minute": m_base,
                            "extra_minute": m_extra,
                            "minute_display": m_disp,
                            "type": ev_type,
                            "player_name_raw": raw_player,
                            "assist_by_raw": raw_assist if ev_type != "red_card" else None,
                            "team": ev_team,
                        }
                    )

                events.sort(
                    key=lambda x: (
                        x["minute"] is None,
                        x["minute"] or 0,
                        x["extra_minute"] or 0,
                    )
                )

                item["round"] = round_str or item["stage"]
                if stadium:
                    item["stadium"] = stadium
                item["attendance"] = attendance
                item["referee"] = referee
                item["halftime_score"] = halftime_score
                item["events"] = events
                print(
                    f"[{idx:03d}/{total}] {item['date']} | {item['round']:<14} | "
                    f"{'H' if is_home else 'A'} vs {item['opponent_raw']:<22} "
                    f"({item['score_tqn']}-{item['score_opp']}) -> {len(events)} evs"
                )
                return item
            except Exception as e:
                last_err = e
                await asyncio.sleep(1.0)
            finally:
                await page.close()

        print(f"[!] FAILED [{idx}/{total}] {item['match_id']}: {last_err}")
        item["round"] = item["stage"]
        item["events"] = []
        return item


async def main():
    os.makedirs("scripts", exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        page = await context.new_page()

        print("[*] Opening Flashscore.vn results page for Than Quang Ninh...")
        await page.goto(RESULTS_URL, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2.5)

        try:
            accept_btn = page.locator("#onetrust-accept-btn-handler")
            if await accept_btn.is_visible(timeout=2000):
                await accept_btn.click()
                await asyncio.sleep(0.5)
        except Exception:
            pass

        clicks = 0
        for _ in range(25):
            more = page.locator("text=Hiển thị thêm trận đấu")
            if await more.count() > 0 and await more.first.is_visible():
                await more.first.scroll_into_view_if_needed()
                await more.first.click()
                clicks += 1
                await asyncio.sleep(1.2)
            else:
                break
        print(f"[*] Clicked 'Show more' {clicks} times.")

        html = await page.content()
        await page.close()

        soup = BeautifulSoup(html, "html.parser")
        match_queue = []
        current_comp = ""

        for el in soup.select(".headerLeague__wrapper, .event__match"):
            classes = " ".join(el.get("class", []))
            if "headerLeague__wrapper" in classes:
                t = el.select_one(".headerLeague__title-text, a.headerLeague__title")
                current_comp = t.get_text(" ", strip=True) if t else el.get_text(" ", strip=True)
                continue

            comp_low = current_comp.lower()
            # Keep only V.League 1 / V-League (exclude V.League 2)
            is_vl1 = ("v.league 1" in comp_low or "v-league" in comp_low) and ("2" not in comp_low)
            if not is_vl1:
                continue

            raw_id = el.get("id", "")
            match_id = raw_id.replace("g_1_", "") if raw_id.startswith("g_1_") else raw_id
            link_el = el.select_one("a.eventRowLink")
            detail_url = (
                link_el.get("href")
                if link_el and link_el.get("href")
                else f"https://www.flashscore.vn/tran-dau/{match_id}/"
            )
            if detail_url.startswith("/"):
                detail_url = "https://www.flashscore.vn" + detail_url

            date_el = el.select_one(".event__stageTime, .event__time")
            date_text = date_el.get_text(" ", strip=True) if date_el else ""
            date_iso = parse_date_iso(date_text)
            yr_match = re.search(r"(20\d{2})", date_text)
            if not yr_match:
                continue
            season_yr = int(yr_match.group(1))
            if season_yr < 2014 or season_yr > 2021:
                continue

            home_el = el.select_one(".event__homeParticipant")
            away_el = el.select_one(".event__awayParticipant")
            sh_el = el.select_one(".event__score--home")
            sa_el = el.select_one(".event__score--away")
            if not (home_el and away_el and sh_el and sa_el):
                continue

            home_name = home_el.get_text(" ", strip=True)
            away_name = away_el.get_text(" ", strip=True)
            sh_txt = sh_el.get_text(strip=True)
            sa_txt = sa_el.get_text(strip=True)

            # Check if score is valid integers (skip cancelled/unplayed with '-')
            try:
                sh, sa = int(sh_txt), int(sa_txt)
            except ValueError:
                print(f"[!] Skipping non-numeric score match: {date_text} {home_name} vs {away_name} ({sh_txt}-{sa_txt})")
                continue

            is_home = "quảng ninh" in home_name.lower() or "quang ninh" in home_name.lower()
            opponent_raw = away_name if is_home else home_name
            score_tqn, score_opp = (sh, sa) if is_home else (sa, sh)

            stage_label = (
                "Nhóm Championship"
                if "championship" in comp_low
                else "V.League 1"
            )

            match_queue.append(
                {
                    "match_id": match_id,
                    "detail_url": detail_url,
                    "season": season_yr,
                    "competition": "V.League 1",
                    "stage": stage_label,
                    "date_display": date_text,
                    "date": date_iso,
                    "is_home": is_home,
                    "home_raw": home_name,
                    "away_raw": away_name,
                    "opponent_raw": opponent_raw,
                    "stadium": "SVĐ Cẩm Phả" if is_home else None,
                    "attendance": None,
                    "referee": None,
                    "score_tqn": score_tqn,
                    "score_opp": score_opp,
                    "halftime_score": None,
                    "penalty_score": None,
                    "result": "W" if score_tqn > score_opp else ("D" if score_tqn == score_opp else "L"),
                    "events": [],
                    "stats": None,
                    "source": {
                        "verified": True,
                        "source_name": "Flashscore.vn",
                        "source_url": detail_url,
                        "last_checked": str(date.today()),
                    },
                }
            )

        print(f"[*] Found {len(match_queue)} V.League 1 matches (2014-2021). Scraping details...")
        sem = asyncio.Semaphore(CONCURRENCY)
        tasks = [
            scrape_match_detail(context, item, sem, i + 1, len(match_queue))
            for i, item in enumerate(match_queue)
        ]
        results = await asyncio.gather(*tasks)
        await browser.close()

    # Sort chronologically ascending
    results.sort(key=lambda x: (x["date"] or "", x["match_id"]))

    with open(OUTPUT_RAW, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Summary stats
    by_season = {}
    players = set()
    opponents = set()
    total_events = 0
    for m in results:
        by_season[m["season"]] = by_season.get(m["season"], 0) + 1
        opponents.add(m["opponent_raw"])
        for ev in m["events"]:
            total_events += 1
            if ev["player_name_raw"]:
                players.add(ev["player_name_raw"])
            if ev["assist_by_raw"]:
                players.add(ev["assist_by_raw"])

    print("\n=== SCRAPE COMPLETE ===")
    print(f"Total matches saved: {len(results)} -> {OUTPUT_RAW}")
    print(f"Total goal/red_card events: {total_events}")
    print("By season:", dict(sorted(by_season.items())))
    print(f"Unique opponents ({len(opponents)}):", sorted(opponents))
    print(f"Unique player names ({len(players)}):", sorted(players))


if __name__ == "__main__":
    asyncio.run(main())
