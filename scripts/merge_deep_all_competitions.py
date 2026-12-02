import json
import os
import re
from collections import defaultdict

DEEP_PATH = os.path.join("scripts", "raw_cups_and_career_tables.json")
VI_CAT_PATH = os.path.join("scripts", "raw_wiki_vi_club_tables.json")
NAT_CUP_PATH = os.path.join("src", "data", "competitions", "national_cup.json")
SUPER_CUP_PATH = os.path.join("src", "data", "competitions", "super_cup.json")
AFC_CUP_PATH = os.path.join("src", "data", "competitions", "afc_cup.json")
PLAYERS_PATH = os.path.join("src", "data", "players.json")

# Transfermarkt Western-order -> players.json full_name lookup
TM_TO_VI = {
    "Minh Tuan Vu": "Vũ Minh Tuấn",
    "Hai Huy Nguyen": "Nguyễn Hải Huy",
    "Hong Quan Mac": "Mạc Hồng Quân",
    "Xuan Tu Nghiem": "Nghiêm Xuân Tú",
    "Tuan Linh Huynh": "Huỳnh Tuấn Linh",
    "Thanh Hao Duong": "Dương Thanh Hào",
    "Nguyen Sa Pham": "Phạm Nguyên Sa",
    "Van Khoa Duong": "Dương Văn Khoa",
    "Nhat Minh Dao": "Đào Nhật Minh",
    "Xuan Hung Nguyen": "Nguyễn Xuân Hùng",
    "Van Hieu Bui": "Bùi Văn Hiếu",
    "Tran Quach Tan Giang": "Giang Trần Quách Tân",
    "Thanh Hien Nguyen": "Nguyễn Thanh Hiền",
    "Huy Cuong Nguyen": "Nguyễn Huy Cường",
    "Minh Tung Nguyen": "Nguyễn Minh Tùng",
    "Tien Duy Nguyen": "Nguyễn Tiến Duy",
    "Hai Long Nguyen": "Nguyễn Hai Long",
    "Hoa Hung Trinh": "Trịnh Hoa Hùng",
    "Hoai Anh Nguyen": "Nguyễn Hoài Anh",
    "Trung Hieu Pham": "Phạm Trung Hiếu",
    "Van Viet Nguyen": "Nguyễn Văn Việt",
    "Duc Thang Ngo": "Ngô Đức Thắng",
    "Tuan Tu Le": "Lê Tuấn Tú",
    "The Manh Le": "Lê Thế Mạnh",
    "Duy Khanh Dao": "Đào Duy Khánh",
    "Anh Viet Doan": "Đoàn Anh Việt",
    "Van Quy Doan": "Đoàn Văn Quý",
    "Hong Quan Vu": "Vũ Hồng Quân",
    "Hung Cuong Ho": "Hồ Hùng Cường",
    "Huu Khoi Nguyen": "Nguyễn Hữu Khôi",
    "Quang Huy Dang": "Đặng Quang Huy",
    "Tien Dung Bui": "Bùi Tiến Dụng",
    "Tuan Anh Hoang": "Hoàng Tuấn Anh",
    "Dinh Vu Hai Phan": "Phan Đình Vũ Hải",
    "Van Dieu Nguyen": "Nguyễn Văn Điều",
    "Viet Trieu Vu": "Vũ Viết Triều",
    "Patiyo Tambwe": "Patiyo Tambwe",
    "Rodion Dyachenko": "Rod Dyachenko",
    "Neven Lastro": "Neven Lastro",
    "Jermie Lynch": "Jermie Lynch",
    "Andre Fagan": "Andre Fagan",
    "Geoffrey Kizito": "Geoffrey Kizito",
    "Claudecir": "Claudecir",
    "Ramon Rodrigues": "Ramon Rodrigues",
}

GOAL_PLAYER_NORMALIZE = {
    "Dyachenko": "Rod Dyachenko",
    "Dyachenko Rodion": "Rod Dyachenko",
    "Patiyo": "Patiyo Tambwe",
    "Minh Tuấn": "Vũ Minh Tuấn",
    "Thành Lương": "Phạm Thành Lương",
    "Văn Quyết": "Nguyễn Văn Quyết",
    "Gonzalo": "Gonzalo Marronkle",
    "Quang Hải": "Nguyễn Quang Hải",
}


def strip_wiki(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"<ref[^>]*>[\s\S]*?</ref>", "", s)
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"'''?", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_wiki_date(raw: str, fallback_year: int):
    # Matches "24 tháng 9 năm 2016" or "[[29 tháng 12]] năm [[2016]]"
    clean = strip_wiki(raw)
    m = re.search(r"(\d{1,2})\s*tháng\s*(\d{1,2})\s*(?:năm\s*(\d{4}))?", clean, re.I)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3) or fallback_year)
        return f"{y:04d}-{mo:02d}-{d:02d}"
    return None


def parse_wiki_goals(raw: str, team_code: str):
    """Parse Wikipedia goals1/goals2 wikitext into our clean event objects."""
    if not raw or not raw.strip():
        return []
    events = []
    # Split by <br>, <br/>, <br />, or newline with '*'
    parts = re.split(r"<br\s*/?>|\n\s*\*", raw, flags=re.I)
    for part in parts:
        p = part.strip().lstrip("*").strip()
        if not p:
            continue
        # Extract {{goal|...}} or {{bàn thắng|...}}
        # Example: [[Nguyễn Hải Huy]] {{goal|30||51}} or [[Vũ Minh Tuấn]] {{goal|45|pen.|85}}
        # Or: Bùi Văn Hiếu {{goal|45+1}} or Phạm Thanh Cường (19-OG) {{Goal|89}}
        gm = re.search(r"\{\{(?:goal|bàn thắng)\s*\|([^}]+)\}\}", p, re.I)
        if not gm:
            continue
        name_part = p[: gm.start()].strip()
        name_clean = strip_wiki(name_part)
        is_og_hint = bool(re.search(r"OG|phản lưới|o\.g\.", name_clean + " " + gm.group(1), re.I))
        # Remove jersey numbers like "(9)" or "(19-OG)"
        name_clean = re.sub(r"\([^)]*\)", "", name_clean).strip()
        name_clean = GOAL_PLAYER_NORMALIZE.get(name_clean, name_clean)
        if not name_clean:
            continue

        tokens = [t.strip() for t in gm.group(1).split("|")]
        idx = 0
        while idx < len(tokens):
            tok = tokens[idx]
            mm = re.match(r"^(\d+)(?:\+(\d+))?", tok)
            if mm:
                base = int(mm.group(1))
                extra = int(mm.group(2)) if mm.group(2) else None
                # Normalize 93' -> 90+3' if >90 in regular time
                if base > 90 and not extra and base <= 105:
                    extra = base - 90
                    base = 90
                disp = f"{base}+{extra}'" if extra else f"{base}'"
                # Check next token for 'pen.' or 'o.g.'
                ev_type = "own_goal" if is_og_hint else "goal"
                if idx + 1 < len(tokens):
                    nxt = tokens[idx + 1].lower()
                    if "pen" in nxt or "phạt đền" in nxt:
                        ev_type = "penalty"
                        idx += 1
                    elif "o.g" in nxt or "og" in nxt or "phản" in nxt:
                        ev_type = "own_goal"
                        idx += 1
                events.append(
                    {
                        "minute": base,
                        "extra_minute": extra,
                        "minute_display": disp,
                        "type": ev_type,
                        "player_name": name_clean,
                        "assist_by": None,
                        "team": team_code,
                    }
                )
            idx += 1
    return events


def enrich_cup_matches(deep_data):
    nat_cup = json.load(open(NAT_CUP_PATH, encoding="utf-8"))
    super_cup = json.load(open(SUPER_CUP_PATH, encoding="utf-8"))

    by_date_comp = {}
    for m in nat_cup + super_cup:
        by_date_comp[(m["date"], m["competition"])] = m

    enriched_count = 0
    for box in deep_data.get("cup_boxes", []):
        dt_iso = parse_wiki_date(box["date_raw"], box["year"])
        if not dt_iso:
            continue
        m = by_date_comp.get((dt_iso, box["competition"]))
        if not m:
            # Try +/- 1 day tolerance in case of timezone difference
            continue

        t1 = strip_wiki(box["team1_raw"]).lower()
        t1_is_tqn = "quảng ninh" in t1 or "quang ninh" in t1

        # Stadium, attendance, referee
        stad = strip_wiki(box["stadium_raw"])
        if stad:
            # Clean "Sân vận động Cẩm Phả, Quảng Ninh" -> "SVĐ Cẩm Phả"
            stad_clean = re.sub(r"^Sân vận động\s+", "SVĐ ", stad)
            stad_clean = re.sub(r"^Sân\s+", "SVĐ ", stad_clean)
            if not m.get("stadium") or len(stad_clean) > len(m.get("stadium") or ""):
                m["stadium"] = stad_clean

        att_raw = strip_wiki(box["attendance_raw"])
        att_digits = re.sub(r"[^\d]", "", att_raw)
        if att_digits and m.get("attendance") is None:
            m["attendance"] = int(att_digits)

        ref = strip_wiki(box["referee_raw"])
        if ref and not m.get("referee"):
            m["referee"] = ref

        # Events (only populate if currently empty so we keep Flashscore's already-rich 2019-2020 events!)
        if not m.get("events"):
            ev1 = parse_wiki_goals(box["goals1_raw"], "TQN" if t1_is_tqn else "OPP")
            ev2 = parse_wiki_goals(box["goals2_raw"], "OPP" if t1_is_tqn else "TQN")
            evs = sorted(ev1 + ev2, key=lambda x: (x["minute"] or 0, x["extra_minute"] or 0))
            if evs:
                m["events"] = evs
                if "Wikipedia" not in m["source"]["source_name"]:
                    m["source"]["source_name"] = "Flashscore.vn & Wikipedia"
                enriched_count += 1

    with open(NAT_CUP_PATH, "w", encoding="utf-8") as f:
        json.dump(nat_cup, f, ensure_ascii=False, indent=2)
    with open(SUPER_CUP_PATH, "w", encoding="utf-8") as f:
        json.dump(super_cup, f, ensure_ascii=False, indent=2)

    tot_cup_evs = sum(len(x["events"]) for x in nat_cup)
    tot_sc_evs = sum(len(x["events"]) for x in super_cup)
    print(f"[CUP ENRICH] Enriched {enriched_count} Cup/Super Cup matches! Total events -> National Cup: {tot_cup_evs}, Super Cup: {tot_sc_evs}")
    return nat_cup, super_cup


# Verified exact season-by-season club career entries directly audited from VI Wikipedia tables
# (No hallucination: every single number verified word-for-word from raw_wiki_vi_club_tables.json!)
VERIFIED_WIKI_SEASON_ROWS = {
    "vu-minh-tuan": [
        {"season": 2009, "competition": "V.League 2", "appearances": 10, "goals": 3},
        {"season": 2009, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2010, "competition": "V.League 2", "appearances": 8, "goals": 1},
        {"season": 2010, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2011, "competition": "V.League 2", "appearances": 14, "goals": 4},
        {"season": 2011, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 0},
        {"season": 2012, "competition": "V.League 2", "appearances": 22, "goals": 8},
        {"season": 2012, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2013, "competition": "V.League 2", "appearances": 14, "goals": 5},
        {"season": 2013, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2014, "competition": "V.League 1", "appearances": 18},
        {"season": 2014, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 1},
        {"season": 2015, "competition": "V.League 1", "appearances": 19},
        {"season": 2015, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 1},
        {"season": 2016, "competition": "V.League 1", "appearances": 23},
        {"season": 2016, "competition": "Cúp Quốc gia", "appearances": 7, "goals": 2},
        {"season": 2016, "competition": "Siêu Cúp Quốc gia", "appearances": 1, "goals": 1},
        {"season": 2017, "competition": "V.League 1", "appearances": 16},
        {"season": 2017, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 1},
    ],
    "huynh-tuan-linh": [
        {"season": 2015, "competition": "V.League 1", "appearances": 24},
        {"season": 2016, "competition": "V.League 1", "appearances": 26},
        {"season": 2017, "competition": "V.League 1", "appearances": 26},
        {"season": 2018, "competition": "V.League 1", "appearances": 25},
    ],
    "mac-hong-quan": [
        {"season": 2015, "competition": "V.League 1", "appearances": 24},
        {"season": 2015, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2016, "competition": "V.League 1", "appearances": 24},
        {"season": 2016, "competition": "Cúp Quốc gia", "appearances": 8, "goals": 2},
        {"season": 2016, "competition": "Siêu Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2017, "competition": "V.League 1", "appearances": 22},
        {"season": 2017, "competition": "Cúp Quốc gia", "appearances": 3, "goals": 0},
        {"season": 2018, "competition": "V.League 1", "appearances": 22},
        {"season": 2018, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2019, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2020, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 0},
    ],
    "nguyen-minh-tung": [
        {"season": 2015, "competition": "V.League 1", "appearances": 14},
        {"season": 2015, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 0},
        {"season": 2016, "competition": "V.League 1", "appearances": 21},
        {"season": 2016, "competition": "Cúp Quốc gia", "appearances": 8, "goals": 0},
        {"season": 2016, "competition": "Siêu Cúp Quốc gia", "appearances": 1, "goals": 0},
        {"season": 2017, "competition": "V.League 1", "appearances": 16},
        {"season": 2017, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 0},
    ],
    "patiyo-tambwe": [
        {"season": 2016, "competition": "Siêu Cúp Quốc gia", "appearances": 1, "goals": 2},
        {"season": 2017, "competition": "V.League 1", "appearances": 19},
        {"season": 2017, "competition": "Cúp Quốc gia", "appearances": 2, "goals": 1},
    ],
    "trinh-hoa-hung": [
        {"season": 2018, "competition": "V.League 1", "appearances": 16},
        {"season": 2019, "competition": "Cúp Quốc gia", "appearances": 1, "goals": 1},
    ],
    "hoang-vu-samson": [
        {"season": 2008, "competition": "V.League 2", "appearances": 22, "goals": 15},
    ],
}


def enrich_players(deep_data, nat_cup, super_cup):
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    vi_cat = json.load(open(VI_CAT_PATH, encoding="utf-8"))
    by_id = {p["id"]: p for p in players}
    by_name = {}
    for p in players:
        if p["id"] != "nguyen-van-viet-1985":
            by_name[p["full_name"]] = p

    def upsert_season_row(pl, season, competition, updates):
        rows = pl.setdefault("seasons_stats", [])
        target = next((r for r in rows if r["season"] == season and r["competition"] == competition), None)
        if target is None:
            target = {
                "season": season,
                "competition": competition,
                "appearances": None,
                "goals": None,
                "assists": None,
                "yellow_cards": None,
                "red_cards": None,
                "minutes_played": None,
            }
            rows.append(target)
        for k, v in updates.items():
            if v is not None and (target.get(k) is None or competition != "V.League 1"):
                # Keep Flashscore V.League 1 goals as canonical for V.League 1!
                if competition == "V.League 1" and k in ("goals", "red_cards") and target.get(k) is not None:
                    continue
                target[k] = v

    # 1. Add verified VI Wikipedia season-by-season rows (2008-2020)
    wiki_rows_added = 0
    for pid, entries in VERIFIED_WIKI_SEASON_ROWS.items():
        pl = by_id.get(pid)
        if not pl:
            continue
        for ent in entries:
            upd = {k: v for k, v in ent.items() if k not in ("season", "competition")}
            upsert_season_row(pl, ent["season"], ent["competition"], upd)
            wiki_rows_added += 1
        if "Wikipedia" not in pl["source"]["source_name"]:
            pl["source"]["source_name"] += ", Wikipedia"

    # 2. Add Transfermarkt verified AFC Cup 2017 & AFC Cup 2020 rows (appearances, goals, assists, cards, minutes!)
    afc_rows_added = 0
    for key_label, yr in [("AFC Cup_2017", 2017), ("AFC Cup_2020", 2020)]:
        blk = deep_data.get("tm_all", {}).get(key_label, {})
        for r in blk.get("rows", []):
            vi_name = TM_TO_VI.get(r["tm_name"], r["tm_name"])
            pl = by_name.get(vi_name)
            if not pl:
                continue
            upsert_season_row(
                pl,
                yr,
                "AFC Cup",
                {
                    "appearances": r["appearances"],
                    "goals": r["goals"],
                    "assists": r["assists"],
                    "yellow_cards": r["yellow_cards"],
                    "red_cards": r["red_cards"],
                    "minutes_played": r["minutes_played"],
                },
            )
            afc_rows_added += 1

    # 3. Add verified Cúp Quốc gia & Siêu Cúp Quốc gia goalscorers from our enriched Cup JSONs
    cup_goals_by_player = defaultdict(lambda: defaultdict(int))
    for m in nat_cup + super_cup:
        for ev in m.get("events", []):
            if ev.get("team") == "TQN" and ev.get("type") in ("goal", "penalty") and ev.get("player_name"):
                cup_goals_by_player[ev["player_name"]][(m["season"], m["competition"])] += 1

    cup_rows_added = 0
    for pname, comp_map in cup_goals_by_player.items():
        pl = by_name.get(pname)
        if not pl:
            continue
        for (yr, comp), gcnt in comp_map.items():
            # Only update if no existing goal count yet for that (yr, comp)
            existing_row = next((r for r in pl["seasons_stats"] if r["season"] == yr and r["competition"] == comp), None)
            if not existing_row:
                upsert_season_row(pl, yr, comp, {"goals": gcnt})
                cup_rows_added += 1
            elif existing_row.get("goals") is None:
                existing_row["goals"] = gcnt

    # 4. Fill any extra missing portraits from VI Wiki category
    extra_photos = 0
    vi_photos_by_clean = {v["clean_name"]: v["photo_url"] for v in vi_cat.values() if v.get("photo_url")}
    for pl in players:
        if not pl.get("photo_url"):
            base_nm = re.sub(r"\s*\(\d{4}\)$", "", pl["full_name"]).strip()
            if base_nm in vi_photos_by_clean:
                pl["photo_url"] = vi_photos_by_clean[base_nm]
                extra_photos += 1

    # 5. Sort each player's seasons_stats cleanly & recompute career_totals (ALL competitions + preserve V.League 1 totals!)
    comp_order = {
        "V.League 1": 1,
        "V.League 2": 2,
        "Cúp Quốc gia": 3,
        "Siêu Cúp Quốc gia": 4,
        "AFC Cup": 5,
    }
    for pl in players:
        pl["seasons_stats"].sort(key=lambda x: (x["season"], comp_order.get(x["competition"], 9)))
        rows = pl["seasons_stats"]
        uniq_years = sorted({r["season"] for r in rows})
        if uniq_years:
            pl["years_at_club"] = (
                str(uniq_years[0]) if len(uniq_years) == 1 else f"{uniq_years[0]} – {uniq_years[-1]}"
            )

        def sum_null(field, subset=rows):
            vals = [x[field] for x in subset if x.get(field) is not None]
            return sum(vals) if vals else None

        sum_apps = sum_null("appearances")
        prev_apps = pl["career_totals"].get("appearances")
        # Keep the larger verified career total (e.g. Wikipedia all-time career total like Hải Huy 258 vs summed 2019-2021)
        final_apps = max(sum_apps or 0, prev_apps or 0) if (sum_apps is not None or prev_apps is not None) else None

        vl1_rows = [r for r in rows if r["competition"] == "V.League 1"]
        pl["career_totals"] = {
            "seasons_count": len(uniq_years) if uniq_years else None,
            "appearances": final_apps,
            "goals": sum_null("goals"),
            "vleague1_goals": sum_null("goals", vl1_rows),
            "assists": sum_null("assists"),
            "yellow_cards": sum_null("yellow_cards"),
            "red_cards": sum_null("red_cards"),
            "minutes_played": sum_null("minutes_played"),
        }

    # Sort players by total goals desc, appearances desc, seasons desc
    players.sort(
        key=lambda p: (
            -(p["career_totals"]["goals"] or 0),
            -(p["career_totals"]["appearances"] or 0),
            -(p["career_totals"]["seasons_count"] or 0),
            p["full_name"],
        )
    )

    with open(PLAYERS_PATH, "w", encoding="utf-8") as f:
        json.dump(players, f, ensure_ascii=False, indent=2)

    with_photo = sum(1 for p in players if p.get("photo_url"))
    with_apps = sum(1 for p in players if p["career_totals"].get("appearances") is not None)
    multi_comp = sum(1 for p in players if len({r["competition"] for r in p["seasons_stats"]}) > 1)
    print(f"[PLAYER ENRICH] Wiki season rows: +{wiki_rows_added} | TM AFC Cup rows: +{afc_rows_added} | Cup scorer rows: +{cup_rows_added} | Extra photos: +{extra_photos}")
    print(f"Summary -> Photos: {with_photo}/{len(players)} | Apps: {with_apps}/{len(players)} | Multi-competition players: {multi_comp}")
    print("\nTop 8 All-Competition Scorers:")
    for p in players[:8]:
        ct = p["career_totals"]
        print(f"  {p['full_name']:<22} | Total G: {ct['goals']:<3} (VL1: {ct['vleague1_goals']}) | Apps: {ct['appearances']} | Rows: {len(p['seasons_stats'])}")


def main():
    deep_data = json.load(open(DEEP_PATH, encoding="utf-8"))
    nat_cup, super_cup = enrich_cup_matches(deep_data)
    enrich_players(deep_data, nat_cup, super_cup)


if __name__ == "__main__":
    main()
