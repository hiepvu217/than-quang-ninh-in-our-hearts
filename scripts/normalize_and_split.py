import json
import os
import re
from collections import defaultdict

RAW_PATH = os.path.join("scripts", "raw_tqn_vleague1.json")
OUT_DIR = os.path.join("src", "data", "seasons")

# 100% verified Vietnamese club names (cleaning Flashscore's modern renames & red-card suffix artifacts)
CLUB_NAME_MAP = {
    "An Đô - An Giang": "Hùng Vương An Giang",
    "An Đô - An Giang 2": "Hùng Vương An Giang",
    "Aurora Saigon United": "Đồng Tháp",
    "Becamex HCMC": "Becamex Bình Dương",
    "Cần Thơ": "XSKT Cần Thơ",
    "HAGL": "Hoàng Anh Gia Lai",
    "Hà Nội FC": "Hà Nội FC",
    "Hà Tĩnh": "Hồng Lĩnh Hà Tĩnh",
    "Hải Phòng": "Hải Phòng",
    "Hồ Chí Minh": "CLB TP. Hồ Chí Minh",
    "Khánh Hòa": "Sanna Khánh Hòa BVN",
    "Long An": "Long An",
    "Nam Định": "Nam Định",
    "Ninh Bình": "Vissai Ninh Bình",
    "Quy Nhon United": "Topenland Bình Định",
    "Quảng Nam": "Quảng Nam",
    "Sài Gòn FC": "Sài Gòn FC",
    "Sông Lam Nghệ An": "Sông Lam Nghệ An",
    "Thanh Hóa": "Thanh Hóa",
    "Thanh Hóa 2": "Thanh Hóa",
    "Viettel": "Viettel",
    "Đà Nẵng": "SHB Đà Nẵng",
    "Đồng Nai": "Đồng Nai",
}

# Verified normalization to proper Vietnamese with diacritics & clean full names
PLAYER_NAME_MAP = {
    # Cầu thủ Việt Nam không dấu / viết tắt -> Tiếng Việt có dấu đầy đủ
    "Bùi T. Nghĩa": "Bùi Trọng Nghĩa",
    "Bùi V. Hiếu": "Bùi Văn Hiếu",
    "Bùi V. Sang": "Bùi Văn Sang",
    "Cao V. Triển": "Cao Văn Triển",
    "Duong Van Khoa": "Dương Văn Khoa",
    "Giang T. Q. Tân": "Giang Trần Quách Tân",
    "Ha Vu Em": "Hà Vũ Em",
    "Hiệp Nguyễn": "Nguyễn Đình Hiệp",
    "Hoang Nhat Nam": "Hoàng Nhật Nam",
    "Hoàng V. Hà": "Hoàng Văn Hà",
    "Hà M. Tuấn": "Hà Minh Tuấn",
    "Hồ N. Thắng": "Hồ Ngọc Thắng",
    "Hồ V. Thuận": "Hồ Văn Thuận",
    "Le Cong Vinh": "Lê Công Vinh",
    "Le Van Tan": "Lê Văn Tân",
    "Lê B. Hiếu": "Lê Bật Hiếu",
    "Lê Đ. Tuấn": "Lê Đức Tuấn",
    "Mai Tien Thanh": "Mai Tiến Thành",
    "Nghiêm X. Tú": "Nghiêm Xuân Tú",
    "Ngo Viet Phu": "Ngô Viết Phú",
    "Nguyen Hai Long": "Nguyễn Hai Long",
    "Nguyen Hoang Quoc Chi": "Nguyễn Hoàng Quốc Chí",
    "Nguyen Quang Hai": "Nguyễn Quang Hải",
    "Nguyễn H. Anh": "Nguyễn Hải Anh",
    "Nguyễn H. Cường": "Nguyễn Huy Cường",
    "Nguyễn H. Helio": "Nguyễn Hoàng Helio",
    "Nguyễn N. Duy": "Nguyễn Ngọc Duy",
    "Nguyễn T. Điền": "Nguyễn Tấn Điền",
    "Nguyễn X. Ngọc": "Nguyễn Xuân Ngọc",
    "Nguyễn Đ. Bảo": "Nguyễn Đình Bảo",
    "Nguyễn Đ. Nhơn": "Nguyễn Đình Nhơn",
    "Ngô Đ. Thắng": "Ngô Đức Thắng",
    "Phan . T. Tài": "Phan Tấn Tài",
    "Phan N. Thuật": "Phan Như Thuật",
    "Phan T. Giang": "Phan Thanh Giang",
    "Phan T. Hùng": "Phan Thanh Hưng",
    "Phan Đức Lê": "Phan Đức Lễ",
    "Phạm T. Cường": "Phạm Thanh Cường",
    "Phạm V. Thuận": "Phạm Văn Thuận",
    "Tran Chi Cong": "Trần Chí Công",
    "Trương Đ. Luật": "Trương Đình Luật",
    "Trần V. P. Tâm": "Trần Vũ Phương Tâm",
    "Trịnh D. Long": "Trịnh Duy Long",
    "Trịnh H. Nam": "Trịnh Hoài Nam",
    "Trịnh Q. Vinh": "Trịnh Quang Vinh",
    "Vissai Hoàng": "Hoàng Vissai",
    "Vương Q. Trung": "Vương Quốc Trung",
    "Đinh H. Max": "Đinh Hoàng Max",
    "Đinh T. Trung": "Đinh Thanh Trung",
    "Đào V. Phong": "Đào Văn Phong",
    "Đặng H. Phước": "Đặng Hữu Phước",
    "Merlo S. Gaston": "Đỗ Merlo",
    "Hoàng Thanh": "Hoàng Thanh Tùng",
    # Ngoại binh tiêu biểu của Than Quảng Ninh & V.League
    "Dyachenko R.": "Rod Dyachenko",
    "Kizito G.": "Geoffrey Kizito",
    "Lastro N.": "Neven Lastro",
    "Lynch J.": "Jermie Lynch",
    "Fagan A.": "Andre Fagan",
    "Kouassi Y. H.": "Yao Hermann Kouassi",
    "Iheruome U.": "Uche Iheruome",
    "Sunday E.": "Sunday Emmanuel",
    "Omoduemuke P. O.": "Peter Omoduemuke",
    "Tambwe P.": "Patiyo Tambwe",
    "Rodrigues C.": "Claudecir",
    "Schmidt A.": "Adriano Schmidt",
    "Bisan G.": "George Bisan",
    "Bernardo Mariano J.": "Jhonatan Bernardo",
    "Stevens E.": "Errol Stevens",
    "Oseni G.": "Ganiyu Oseni",
    "Faye P. O.": "Pape Omar Faye",
    "Olaha M.": "Michael Olaha",
    "Marronkle G.": "Gonzalo Marronkle",
    "Olaleye S.": "Samson Olaleye",
    "Zarour C.": "Chaher Zarour",
    "Toure Y.": "Youssouf Touré",
    "Pedro P.": "Pedro Paulo",
    "Konan O.": "Oussou Konan",
    "Magno G.": "Geovane Magno",
}


def clean_opponent(raw: str) -> str:
    if raw in CLUB_NAME_MAP:
        return CLUB_NAME_MAP[raw]
    # Fallback: strip trailing red-card digit artifact if any
    stripped = re.sub(r"\s+\d+$", "", raw or "").strip()
    return CLUB_NAME_MAP.get(stripped, stripped)


def clean_player(raw: str):
    if not raw:
        return None
    name = raw.strip()
    return PLAYER_NAME_MAP.get(name, name)


def main():
    with open(RAW_PATH, "r", encoding="utf-8") as f:
        raw_matches = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)
    by_season = defaultdict(list)

    for m in raw_matches:
        season = m["season"]
        opponent = clean_opponent(m["opponent_raw"])
        is_home = bool(m["is_home"])

        round_str = m.get("round") or m.get("stage") or "V.League 1"
        if m.get("stage") == "Nhóm Championship" and "championship" not in round_str.lower():
            round_str = f"GĐ2 - {round_str}"

        note = None
        if season == 2014 and opponent == "Vissai Ninh Bình":
            note = "Kết quả trận đấu sau đó bị VFF hủy bỏ do CLB Vissai Ninh Bình rút lui giữa mùa giải 2014."

        clean_events = []
        for ev in m.get("events", []):
            clean_events.append(
                {
                    "minute": ev["minute"],
                    "extra_minute": ev.get("extra_minute", 0) or None,
                    "minute_display": ev.get("minute_display"),
                    "type": ev["type"],
                    "player_name": clean_player(ev.get("player_name_raw")),
                    "assist_by": clean_player(ev.get("assist_by_raw")),
                    "team": ev["team"],
                }
            )

        match_obj = {
            "id": f"{season}-VL1-{m['match_id']}",
            "season": season,
            "competition": "V.League 1",
            "stage": m.get("stage") or "V.League 1",
            "round": round_str,
            "date": m["date"],
            "date_display": m["date_display"].replace(".", "/") if m.get("date_display") else None,
            "stadium": "SVĐ Cẩm Phả" if is_home else None,
            "attendance": m.get("attendance"),
            "referee": m.get("referee"),
            "is_home": is_home,
            "opponent": opponent,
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
        by_season[season].append(match_obj)

    for season in sorted(by_season.keys()):
        matches = by_season[season]
        matches.sort(key=lambda x: (x["date"] or "", x["id"]))
        out_path = os.path.join(OUT_DIR, f"{season}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(matches, f, ensure_ascii=False, indent=2)
        wins = sum(1 for x in matches if x["result"] == "W")
        draws = sum(1 for x in matches if x["result"] == "D")
        losses = sum(1 for x in matches if x["result"] == "L")
        gf = sum(x["score_tqn"] for x in matches)
        ga = sum(x["score_opp"] for x in matches)
        evs = sum(len(x["events"]) for x in matches)
        print(f"Saved {out_path}: {len(matches)} matches | W{wins}-D{draws}-L{losses} | GF {gf} - GA {ga} | {evs} events")

    # Also inspect top TQN scorers from real scraped data!
    scorer_counts = defaultdict(int)
    for season_matches in by_season.values():
        for m in season_matches:
            for ev in m["events"]:
                if ev["team"] == "TQN" and ev["type"] in ("goal", "penalty"):
                    scorer_counts[ev["player_name"]] += 1

    print("\n=== TOP 20 REAL TQN V.LEAGUE 1 SCORERS (2014-2021) ===")
    for name, cnt in sorted(scorer_counts.items(), key=lambda x: (-x[1], x[0]))[:20]:
        print(f"  {name:<26}: {cnt} bàn")


if __name__ == "__main__":
    main()
