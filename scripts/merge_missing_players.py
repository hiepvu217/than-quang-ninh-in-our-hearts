import json
import re
import unicodedata
from pathlib import Path

PLAYERS_PATH = Path("src/data/players.json")
RAW_PATH = Path("scripts/raw_historical_rosters.json")

COMP_ORDER = {
    "V.League 1": 1,
    "Cúp Quốc gia": 2,
    "Siêu Cúp Quốc gia": 3,
    "AFC Cup": 4,
    "V.League 2": 5,
}

# Explicit alias table so NO duplicate player records are ever created
RAW_ALIAS_MAP = {
    "nsi amougou ch jose": "christian-nsi-amougou",
    "nsi amougou": "christian-nsi-amougou",
    "christian nsi amougou": "christian-nsi-amougou",
    "peter oghenebrorhien omodumeuke": "peter-omoduemuke",
    "peter omoduemuke": "peter-omoduemuke",
    "candelario gomez melquiades": "melquiades",
    "candelario gomez": "melquiades",
    "melquiades candelario": "melquiades",
    "melquiades": "melquiades",
    "kizito geofrey": "geoffrey-kizito",
    "kizito trung hieu": "geoffrey-kizito",
    "tran trung hieu": "geoffrey-kizito",
    "tran trung hieu kizito": "geoffrey-kizito",
    "geoffrey kizito": "geoffrey-kizito",
    "jardel capistrano": "jardel",
    "jardel": "jardel",
    "teofilo eydison": "eydison",
    "eydison teofilo soares": "eydison",
    "eydison": "eydison",
    "diego pierrera": "diogo-pereira",
    "pereira diogo junior": "diogo-pereira",
    "diogo pereira": "diogo-pereira",
    "andre diego fagan": "andre-fagan",
    "andre fagan": "andre-fagan",
    "jermie dwayne lynch": "jermie-lynch",
    "jeremie lynch": "jermie-lynch",
    "jermie lynch": "jermie-lynch",
    "ramon rodrigues de mesquita": "ramon-rodrigues",
    "ramon rodrigues": "ramon-rodrigues",
    "patrick leonardo carneiro da silva": "patrick-leonardo",
    "patrick leonardo": "patrick-leonardo",
    "rodion dyachenko": "rod-dyachenko",
    "rodion sergeyevich rod dyachenko": "rod-dyachenko",
    "dyachenko rodion sergey": "rod-dyachenko",
    "rod dyachenko": "rod-dyachenko",
    "marcus lima silva": "marcao",
    "marcao": "marcao",
    "belibi celestin didier": "didier-celestin-belibi",
    "didier celestin didier": "didier-celestin-belibi",
    "didier celestin belibi": "didier-celestin-belibi",
    "gianni bruno": "bruno-baiano",
    "alan bruno": "bruno-baiano",
    "bruno baiano": "bruno-baiano",
    "emmanuel chukwuemeka sunday": "sunday-emmanuel",
    "emmanuel chuwuemka sunday": "sunday-emmanuel",
    "emmanuel chuuemka sunday": "sunday-emmanuel",
    "sunday emmanuel": "sunday-emmanuel",
    "jhonatan bernardo mariano": "jhonatan-bernardo",
    "jhonatan bernardo": "jhonatan-bernardo",
    "vu minh tuan c": "vu-minh-tuan",
    "gustavo": "gustavo-sant-ana",
    "gustavo sant ana": "gustavo-sant-ana",
    "nguyen xuan quyen": "nguyen-xuan-quyen",
    "nguyen van viet": "nguyen-van-viet",  # 1989-born defender in 2014-2020 squads
    "kouassi yao hermann": "yao-hermann-kouassi",
    "yao hermann kouassi": "yao-hermann-kouassi",
}

POS_MAP = {
    "GK": "GK",
    "TM": "GK",
    "DF": "DF",
    "HV": "DF",
    "MF": "MF",
    "TV": "MF",
    "FW": "FW",
    "TĐ": "FW",
    "ST": "FW",
}

NAT_MAP = {
    "VIE": "Việt Nam",
    "VIETNAM": "Việt Nam",
    "BRA": "Brazil",
    "BRASIL": "Brazil",
    "BRAZIL": "Brazil",
    "CMR": "Cameroon",
    "CAMEROON": "Cameroon",
    "GHA": "Ghana",
    "GHANA": "Ghana",
    "NGA": "Nigeria",
    "NIGERIA": "Nigeria",
    "ESP": "Tây Ban Nha",
    "SPA": "Tây Ban Nha",
    "ARG": "Argentina",
    "CRO": "Croatia",
    "RUS": "Nga",
    "NGA ": "Nigeria",
    "JAM": "Jamaica",
    "UGA": "Uganda",
    "MDA": "Moldova",
}

# Verified enrichment / disambiguation metadata from cross-checked sources
NEW_PLAYER_SPECS = {
    "eduardo-h-furrier": {
        "full_name": "Eduardo H. Furrier",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": "FW",
        "shirt_numbers": [27],
        "extra_seasons": [2009, 2011],
        "season_goals": {2009: 16},
        "bio_note": "Tiền đạo người Brazil đoạt danh hiệu Vua phá lưới giải Hạng Nhất Quốc gia 2009 với 16 bàn thắng cho Than Quảng Ninh, trước khi trở lại khoác áo đội bóng vùng Mỏ mùa 2011.",
    },
    "tran-thanh-trung": {
        "full_name": "Trần Thành Trung",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "GK",
        "bio_note": "Thủ môn khoác áo Than Quảng Ninh giai đoạn 2011–2014 (từ Hạng Nhất lên V.League 1).",
    },
    "tran-tuan-linh": {
        "full_name": "Trần Tuấn Linh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "GK",
        "bio_note": "Thủ môn mang áo số 2 của Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2010–2011.",
    },
    "pham-hai-long": {
        "full_name": "Phạm Hải Long",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "GK",
    },
    "tran-dang-binh": {
        "full_name": "Trần Đăng Bình",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "GK",
    },
    "ngo-viet-anh": {
        "full_name": "Ngô Việt Anh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "bui-van-vu": {
        "full_name": "Bùi Văn Vũ",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "paulo-heriqte-casiano": {
        "full_name": "Paulo Heriqte Casiano",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": None,
        "bio_note": "Ngoại binh mang áo số 3 đăng ký trong đội hình Than Quảng Ninh mùa giải Hạng Nhất 2010.",
    },
    "rafael-souza-de-oliveira": {
        "full_name": "Rafael Souza De Oliveira",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": "FW",
        "bio_note": "Tiền đạo ngoại binh mang áo số 15 trong đội hình Than Quảng Ninh giai đoạn đầu mùa 2010.",
    },
    "nguyen-huynh-diep": {
        "full_name": "Nguyễn Huỳnh Điệp",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
        "bio_note": "Trung vệ từng thi đấu cho Than Quảng Ninh ở mùa giải Hạng Nhất Quốc gia 2010.",
    },
    "truong-huynh-diep": {
        "full_name": "Trương Huỳnh Điệp",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "FW",
        "bio_note": "Tiền đạo kỳ cựu gia nhập Than Quảng Ninh thi đấu tại giải Hạng Nhất Quốc gia 2010.",
    },
    "le-dinh-tai": {
        "full_name": "Lê Đình Tài",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "do-trong-hoa": {
        "full_name": "Đỗ Trọng Hòa",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "do-van-phu": {
        "full_name": "Đỗ Văn Phú",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "nguyen-trong-giap": {
        "full_name": "Nguyễn Trọng Giáp",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "nguyen-viet-hoan": {
        "full_name": "Nguyễn Việt Hoàn",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "hoang-van-thanh": {
        "full_name": "Hoàng Văn Thành",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "mai-ngoc-quang": {
        "full_name": "Mai Ngọc Quang",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "ngo-minh-manh": {
        "full_name": "Ngô Minh Mạnh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "nguyen-van-chinh": {
        "full_name": "Nguyễn Văn Chính",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "pham-cong-luan": {
        "full_name": "Phạm Công Luận",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "tran-dai-nghia": {
        "full_name": "Trần Đại Nghĩa",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "nguyen-canh-duong": {
        "full_name": "Nguyễn Cảnh Dương",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "dao-duy-hung": {
        "full_name": "Đào Duy Hưng",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "dinh-ngoc-tien": {
        "full_name": "Đinh Ngọc Tiến",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "FW",
    },
    "nguyen-van-dong": {
        "full_name": "Nguyễn Văn Đông",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "gaspard": {
        "full_name": "Gaspard",
        "nationality": "Cameroon",
        "is_foreign": True,
        "position": "MF",
        "bio_note": "Tiền vệ người Cameroon khoác áo số 8 của Than Quảng Ninh tại giải Hạng Nhất 2012.",
    },
    "luu-van-huong": {
        "full_name": "Lưu Văn Hương",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
    },
    "lai-viet-huy": {
        "full_name": "Lại Viết Huy",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "nguyen-van-tung": {
        "full_name": "Nguyễn Văn Tùng",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
    },
    "onyeky-philip-okoro": {
        "full_name": "Onyeky Philip Okoro",
        "nationality": "Ghana",
        "is_foreign": True,
        "position": "FW",
        "bio_note": "Tiền đạo người Ghana khoác áo số 30 của Than Quảng Ninh tại giải Hạng Nhất 2012.",
    },
    "nguyen-manh-tuan-anh": {
        "full_name": "Nguyễn Mạnh Tuấn Anh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
        "bio_note": "Tiền vệ người bản địa thi đấu giai đoạn 2013–2015 (không may gặp chấn thương nặng tại vòng 21 V.League 2014 trên SVĐ Cẩm Phả).",
    },
    "daniel-obo": {
        "full_name": "Daniel Obo",
        "nationality": "Ghana",
        "is_foreign": True,
        "position": "FW",
        "bio_note": "Tiền đạo người Ghana khoác áo số 9 góp sức vào chiến dịch giành ngôi Á quân Hạng Nhất 2013 đưa Than Quảng Ninh lên V.League 1.",
    },
    "pham-huu-tuong": {
        "full_name": "Phạm Hữu Tường",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "le-viet-khoa": {
        "full_name": "Lê Việt Khoa",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
    },
    "ngo-anh-tuan": {
        "full_name": "Ngô Anh Tuấn",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
        "bio_note": "Hậu vệ khoác áo số 22 của Than Quảng Ninh ở mùa giải V.League 1 đầu tiên (2014).",
    },
    "kieu-minh-duc": {
        "full_name": "Kiều Minh Đức",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
        "bio_note": "Tiền vệ khoác áo số 33 trong đội hình Than Quảng Ninh hai mùa V.League 1 (2014–2015).",
    },
}


def norm_tokens(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d")
    return tuple(re.findall(r"[a-z0-9]+", s))


def norm_token_key(s):
    return " ".join(sorted(norm_tokens(s)))


ALIAS_MAP = {norm_token_key(k): v for k, v in RAW_ALIAS_MAP.items()}


def slugify(s):
    return "-".join(norm_tokens(s))


def recompute_totals_and_coverage(p, preserved_cto=None):
    rows = p.get("seasons_stats", [])
    rows.sort(key=lambda r: (r["season"], COMP_ORDER.get(r["competition"], 99)))
    p["seasons_stats"] = rows

    fields = ("appearances", "goals", "assists", "yellow_cards", "red_cards", "minutes_played")
    totals = {"seasons_count": len({r["season"] for r in rows})}
    cov = {}
    missing_fields = []
    partial_fields = []
    labels = {
        "appearances": "số trận ra sân",
        "goals": "bàn thắng",
        "assists": "kiến tạo",
        "yellow_cards": "thẻ vàng",
        "red_cards": "thẻ đỏ",
        "minutes_played": "phút thi đấu",
    }

    for f in fields:
        vals = [r[f] for r in rows if r.get(f) is not None]
        if preserved_cto and f in preserved_cto and preserved_cto[f] is not None:
            totals[f] = preserved_cto[f]
            cov[f] = {
                "status": "career_total_only",
                "known_rows": len(vals),
                "total_rows": len(rows),
            }
            continue

        if not rows or not vals:
            totals[f] = None
            cov[f] = {"status": "missing", "known_rows": 0, "total_rows": len(rows)}
            missing_fields.append(labels[f])
        elif len(vals) == len(rows):
            totals[f] = sum(vals)
            cov[f] = {"status": "complete", "known_rows": len(vals), "total_rows": len(rows)}
        else:
            s = sum(vals)
            totals[f] = s if s > 0 else None
            cov[f] = {"status": "partial", "known_rows": len(vals), "total_rows": len(rows)}
            partial_fields.append(f"{labels[f]} ({len(vals)}/{len(rows)} dòng)")

    totals["vleague1_goals"] = sum(
        (r.get("goals") or 0) for r in rows if r.get("competition") == "V.League 1"
    )
    p["career_totals"] = totals
    p["career_coverage"] = cov

    # Rebuild clean missing_data_notes with zero external source names
    notes = []
    if not p.get("photo_url"):
        notes.append("Chưa có ảnh chân dung lưu trữ.")
    if not p.get("birth_date"):
        if p.get("birth_year"):
            notes.append(f"Chỉ ghi nhận năm sinh {p['birth_year']}, chưa rõ ngày/tháng sinh.")
        else:
            notes.append("Chưa có ngày sinh chi tiết.")
    if not p.get("position"):
        notes.append("Chưa có thông tin vị trí thi đấu cụ thể.")
    if not rows:
        notes.append("Giai đoạn trước kỷ nguyên số hóa V.League (1956–2007) chưa có biên bản thống kê trận đấu chi tiết theo mùa.")
    else:
        if p.get("appearances_note"):
            notes.append(f"Tổng số trận ra sân ghi nhận theo: {p['appearances_note']}; chưa có số liệu tách lẻ đầy đủ cho mọi mùa.")
        if missing_fields:
            notes.append("Chưa có dữ liệu đầy đủ cho: " + ", ".join(missing_fields) + ".")
        if partial_fields:
            notes.append("Chỉ có số liệu một phần cho: " + ", ".join(partial_fields) + " (tổng hiển thị là mức tối thiểu hoặc 'Chưa đủ').")
    p["missing_data_notes"] = notes


def update_era_and_years(p):
    rows = p.get("seasons_stats", [])
    if not rows:
        return
    yrs = sorted({r["season"] for r in rows})
    # Preserve historical 2002-2013 span if player already existed with earlier years (like 2005/2008)
    existing_yrs = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", p.get("years_at_club") or "")]
    all_yrs = sorted(set(yrs + existing_yrs))
    if all_yrs:
        if len(all_yrs) == 1:
            p["years_at_club"] = str(all_yrs[0])
        elif p["id"] in ("christian-nsi-amougou", "tran-dang-binh"):
            # Explicit non-contiguous stints
            if p["id"] == "christian-nsi-amougou":
                p["years_at_club"] = "2010, 2015"
            else:
                p["years_at_club"] = "2010, 2014"
        elif p["id"] == "eduardo-h-furrier":
            p["years_at_club"] = "2009, 2011"
        else:
            p["years_at_club"] = f"{all_yrs[0]} – {all_yrs[-1]}"

    has_pre_2014 = any(y <= 2013 for y in all_yrs)
    has_2014_plus = any(y >= 2014 for y in all_yrs)
    has_1956_1995 = "1956–1995" in (p.get("era") or "")
    parts = []
    if has_1956_1995:
        parts.append("1956–1995")
    if has_pre_2014:
        parts.append("2002–2013")
    if has_2014_plus:
        parts.append("2014–2021")
    if parts:
        p["era"] = " & ".join(parts)


def make_season_row(yr, comp, goals=None):
    return {
        "season": yr,
        "competition": comp,
        "appearances": None,
        "goals": goals,
        "assists": None,
        "yellow_cards": None,
        "red_cards": 0 if comp == "V.League 1" else None,
        "minutes_played": None,
    }


def main():
    players = json.load(PLAYERS_PATH.open(encoding="utf-8"))
    raw = json.load(RAW_PATH.open(encoding="utf-8"))

    by_id = {p["id"]: p for p in players}

    # Capture existing career_total_only values before modifying seasons
    preserved_cto = {}
    for p in players:
        cov = p.get("career_coverage", {})
        ct = p.get("career_totals", {})
        cto = {k: ct.get(k) for k, v in cov.items() if v.get("status") == "career_total_only"}
        if cto:
            preserved_cto[p["id"]] = cto

    # Build lookup from token key to existing id (handling colliding Nguyen Van Viet carefully)
    tok_to_id = {}
    for p in players:
        if p["id"] == "nguyen-van-viet-1985-1985":
            continue
        for part in re.split(r"[()]", p["full_name"]):
            if part.strip():
                tok_to_id[norm_token_key(part)] = p["id"]

    # Enrich existing verified details first
    if "hoang-van-ha" in by_id:
        p = by_id["hoang-van-ha"]
        p["birth_year"] = 1976
        if 23 not in p["shirt_numbers"]:
            p["shirt_numbers"] = sorted(set(p["shirt_numbers"] + [23]))
    if "bruno-baiano" in by_id:
        p = by_id["bruno-baiano"]
        p["full_name"] = "Alan Bruno (Bruno Baiano)"
        p["shirt_numbers"] = sorted(set(p["shirt_numbers"] + [10]))
        p["bio_note"] = "Tiền đạo người Brazil khoác áo số 10 của Than Quảng Ninh ở V.League 2014 (gặp chấn thương nặng tại vòng 6 gặp HAGL ngày 21/02/2014)."
    if "christian-nsi-amougou" in by_id:
        p = by_id["christian-nsi-amougou"]
        p["shirt_numbers"] = sorted(set(p["shirt_numbers"] + [21]))
        p["appearances_note"] = "Mùa 2010 ghi 13 bàn (đồng Vua phá lưới Hạng Nhất Quốc gia 2010); chưa đủ biên bản V.League 2015"
        # Replace/add 2010 V.League 2 row with 13 goals
        has_2010 = any(r["season"] == 2010 and r["competition"] == "V.League 2" for r in p["seasons_stats"])
        if not has_2010:
            p["seasons_stats"].append(make_season_row(2010, "V.League 2", goals=13))
    if "didier-celestin-belibi" in by_id:
        p = by_id["didier-celestin-belibi"]
        p["shirt_numbers"] = sorted(set(p["shirt_numbers"] + [10]))
        has_2009 = any(r["season"] == 2009 and r["competition"] == "V.League 2" for r in p["seasons_stats"])
        if not has_2009:
            p["seasons_stats"].append(make_season_row(2009, "V.League 2", goals=None))
    if "marcao" in by_id:
        p = by_id["marcao"]
        p["shirt_numbers"] = sorted(set(p["shirt_numbers"] + [44]))
        p["bio_note"] = "Trung vệ người Brazil (Marcus Vinícius Lima da Silva) gia nhập Than Quảng Ninh từ giữa mùa V.League 2017."
    if "hoang-tuan-anh" in by_id:
        # Remove empty 2016 Cúp QG? Keep existing; ensure all 2010-2020 seasons get added below
        pass

    # Aggregate roster appearances across VI (2010-2021) + EN (2013-2021)
    # Track new player candidates by id
    new_candidates = {}

    def resolve_pid(name):
        tk = norm_token_key(name)
        if tk in ALIAS_MAP:
            return ALIAS_MAP[tk]
        if tk in tok_to_id:
            return tok_to_id[tk]
        # Fallback: slug
        return slugify(name)

    for src_key in ("vi_rosters", "en_rosters"):
        for yr_str, snaps in sorted(raw[src_key].items()):
            yr = int(yr_str)
            comp = "V.League 2" if yr <= 2013 else "V.League 1"
            for snap in snaps:
                for item in snap["players"]:
                    nm = re.sub(r"\s*\(c\)\s*$", "", item["name"], flags=re.I).strip()
                    pid = resolve_pid(nm)
                    pos = POS_MAP.get((item.get("pos") or "").upper())
                    nat_raw = (item.get("nat") or "").strip().upper()
                    nat = NAT_MAP.get(nat_raw)
                    no_val = item.get("no", "").strip()
                    no_int = int(no_val) if no_val.isdigit() and 1 <= int(no_val) <= 99 else None

                    if pid in by_id:
                        p = by_id[pid]
                        if not p.get("position") and pos:
                            p["position"] = pos
                        if no_int and no_int not in p["shirt_numbers"]:
                            p["shirt_numbers"].append(no_int)
                            p["shirt_numbers"] = sorted(set(p["shirt_numbers"]))
                        # Ensure season row exists
                        has_row = any(r["season"] == yr and r["competition"] == comp for r in p["seasons_stats"])
                        if not has_row:
                            goals_val = None
                            if pid == "didier-celestin-belibi" and yr == 2013:
                                goals_val = 6
                            elif comp == "V.League 1":
                                goals_val = 0
                            p["seasons_stats"].append(make_season_row(yr, comp, goals=goals_val))
                        elif pid == "didier-celestin-belibi" and yr == 2013:
                            for r in p["seasons_stats"]:
                                if r["season"] == 2013 and r["competition"] == "V.League 2":
                                    r["goals"] = 6
                    else:
                        cand = new_candidates.setdefault(pid, {
                            "id": pid,
                            "names": [],
                            "years": set(),
                            "nos": set(),
                            "pos": pos,
                            "nat": nat,
                        })
                        cand["names"].append(nm)
                        cand["years"].add(yr)
                        if no_int:
                            cand["nos"].add(no_int)
                        if not cand["pos"] and pos:
                            cand["pos"] = pos
                        if not cand["nat"] and nat:
                            cand["nat"] = nat

    # Create new player records cleanly
    added_names = []
    for pid, cand in sorted(new_candidates.items()):
        spec = NEW_PLAYER_SPECS.get(pid, {})
        full_name = spec.get("full_name") or cand["names"][0]
        nat = spec.get("nationality") or cand["nat"] or "Việt Nam"
        is_foreign = spec.get("is_foreign") if "is_foreign" in spec else (nat != "Việt Nam")
        pos = spec.get("position") if "position" in spec else cand["pos"]
        nos = sorted(set(list(cand["nos"]) + spec.get("shirt_numbers", [])))
        all_yrs = sorted(set(list(cand["years"]) + spec.get("extra_seasons", [])))
        s_goals = spec.get("season_goals", {})

        seasons_stats = []
        for yr in all_yrs:
            comp = "V.League 2" if yr <= 2013 else "V.League 1"
            g_val = s_goals.get(yr, 0 if comp == "V.League 1" else None)
            seasons_stats.append(make_season_row(yr, comp, goals=g_val))

        bio_note = spec.get("bio_note")
        if not bio_note:
            if all(y <= 2013 for y in all_yrs):
                bio_note = f"Cầu thủ đăng ký trong đội hình Than Quảng Ninh tại giải Hạng Nhất Quốc gia ({all_yrs[0]}" + (f"–{all_yrs[-1]}" if len(all_yrs) > 1 else "") + ")."
            else:
                bio_note = f"Cầu thủ đăng ký trong đội hình CLB Than Quảng Ninh giai đoạn {all_yrs[0]}" + (f"–{all_yrs[-1]}" if len(all_yrs) > 1 else "") + "."

        new_p = {
            "id": pid,
            "full_name": full_name,
            "nationality": nat,
            "is_foreign": is_foreign,
            "birth_date": spec.get("birth_date"),
            "position": pos,
            "shirt_numbers": nos,
            "years_at_club": "",
            "photo_url": None,
            "bio_note": bio_note,
            "seasons_stats": seasons_stats,
            "career_totals": {},
            "source": {
                "verified": True,
                "source_name": "Wikipedia",
                "source_url": "https://vi.wikipedia.org/wiki/C%C3%A2u_l%E1%BA%A1c_b%E1%BB%99_b%C3%B3ng_%C4%91%C3%A1_Than_Qu%E1%BA%A3ng_Ninh",
            },
            "height_cm": None,
            "weight_kg": None,
            "appearances_note": None,
            "era": "",
            "birth_year": spec.get("birth_year"),
            "career_coverage": {},
            "missing_data_notes": [],
        }
        players.append(new_p)
        by_id[pid] = new_p
        added_names.append((pid, full_name, all_yrs, pos, nat))

    # Add confirmed 2010-2013 seasons for Nguyễn Mạnh Tuấn (`nguyen-manh-tuan`) if still empty
    if "nguyen-manh-tuan" in by_id and not by_id["nguyen-manh-tuan"]["seasons_stats"]:
        for yr in (2010, 2011, 2012, 2013):
            by_id["nguyen-manh-tuan"]["seasons_stats"].append(make_season_row(yr, "V.League 2", goals=None))

    # Recompute years, era, career_totals, career_coverage, and missing_data_notes for ALL players
    for p in players:
        update_era_and_years(p)
        recompute_totals_and_coverage(p, preserved_cto.get(p["id"]))

    # Sort players consistently: highest goals -> highest appearances -> name
    players.sort(key=lambda p: (
        -(p["career_totals"].get("goals") if p["career_totals"].get("goals") is not None else -1),
        -(p["career_totals"].get("appearances") if p["career_totals"].get("appearances") is not None else -1),
        p["full_name"],
    ))

    PLAYERS_PATH.write_text(json.dumps(players, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {PLAYERS_PATH}: total {len(players)} players (+{len(added_names)} newly added)")
    for pid, fn, yrs, pos, nat in sorted(added_names, key=lambda x: (min(x[2]), x[1])):
        print(f"  + {fn:30s} | {yrs} | pos={str(pos):4s} | {nat}")


if __name__ == "__main__":
    main()
