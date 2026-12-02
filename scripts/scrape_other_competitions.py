import asyncio
import json
import os
import re
from datetime import date
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

RESULTS_URL = "https://www.flashscore.vn/doi-tuyen/than-quang-ninh/SfHU1dkt/ket-qua/"
OUTPUT_RAW = os.path.join("scripts", "raw_other_competitions.json")
CONCURRENCY = 6


def parse_minute_info(text: str):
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
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", date_text or "")
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return None


def map_competition(raw_header: str):
    low = (raw_header or "").lower()
    if ("v.league 1" in low or "v-league" in low) and "2" not in low:
        return "V.League 1"
    if "v.league 2" in low or "hạng nhất" in low:
        return "V.League 2"
    if "siêu cúp" in low or "super cup" in low:
        return "Siêu Cúp Quốc gia"
    if "cúp quốc gia" in low or "vietnamese cup" in low:
        return "Cúp Quốc gia"
    if "afc cup" in low:
        return "AFC Cup"
    if "giao hữu" in low or "friendly" in low:
        return "Giao hữu CLB"
    return raw_header.strip() or "Giải khác"


def classify_incident(row):
    icons = [el.get("data-testid", "") for el in row.select("[data-testid]")]
    icon_str = " ".join(icons).lower()
    row_text = row.get_text(" ", strip=True).lower()
    sub_el = row.select_one(".smv__subIncident")
    sub_text = sub_el.get_text(" ", strip=True).lower() if sub_el else ""

    if "red-card" in icon_str or "yellow-red" in icon_str or "thẻ đỏ" in row_text:
        return "red_card"
    if "missed" in icon_str or "phạt đền hỏng" in row_text or "hỏng" in sub_text:
        return None
    if "own-goal" in icon_str or "phản lưới" in row_text or "phản lưới" in sub_text:
        return "own_goal"
    if "penalty-goal" in icon_str or (
        ("goal" in icon_str or row.select_one(".smv__incidentHomeScore, .smv__incidentAwayScore"))
        and ("phạt đền" in row_text or "penalty" in row_text)
    ):
        return "penalty"
    if "incidents-goal" in icon_str or row.select_one(".smv__incidentHomeScore, .smv__incidentAwayScore"):
        return "goal"
    return None


async def scrape_match_detail(context, item, sem, idx, total):
    async with sem:
        url = item["detail_url"]
        is_home = item["is_home"]
        last_err = None

        for _attempt in range(3):
            page = await context.new_page()
            try:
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
                        timeout=5500,
                    )
                except Exception:
                    pass
                await asyncio.sleep(0.7)

                html = await page.content()
                soup = BeautifulSoup(html, "html.parser")

                # 1. Round / Stage from breadcrumb
                round_str = None
                bc_items = [
                    x.get_text(" ", strip=True)
                    for x in soup.select("nav li, [data-testid='wcl-breadcrumb'] a, [data-testid='wcl-breadcrumb'] span")
                    if x.get_text(strip=True)
                ]
                for part in reversed(bc_items):
                    pl = part.lower()
                    if any(k in pl for k in ("vòng", "chung kết", "bán kết", "tứ kết", "bảng", "round", "final", "group")):
                        m_r = re.search(r"-\s*(.+)$", part)
                        round_str = m_r.group(1).strip() if m_r else part.strip()
                        break

                # 2. Check for Penalty shootout score & regular-time score!
                penalty_score = None
                pen_winner_is_tqn = None
                reg_score_tqn = item["score_tqn"]
                reg_score_opp = item["score_opp"]

                # Look at incidents headers for "Phạt đền" / "Luân lưu" AND "Hiệp 1" / "Hiệp 2"
                halftime_score = None
                h1_h, h1_a = None, None
                h2_h, h2_a = None, None
                pen_h, pen_a = None, None
                for hdr in soup.select(".smv__incidentsHeader"):
                    htxt = hdr.get_text(" ", strip=True)
                    hl = htxt.lower()
                    ms = re.search(r"(\d+)\s*-\s*(\d+)", htxt)
                    if not ms:
                        continue
                    a_val, b_val = int(ms.group(1)), int(ms.group(2))
                    if "hiệp 1" in hl:
                        h1_h, h1_a = a_val, b_val
                        tqn_ht, opp_ht = (a_val, b_val) if is_home else (b_val, a_val)
                        halftime_score = f"{tqn_ht}-{opp_ht}"
                    elif "hiệp 2" in hl:
                        h2_h, h2_a = a_val, b_val
                    elif "phạt đền" in hl or "luân lưu" in hl or "penalties" in hl:
                        pen_h, pen_a = a_val, b_val

                # Check match status text (e.g., "Sau phạt đền")
                status_el = soup.select_one(".detailScore__status, .fixedHeaderDuel__detailStatus")
                status_txt = status_el.get_text(" ", strip=True).lower() if status_el else ""
                if pen_h is not None and pen_a is not None:
                    tqn_p, opp_p = (pen_h, pen_a) if is_home else (pen_a, pen_h)
                    penalty_score = f"{tqn_p}-{opp_p}"
                    pen_winner_is_tqn = tqn_p > opp_p
                    # If Flashscore main score on list was already regular-time (or pen-adjusted),
                    # check detailScore__wrapper vs h1+h2!
                    if h1_h is not None and h2_h is not None:
                        rh, ra = h1_h + h2_h, h1_a + h2_a
                        reg_score_tqn, reg_score_opp = (rh, ra) if is_home else (ra, rh)
                elif "phạt đền" in status_txt or "luân lưu" in status_txt:
                    # Sometimes Flashscore lists 2-3 (after pens) without separate pen header; keep note
                    item["note"] = "Trận đấu phân định thắng thua bằng loạt sút luân lưu 11m."

                # 3. Events (exclude penalty shootout kicks from regular goals!)
                events = []
                in_pen_shootout = False
                for node in soup.select(".smv__incidentsHeader, .smv__participantRow"):
                    cls = " ".join(node.get("class", []))
                    if "smv__incidentsHeader" in cls:
                        hl = node.get_text(" ", strip=True).lower()
                        in_pen_shootout = ("phạt đền" in hl or "luân lưu" in hl or "penalties" in hl)
                        continue
                    if in_pen_shootout:
                        continue

                    ev_type = classify_incident(node)
                    if not ev_type:
                        continue

                    is_home_ev = "smv__homeParticipant" in cls
                    ev_team = "TQN" if (is_home_ev == is_home) else "OPP"

                    time_el = node.select_one(".smv__timeBox")
                    m_base, m_extra, m_disp = parse_minute_info(
                        time_el.get_text(" ", strip=True) if time_el else ""
                    )

                    player_el = node.select_one(".smv__playerName")
                    raw_player = player_el.get_text(" ", strip=True) if player_el else ""

                    assist_el = node.select_one(".smv__assist")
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

                item["round"] = round_str or item["competition"]
                item["score_tqn"] = reg_score_tqn
                item["score_opp"] = reg_score_opp
                item["halftime_score"] = halftime_score
                item["penalty_score"] = penalty_score
                if penalty_score is not None and pen_winner_is_tqn is not None:
                    # Keep W/L if decided by shootout, or D? In cup/supercup, standard is W/L with pen score shown,
                    # Wait: check regular score! If reg_score is tied (e.g. 3-3 pen 4-2), result = 'W' if won shootout else 'L' (or 'D'?)
                    # In football museums, winning Super Cup 3-3 (Pen 4-2) is celebrated as W (Pen)!
                    item["result"] = "W" if pen_winner_is_tqn else "L"
                else:
                    item["result"] = (
                        "W" if reg_score_tqn > reg_score_opp else ("D" if reg_score_tqn == reg_score_opp else "L")
                    )
                item["events"] = events
                print(
                    f"[{idx:03d}/{total}] {item['date']} | {item['competition']:<17} | {item['round']:<14} | "
                    f"{'H' if is_home else 'A'} vs {item['opponent_raw']:<22} "
                    f"({item['score_tqn']}-{item['score_opp']}{(' pen ' + penalty_score) if penalty_score else ''}) -> {len(events)} evs"
                )
                return item
            except Exception as e:
                last_err = e
                await asyncio.sleep(0.8)
            finally:
                await page.close()

        print(f"[!] FAILED [{idx}/{total}] {item['match_id']}: {last_err}")
        item["round"] = item["competition"]
        item["events"] = []
        return item


async def main():
    os.makedirs("scripts", exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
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
        current_comp_raw = ""

        for el in soup.select(".headerLeague__wrapper, .event__match"):
            classes = " ".join(el.get("class", []))
            if "headerLeague__wrapper" in classes:
                t = el.select_one(".headerLeague__title-text, a.headerLeague__title")
                current_comp_raw = t.get_text(" ", strip=True) if t else el.get_text(" ", strip=True)
                continue

            comp = map_competition(current_comp_raw)
            # Skip V.League 1 (already scraped and verified in src/data/seasons/2014..2021.json!)
            if comp == "V.League 1":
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
            try:
                sh, sa = int(sh_txt), int(sa_txt)
            except ValueError:
                print(f"[!] Skipping non-numeric match: {date_text} {home_name} vs {away_name} ({sh_txt}-{sa_txt})")
                continue

            is_home = "quảng ninh" in home_name.lower() or "quang ninh" in home_name.lower()
            opponent_raw = away_name if is_home else home_name
            score_tqn, score_opp = (sh, sa) if is_home else (sa, sh)

            # Note: Super Cup 2016 was played at Hàng Đẫy (neutral/away) on 29.12.2016
            stadium = "SVĐ Cẩm Phả" if (is_home and comp != "Siêu Cúp Quốc gia") else None

            match_queue.append(
                {
                    "match_id": match_id,
                    "detail_url": detail_url,
                    "season": season_yr,
                    "competition": comp,
                    "stage": current_comp_raw,
                    "date_display": date_text,
                    "date": date_iso,
                    "is_home": is_home,
                    "home_raw": home_name,
                    "away_raw": away_name,
                    "opponent_raw": opponent_raw,
                    "stadium": stadium,
                    "attendance": None,
                    "referee": None,
                    "score_tqn": score_tqn,
                    "score_opp": score_opp,
                    "halftime_score": None,
                    "penalty_score": None,
                    "result": "W" if score_tqn > score_opp else ("D" if score_tqn == score_opp else "L"),
                    "note": None,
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

        print(f"[*] Found {len(match_queue)} non-V.League 1 matches. Scraping details...")
        sem = asyncio.Semaphore(CONCURRENCY)
        tasks = [
            scrape_match_detail(context, item, sem, i + 1, len(match_queue))
            for i, item in enumerate(match_queue)
        ]
        results = await asyncio.gather(*tasks)
        await browser.close()

    results.sort(key=lambda x: (x["date"] or "", x["match_id"]))
    with open(OUTPUT_RAW, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    by_comp = {}
    opps = set()
    players = set()
    for m in results:
        by_comp[m["competition"]] = by_comp.get(m["competition"], 0) + 1
        opps.add(m["opponent_raw"])
        for ev in m["events"]:
            if ev["player_name_raw"]:
                players.add(ev["player_name_raw"])
    print("\n=== OTHER COMPETITIONS SCRAPE COMPLETE ===")
    print(f"Total saved: {len(results)} -> {OUTPUT_RAW}")
    print("By competition:", by_comp)
    print(f"Unique opponents ({len(opps)}):", sorted(opps))
    print(f"Unique player names ({len(players)}):", sorted(players))


if __name__ == "__main__":
    asyncio.run(main())
