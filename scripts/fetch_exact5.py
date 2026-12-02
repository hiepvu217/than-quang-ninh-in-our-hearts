import asyncio, json, os, re
from datetime import date
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

RESULTS_URL = "https://www.flashscore.vn/doi-tuyen/than-quang-ninh/SfHU1dkt/ket-qua/"
RAW_OTHER = "scripts/raw_other_competitions.json"
TARGETS = {"2FurOIJ6", "UN6bQDJc", "bTQqzNK8", "8xNV7zMt", "EyMYqC5k"}


def map_competition(raw_header: str):
    low = (raw_header or "").lower()
    if "v.league 2" in low or "hạng nhất" in low:
        return "V.League 2"
    if "cúp quốc gia" in low:
        return "Cúp Quốc gia"
    return raw_header.strip()


def parse_minute_info(text: str):
    if not text:
        return None, 0, None
    clean = text.strip().replace("’", "'")
    m = re.search(r"(\d+)(?:\+(\d+))?", clean)
    if not m:
        return None, 0, clean
    base = int(m.group(1))
    extra = int(m.group(2)) if m.group(2) else 0
    return base, extra, (f"{base}+{extra}'" if extra else f"{base}'")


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


async def main():
    raw = json.load(open(RAW_OTHER, encoding="utf-8"))
    existing_ids = {m["match_id"] for m in raw}
    todo = TARGETS - existing_ids
    if not todo:
        print("All 5 already present!")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        page = await ctx.new_page()
        await page.goto(RESULTS_URL, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2.5)
        try:
            btn = page.locator("#onetrust-accept-btn-handler")
            if await btn.is_visible(timeout=1500):
                await btn.click()
        except Exception:
            pass
        for _ in range(25):
            more = page.locator("text=Hiển thị thêm trận đấu")
            if await more.count() > 0 and await more.first.is_visible():
                await more.first.scroll_into_view_if_needed()
                await more.first.click()
                await asyncio.sleep(1.1)
            else:
                break

        soup = BeautifulSoup(await page.content(), "html.parser")
        found_items = []
        current_comp_raw = ""
        for el in soup.select(".headerLeague__wrapper, .event__match"):
            cls = " ".join(el.get("class", []))
            if "headerLeague__wrapper" in cls:
                t = el.select_one(".headerLeague__title-text, a.headerLeague__title")
                current_comp_raw = t.get_text(" ", strip=True) if t else el.get_text(" ", strip=True)
                continue
            mid = el.get("id", "").replace("g_1_", "")
            if mid not in todo:
                continue
            a = el.select_one("a.eventRowLink")
            href = a.get("href") if a else None
            if href and href.startswith("/"):
                href = "https://www.flashscore.vn" + href
            found_items.append((mid, map_competition(current_comp_raw), href))

        added = []
        for mid, comp, href in found_items:
            if not href:
                continue
            await page.goto(href, wait_until="domcontentloaded", timeout=25000)
            await asyncio.sleep(2.0)
            msoup = BeautifulSoup(await page.content(), "html.parser")
            dt_el = msoup.select_one(".duelParticipant__startTime")
            dt_txt = dt_el.get_text(" ", strip=True) if dt_el else ""
            m_dt = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", dt_txt)
            if not m_dt:
                print(f"[!] No date on {href}: {dt_txt}")
                continue
            date_clean = m_dt.group(0)
            date_iso = f"{m_dt.group(3)}-{m_dt.group(2)}-{m_dt.group(1)}"
            season_yr = int(m_dt.group(3))

            h_el = msoup.select_one(".duelParticipant__home .participant__participantName")
            a_el = msoup.select_one(".duelParticipant__away .participant__participantName")
            scores = [s.get_text(strip=True) for s in msoup.select(".detailScore__wrapper span") if s.get_text(strip=True).isdigit()]
            if not (h_el and a_el and len(scores) >= 2):
                continue
            home_name = h_el.get_text(" ", strip=True)
            away_name = a_el.get_text(" ", strip=True)
            sh, sa = int(scores[0]), int(scores[1])
            is_home = "quảng ninh" in home_name.lower() or "quang ninh" in home_name.lower()
            opp_raw = away_name if is_home else home_name
            score_tqn, score_opp = (sh, sa) if is_home else (sa, sh)

            bc = [x.get_text(" ", strip=True) for x in msoup.select("nav li, [data-testid='wcl-breadcrumb'] a, [data-testid='wcl-breadcrumb'] span") if x.get_text(strip=True)]
            round_str = None
            for part in reversed(bc):
                if any(k in part.lower() for k in ("vòng", "chung kết", "bán kết", "tứ kết", "bảng")):
                    m_r = re.search(r"-\s*(.+)$", part)
                    round_str = m_r.group(1).strip() if m_r else part.strip()
                    break

            events = []
            for node in msoup.select(".smv__participantRow"):
                ev_type = classify_incident(node)
                if not ev_type:
                    continue
                is_home_ev = "smv__homeParticipant" in " ".join(node.get("class", []))
                ev_team = "TQN" if (is_home_ev == is_home) else "OPP"
                time_el = node.select_one(".smv__timeBox")
                mb, me, md = parse_minute_info(time_el.get_text(" ", strip=True) if time_el else "")
                p_el = node.select_one(".smv__playerName")
                a_el = node.select_one(".smv__assist")
                raw_a = re.sub(r"^[(\s]+|[)\s]+$", "", a_el.get_text(" ", strip=True)) if a_el else None
                events.append({
                    "minute": mb,
                    "extra_minute": me,
                    "minute_display": md,
                    "type": ev_type,
                    "player_name_raw": p_el.get_text(" ", strip=True) if p_el else "",
                    "assist_by_raw": raw_a if (raw_a and ev_type != "red_card") else None,
                    "team": ev_team,
                })
            events.sort(key=lambda x: (x["minute"] is None, x["minute"] or 0, x["extra_minute"] or 0))
            added.append({
                "match_id": mid,
                "detail_url": href,
                "season": season_yr,
                "competition": comp,
                "stage": comp,
                "round": round_str or comp,
                "date_display": date_clean,
                "date": date_iso,
                "is_home": is_home,
                "home_raw": home_name,
                "away_raw": away_name,
                "opponent_raw": opp_raw,
                "stadium": "SVĐ Cẩm Phả" if is_home else None,
                "attendance": None,
                "referee": None,
                "score_tqn": score_tqn,
                "score_opp": score_opp,
                "halftime_score": None,
                "penalty_score": None,
                "result": "W" if score_tqn > score_opp else ("D" if score_tqn == score_opp else "L"),
                "note": None,
                "events": events,
                "stats": None,
                "source": {
                    "verified": True,
                    "source_name": "Flashscore.vn",
                    "source_url": href,
                    "last_checked": str(date.today()),
                },
            })
            print(f"  + {mid}: {date_iso} | {comp} | {round_str} | vs {opp_raw} ({score_tqn}-{score_opp}) -> {len(events)} evs")

        await browser.close()

    if added:
        raw.extend(added)
        raw.sort(key=lambda x: (x["date"] or "", x["match_id"]))
        with open(RAW_OTHER, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)
        print(f"Updated {RAW_OTHER} -> {len(raw)} total non-VL1 matches!")


if __name__ == "__main__":
    asyncio.run(main())
