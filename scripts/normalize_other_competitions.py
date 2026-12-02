import asyncio, json, os, re
from datetime import date
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

RAW_OTHER = "scripts/raw_other_competitions.json"
OUT_DIR = os.path.join("src", "data", "competitions")

LAST_5 = [
    ("2FurOIJ6", "Cúp Quốc gia"),
    ("UN6bQDJc", "Cúp Quốc gia"),
    ("bTQqzNK8", "Cúp Quốc gia"),
    ("8xNV7zMt", "Cúp Quốc gia"),
    ("EyMYqC5k", "V.League 2"),
]

# Complete Vietnamese & international club name normalization (2008-2021)
CLUB_NAME_MAP = {
    "An Đô - An Giang": "Hùng Vương An Giang",
    "Aurora Saigon United": "Đồng Tháp",
    "Bali United (Ina)": "Bali United (Indonesia)",
    "Becamex HCMC": "Becamex Bình Dương",
    "Bình Dương B": "TDC Bình Dương",
    "Cần Thơ": "XSKT Cần Thơ",
    "HAGL": "Hoàng Anh Gia Lai",
    "HP Hà Nội": "Hòa Phát Hà Nội",
    "Huế FC": "CLB Bóng đá Huế",
    "Hà Nội ACB": "Hà Nội ACB",
    "Hà Nội FC": "Hà Nội FC",
    "Hà Tĩnh": "Hồng Lĩnh Hà Tĩnh",
    "Hà Tĩnh (Vie)": "Hồng Lĩnh Hà Tĩnh",
    "Hải Phòng": "Hải Phòng",
    "Hồ Chí Minh": "CLB TP. Hồ Chí Minh",
    "Khánh Hòa": "Sanna Khánh Hòa BVN",
    "Lion City (Sgp)": "Home United (Singapore)",
    "Long An": "Long An",
    "Lâm Đồng": "Lâm Đồng",
    "NB Sài Gòn": "Navibank Sài Gòn",
    "Nam Định": "Nam Định",
    "Nam Định (Vie)": "Nam Định",
    "Ninh Bình": "Vissai Ninh Bình",
    "Quy Nhon United": "Bình Định",
    "Quân khu 5": "Quân khu 5",
    "Quân khu 7": "Quân khu 7",
    "Quảng Nam": "Quảng Nam",
    "Quảng Nam (Vie)": "Quảng Nam",
    "Quảng Ngãi": "Quảng Ngãi",
    "Svay Rieng (Cam)": "PKR Svay Rieng (Campuchia)",
    "Sài Gòn FC": "Sài Gòn FC",
    "Sài Gòn United": "Sài Gòn United",
    "Thep Pomina Tiền Giang": "Thép Pomina Tiền Giang",
    "Tiền Giang FC": "Tiền Giang",
    "Truong Tuoi Dong Nai": "Bình Phước",
    "United City (Phl)": "Ceres-Negros (Philippines)",
    "Viettel": "Viettel",
    "Xi măng Fico Tây Ninh": "XM Fico Tây Ninh",
    "Xuân Thành Sài Gòn": "Xuân Thành Sài Gòn",
    "Yadanarbon (Mya)": "Yadanarbon (Myanmar)",
    "Đà Nẵng": "SHB Đà Nẵng",
    "Đà Nẵng (Vie)": "SHB Đà Nẵng",
    "Đà Nẵng 2": "SHB Đà Nẵng",
    "Đồng Nai": "Đồng Nai",
}

PLAYER_NAME_MAP = {
    "Bùi V. Hiếu": "Bùi Văn Hiếu",
    "Duong Van Khoa": "Dương Văn Khoa",
    "Nghiêm X. Tú": "Nghiêm Xuân Tú",
    "Giang T. Q. Tân": "Giang Trần Quách Tân",
    "Nguyen Hai Long": "Nguyễn Hai Long",
    "Dyachenko R.": "Rod Dyachenko",
    "Kizito G.": "Geoffrey Kizito",
    "Walsh C.": "Chevaughn Walsh",
    "Mansaray V.": "Victor Mansaray",
    "Bruno Catanhede": "Bruno Cantanhede",
    "Fagan A.": "Andre Fagan",
    "Lastro N.": "Neven Lastro",
    "Lynch J.": "Jermie Lynch",
    "Tambwe P.": "Patiyo Tambwe",
    "Maranon Morejon B.": "Bienvenido Marañón",
    "Mbarga P.": "Privat Mbarga",
    "Platje M.": "Melvin Platje",
    "Plazibat S.": "Stipe Plazibat",
    "Porteria O.": "OJ Porteria",
    "Ramli F.": "Faris Ramli",
    "Spasojevic I.": "Ilija Spasojević",
    "Nizam K.": "Khairul Nizam",
    "Bin Jantan J.": "Juma'at Jantan",
    "Ui Yong Song": "Song Ui-young",
}


def clean_club(raw: str) -> str:
    s = re.sub(r"\s*(?:Đi tiếp vào vòng sau|Chiến thắng)\s*:.*$", "", raw or "").strip()
    s = re.sub(r"\s+\d+$", "", s).strip()
    return CLUB_NAME_MAP.get(s, s)


def clean_player(raw: str):
    if not raw:
        return None
    s = raw.strip()
    return PLAYER_NAME_MAP.get(s, s)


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


async def fetch_last5(existing_ids):
    fetched = []
    todo = [(mid, comp) for mid, comp in LAST_5 if mid not in existing_ids]
    if not todo:
        return fetched
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        page = await ctx.new_page()
        for mid, comp in todo:
            url = f"https://www.flashscore.vn/tran-dau/{mid}/"
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await asyncio.sleep(2.0)
            soup = BeautifulSoup(await page.content(), "html.parser")
            dt_el = soup.select_one(".duelParticipant__startTime")
            dt_txt = dt_el.get_text(" ", strip=True) if dt_el else ""
            m_dt = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", dt_txt)
            if not m_dt:
                print(f"[!] Could not parse date for {mid}: {dt_txt}")
                continue
            date_clean = m_dt.group(0)
            date_iso = f"{m_dt.group(3)}-{m_dt.group(2)}-{m_dt.group(1)}"
            season_yr = int(m_dt.group(3))

            h_el = soup.select_one(".duelParticipant__home .participant__participantName")
            a_el = soup.select_one(".duelParticipant__away .participant__participantName")
            scores = [s.get_text(strip=True) for s in soup.select(".detailScore__wrapper span") if s.get_text(strip=True).isdigit()]
            if not (h_el and a_el and len(scores) >= 2):
                print(f"[!] Incomplete DOM for {mid}")
                continue
            home_name = h_el.get_text(" ", strip=True)
            away_name = a_el.get_text(" ", strip=True)
            sh, sa = int(scores[0]), int(scores[1])
            is_home = "quảng ninh" in home_name.lower() or "quang ninh" in home_name.lower()
            opp_raw = away_name if is_home else home_name
            score_tqn, score_opp = (sh, sa) if is_home else (sa, sh)

            bc = [x.get_text(" ", strip=True) for x in soup.select("nav li, [data-testid='wcl-breadcrumb'] a, [data-testid='wcl-breadcrumb'] span") if x.get_text(strip=True)]
            round_str = None
            for part in reversed(bc):
                if any(k in part.lower() for k in ("vòng", "chung kết", "bán kết", "tứ kết", "bảng")):
                    m_r = re.search(r"-\s*(.+)$", part)
                    round_str = m_r.group(1).strip() if m_r else part.strip()
                    break

            events = []
            for node in soup.select(".smv__participantRow"):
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
            item = {
                "match_id": mid,
                "detail_url": page.url,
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
                    "source_url": page.url,
                    "last_checked": str(date.today()),
                },
            }
            fetched.append(item)
            print(f"  + FETCHED {mid}: {date_iso} | {comp} | {item['round']} | vs {opp_raw} ({score_tqn}-{score_opp}) -> {len(events)} evs")
        await browser.close()
    return fetched


async def main():
    raw = json.load(open(RAW_OTHER, encoding="utf-8"))
    existing_ids = {m["match_id"] for m in raw}
    extra = await fetch_last5(existing_ids)
    if extra:
        raw.extend(extra)
        raw.sort(key=lambda x: (x["date"] or "", x["match_id"]))
        with open(RAW_OTHER, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=2)

    # Normalize & split by competition into src/data/competitions/
    os.makedirs(OUT_DIR, exist_ok=True)
    buckets = {
        "vleague2": [],
        "national_cup": [],
        "super_cup": [],
        "afc_cup": [],
        "friendlies": [],
    }
    comp_to_file = {
        "V.League 2": "vleague2",
        "Cúp Quốc gia": "national_cup",
        "Siêu Cúp Quốc gia": "super_cup",
        "AFC Cup": "afc_cup",
        "Giao hữu CLB": "friendlies",
    }

    for m in raw:
        comp = m["competition"]
        bkey = comp_to_file.get(comp, "friendlies")
        opp = clean_club(m["opponent_raw"])
        # Historical accuracy notes for iconic matches
        note = m.get("note")
        if comp == "Siêu Cúp Quốc gia" and m["season"] == 2016:
            note = "Than Quảng Ninh hòa Hà Nội FC 3–3 sau 90 phút trên SVĐ Hàng Đẫy và thắng 4–2 ở loạt luân lưu 11m để giành Siêu Cúp Quốc gia 2016."
        elif comp == "Cúp Quốc gia" and m["date"] == "2016-09-29":
            note = "Chung kết lượt về Cúp Quốc gia 2016 tại SVĐ Hàng Đẫy: Than Quảng Ninh thắng 2–1 (tổng tỷ số 6–5 sau 2 lượt), lần đầu tiên vô địch Cúp Quốc gia!"
        elif comp == "Cúp Quốc gia" and m["date"] == "2016-09-24":
            note = "Chung kết lượt đi Cúp Quốc gia 2016 đầy kịch tính với 8 bàn thắng tại Chảo lửa Cẩm Phả."
        elif comp == "Cúp Quốc gia" and m["date"] == "2016-08-03":
            note = "Hòa 0–0 ở lượt về (tổng tỷ số 1–1), Than Quảng Ninh tiến vào Chung kết Cúp Quốc gia 2016 nhờ luật bàn thắng sân khách."
        elif comp == "AFC Cup" and m["season"] == 2020 and m["date"] == "2020-03-11":
            note = "Trận đấu cuối cùng của Than Quảng Ninh tại AFC Cup 2020 trước khi AFC hủy giải vì đại dịch COVID-19."

        clean_events = []
        for ev in m.get("events", []):
            clean_events.append({
                "minute": ev["minute"],
                "extra_minute": ev.get("extra_minute", 0) or None,
                "minute_display": ev.get("minute_display"),
                "type": ev["type"],
                "player_name": clean_player(ev.get("player_name_raw")),
                "assist_by": clean_player(ev.get("assist_by_raw")),
                "team": ev["team"],
            })

        # Clean date_display (remove 'KT Pen' etc.)
        dt_disp = m.get("date_display") or ""
        m_dt = re.search(r"(\d{2})[./](\d{2})[./](\d{4})", dt_disp)
        date_display_clean = f"{m_dt.group(1)}/{m_dt.group(2)}/{m_dt.group(3)}" if m_dt else (
            f"{m['date'][8:10]}/{m['date'][5:7]}/{m['date'][0:4]}" if m.get("date") else None
        )

        # Clean AFC Cup rounds
        rnd = m.get("round") or comp
        if comp == "AFC Cup" and rnd == "AFC Cup":
            rnd = "Vòng bảng"

        obj = {
            "id": f"{m['season']}-{bkey.upper()}-{m['match_id']}",
            "season": m["season"],
            "competition": comp,
            "stage": m.get("stage") or comp,
            "round": rnd,
            "date": m["date"],
            "date_display": date_display_clean,
            "stadium": m.get("stadium"),
            "attendance": m.get("attendance"),
            "referee": m.get("referee"),
            "is_home": bool(m["is_home"]),
            "opponent": opp,
            "score_tqn": m["score_tqn"],
            "score_opp": m["score_opp"],
            "halftime_score": m.get("halftime_score"),
            "penalty_score": m.get("penalty_score"),
            "result": m["result"],
            "note": note,
            "events": clean_events,
            "stats": m.get("stats"),
            "source": m["source"],
        }
        buckets[bkey].append(obj)

    print("\n=== SAVED ALL COMPETITIONS ===")
    total_saved = 0
    for bkey, items in buckets.items():
        items.sort(key=lambda x: (x["date"] or "", x["id"]))
        out_p = os.path.join(OUT_DIR, f"{bkey}.json")
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        w = sum(1 for x in items if x["result"] == "W")
        d = sum(1 for x in items if x["result"] == "D")
        l = sum(1 for x in items if x["result"] == "L")
        gf = sum(x["score_tqn"] for x in items)
        ga = sum(x["score_opp"] for x in items)
        evs = sum(len(x["events"]) for x in items)
        total_saved += len(items)
        print(f"  {out_p:<40}: {len(items):3d} matches | W{w}-D{d}-L{l} | GF {gf}-GA {ga} | {evs} events")
    print(f"TOTAL NON-VL1 SAVED: {total_saved} (+ 185 V.League 1 = {total_saved + 185} TOTAL MATCHES!)")


if __name__ == "__main__":
    asyncio.run(main())
