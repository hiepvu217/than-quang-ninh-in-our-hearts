import json
import re
import unicodedata
from pathlib import Path

PLAYERS_PATH = Path("src/data/players.json")
RAW_PATH = Path("scripts/raw_vff_2008_2009.json")

COMP_ORDER = {
    "V.League 1": 1,
    "Cúp Quốc gia": 2,
    "Siêu Cúp Quốc gia": 3,
    "AFC Cup": 4,
    "V.League 2": 5,
}

# Verified 2008 & 2009 updates for EXISTING players in players.json
# Goals in V.League 2 2008 (34/34 team goals accounted for) and V.League 2 2009 (34/34 team goals accounted for)
EXISTING_UPDATES = {
    "hoang-vu-samson": {
        "shirt_numbers": [19],
        # Keep verified 2008 V.League 2 row (22 apps / 15 goals) untouched!
        "rows": [],
    },
    "vu-minh-tuan": {
        "shirt_numbers": [6],
        # Keep verified 2009 V.League 2 (10/3) and 2009 Cúp Quốc gia (1/0) untouched!
        "rows": [],
    },
    "nguyen-hai-huy": {
        "shirt_numbers": [14],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
    },
    "bui-van-hieu": {
        "shirt_numbers": [8],
        "rows": [(2008, "V.League 2", 2), (2009, "V.League 2", 1)],
    },
    "le-dinh-tai": {
        "shirt_numbers": [20],
        "rows": [(2008, "V.League 2", 3), (2009, "V.League 2", 1)],
    },
    "nguyen-manh-tuan-anh": {
        "shirt_numbers": [24],
        "rows": [(2008, "V.League 2", 3), (2009, "V.League 2", 2)],
        "bio_note": "Tiền vệ gắn bó lâu năm với Than Quảng Ninh giai đoạn 2008–2015 (không may gặp chấn thương nặng tại vòng 21 V.League 2014 trên SVĐ Cẩm Phả).",
    },
    "do-trong-hoa": {
        "shirt_numbers": [28],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
        "bio_note": "Hậu vệ mang áo số 28 thi đấu cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia giai đoạn 2008–2012.",
    },
    "hoang-van-thanh": {
        "shirt_numbers": [29],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 3)],
        "bio_note": "Tiền vệ mang áo số 29 gắn bó với Than Quảng Ninh từ giải Hạng Nhất Quốc gia (2008–2013) đến mùa V.League 1 đầu tiên (2014).",
    },
    "nguyen-xuan-quyet": {
        "shirt_numbers": [18],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 1)],
    },
    "nguyen-huy-cuong": {
        "shirt_numbers": [19],
        "rows": [(2009, "V.League 2", 0)],
    },
    "nguyen-van-viet": {
        # 1989-born local defender (#11 in Hạng Nhất -> #28 in V.League 1); NOT nguyen-van-viet-1985-1985
        "shirt_numbers": [11],
        "rows": [(2009, "V.League 2", 0)],
    },
    "ngo-viet-anh": {
        # Played for XM Vinakansai Ninh Bình in 2008, joined TQN in 2009 (#30)
        "shirt_numbers": [30],
        "rows": [(2009, "V.League 2", 0)],
    },
    "nguyen-huynh-diep": {
        "shirt_numbers": [7],
        "rows": [(2009, "V.League 2", 0)],
        "bio_note": "Trung vệ mang áo số 7 thi đấu cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia giai đoạn 2009–2010.",
    },
    "nguyen-trong-giap": {
        "shirt_numbers": [17],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
    },
    "bui-van-vu": {
        "shirt_numbers": [23],
        "rows": [(2008, "V.League 2", 0)],
        "bio_note": "Cầu thủ mang áo số 23 khoác áo Than Quảng Ninh tại giải Hạng Nhất Quốc gia (2008–2010).",
    },
    "ngo-minh-manh": {
        "shirt_numbers": [26],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
        "bio_note": "Cầu thủ mang áo số 26 khoác áo Than Quảng Ninh tại giải Hạng Nhất Quốc gia giai đoạn 2008–2010.",
    },
    "tran-tuan-linh": {
        "shirt_numbers": [2],
        "rows": [(2009, "V.League 2", 0)],
        "bio_note": "Thủ môn mang áo số 2 của Than Quảng Ninh tại giải Hạng Nhất Quốc gia giai đoạn 2009–2011.",
    },
    "tran-dang-binh": {
        "shirt_numbers": [25],
        "rows": [(2009, "V.League 2", 0)],
    },
    "nguyen-xuan-quyen": {
        "shirt_numbers": [3],
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
    },
    "didier-celestin-belibi": {
        "shirt_numbers": [10],
        "rows": [(2009, "V.League 2", 0)],
    },
}

# Verified NEW 2008 & 2009 players (zero duplicates with existing 156 players)
NEW_PLAYERS_2008_2009 = [
    {
        "id": "rosas-f-daniel",
        "full_name": "Rojas Fernando Daniel (Rosas F. Daniel)",
        "nationality": "Argentina",
        "is_foreign": True,
        "position": "FW",
        "shirt_numbers": [10],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Ngoại binh người Argentina mang áo số 10 thi đấu cho Than Quảng Ninh mùa giải Hạng Nhất Quốc gia 2008 (ghi 3 bàn, gồm cú hat-trick trong chiến thắng 6–3 trước Quân khu 4).",
        "rows": [(2008, "V.League 2", 3)],
        "source_url": "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "ederson-luiz-lopes",
        "full_name": "Ederson Luiz Lopes",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": None,
        "shirt_numbers": [21],
        "years_at_club": "2009",
        "birth_year": None,
        "bio_note": "Ngoại binh người Brazil mang áo số 21 khoác áo Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2009, ghi 4 bàn thắng.",
        "rows": [(2009, "V.League 2", 4)],
        "source_url": "https://vff.org.vn/tong-hop-so-lieu-chuyen-mon-giai-hnqg-cup-sino-2009/",
    },
    {
        "id": "leonardo-a-dacosta",
        "full_name": "Leonardo A. Dacosta",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": None,
        "shirt_numbers": [35],
        "years_at_club": "2009",
        "birth_year": None,
        "bio_note": "Ngoại binh người Brazil mang áo số 35 thi đấu cho Than Quảng Ninh ở giải Hạng Nhất Quốc gia 2009 (ghi 1 bàn ở vòng 26).",
        "rows": [(2009, "V.League 2", 1)],
        "source_url": "https://vff.org.vn/tong-hop-so-lieu-chuyen-mon-giai-hnqg-cup-sino-2009/",
    },
    {
        "id": "leonardo-c-francisco",
        "full_name": "Leonardo C. Francisco",
        "nationality": "Brazil",
        "is_foreign": True,
        "position": None,
        "shirt_numbers": [7],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Ngoại binh người Brazil mang áo số 7 thi đấu trong đội hình Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/vong-5-giai-hnqg-anpha-petrol-2008-hancofood-can-tho-mat-ngoi-dau/",
    },
    {
        "id": "dinh-duc-nam",
        "full_name": "Đinh Đức Nam",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "FW",
        "shirt_numbers": [27],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Tiền đạo mang áo số 27 của Than Quảng Ninh mùa giải Hạng Nhất Quốc gia 2008, ghi 3 bàn tại giải và 2 bàn tại Cúp Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 3)],
        "source_url": "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "nguyen-thanh-sang",
        "full_name": "Nguyễn Thanh Sang",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "FW",
        "shirt_numbers": [9],
        "years_at_club": "2008 – 2009",
        "birth_year": None,
        "bio_note": "Tiền đạo mang áo số 9 thi đấu nổi bật trên hàng công Than Quảng Ninh hai mùa giải Hạng Nhất Quốc gia 2008–2009 (ghi 2 bàn mỗi mùa tại giải).",
        "rows": [(2008, "V.League 2", 2), (2009, "V.League 2", 2)],
        "source_url": "https://vff.org.vn/tong-hop-so-lieu-chuyen-mon-giai-hnqg-cup-sino-2009/",
    },
    {
        "id": "nguyen-canh-nam",
        "full_name": "Nguyễn Cảnh Nam",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [2],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 2 của Than Quảng Ninh tại mùa giải 2008 (ghi 2 bàn ở Hạng Nhất Quốc gia và lập công tại Cúp Quốc gia 2008).",
        "rows": [(2008, "V.League 2", 2)],
        "source_url": "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "hoang-phu-thanh",
        "full_name": "Hoàng Phú Thành",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [11],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 11 (thường gọi là Phú Thành) thi đấu và ghi bàn cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 1)],
        "source_url": "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "nguyen-anh-tuan-senior",
        "full_name": "Nguyễn Anh Tuấn",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [5],
        "years_at_club": "2008 – 2009",
        "birth_year": None,
        "bio_note": "Cầu thủ kỳ cựu mang áo số 5 thi đấu trong đội hình Than Quảng Ninh tại giải Hạng Nhất Quốc gia giai đoạn 2008–2009.",
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-thuc-vong-7-giai-hnqg-anpha-petrol-2008-xm-vinakansai-nb-vung-ngoi-dau/",
    },
    {
        "id": "nguyen-duc-thang-tqn",
        "full_name": "Nguyễn Đức Thắng",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [10, 30],
        "years_at_club": "2008 – 2009",
        "birth_year": None,
        "bio_note": "Cầu thủ thi đấu cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2008 (số 30) và 2009 (số 10).",
        "rows": [(2008, "V.League 2", 0), (2009, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-vong-1-giai-hnqg-cup-sino-2009/",
    },
    {
        "id": "nguyen-xuan-nam",
        "full_name": "Nguyễn Xuân Nam",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [3],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 3 trong đội hình Than Quảng Ninh tham dự giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-tran-dau-som-vong-3-giai-hnqg-anpha-petrol-2008-3-diem-dau-tay-cho-tt-ha-noi/",
    },
    {
        "id": "le-quang-long",
        "full_name": "Lê Quang Long",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
        "shirt_numbers": [21],
        "years_at_club": "2006 – 2008",
        "birth_year": 1980,
        "bio_note": "Hậu vệ mang áo số 21 thi đấu cho Than Quảng Ninh giai đoạn 2006–2008 tại giải Hạng Nhất Quốc gia.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-vong-23-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "nguyen-duy-dong",
        "full_name": "Nguyễn Duy Đông",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "DF",
        "shirt_numbers": [6],
        "years_at_club": "2007 – 2008",
        "birth_year": None,
        "bio_note": "Hậu vệ trái mang áo số 6 từng khoác áo Than Quảng Ninh ở mùa giải Hạng Nhất Quốc gia 2007–2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/vong-1-giai-hang-nhat-qg-cup-anpha-petrol-2008-xm-v-ninh-binh-thang-lon/",
    },
    {
        "id": "phan-the-hieu",
        "full_name": "Phan Thế Hiếu",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
        "shirt_numbers": [14],
        "years_at_club": "2007 – 2008",
        "birth_year": 1974,
        "bio_note": "Tiền vệ kỳ cựu mang áo số 14 chuyển đến Than Quảng Ninh giai đoạn 2007 và đầu mùa giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/vong-1-giai-hang-nhat-qg-cup-anpha-petrol-2008-xm-v-ninh-binh-thang-lon/",
    },
    {
        "id": "le-khac-thanh",
        "full_name": "Lê Khắc Thanh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [22],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 22 trong đội hình Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/vong-5-giai-hnqg-anpha-petrol-2008-hancofood-can-tho-mat-ngoi-dau/",
    },
    {
        "id": "van-phuong",
        "full_name": "Văn Phương",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [16],
        "years_at_club": "2008",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 16 thi đấu cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2008.",
        "rows": [(2008, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-vong-20-giai-hnqg-anpha-petrol-2008/",
    },
    {
        "id": "hoang-ngoc-linh",
        "full_name": "Hoàng Ngọc Linh",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "FW",
        "shirt_numbers": [22],
        "years_at_club": "2009",
        "birth_year": None,
        "bio_note": "Tiền đạo mang áo số 22 thi đấu cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2009.",
        "rows": [(2009, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-vong-4-giai-hnqg-cup-sino-2009-chien-thang-dau-tay-cho-hp-hn-va-sai-gon-united/",
    },
    {
        "id": "pham-manh-dung",
        "full_name": "Phạm Mạnh Dũng",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": None,
        "shirt_numbers": [14],
        "years_at_club": "2009",
        "birth_year": None,
        "bio_note": "Cầu thủ mang áo số 14 ra sân cho Than Quảng Ninh tại giải Hạng Nhất Quốc gia 2009.",
        "rows": [(2009, "V.League 2", 0)],
        "source_url": "https://vff.org.vn/ket-qua-vong-2-giai-hnqg-cup-sino-2009/",
    },
    {
        "id": "la-manh-tuong",
        "full_name": "Lã Mạnh Tường",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "position": "MF",
        "shirt_numbers": [12],
        "years_at_club": "2009",
        "birth_year": None,
        "bio_note": "Tiền vệ mang áo số 12 khoác áo Than Quảng Ninh tại Cúp Quốc gia đầu mùa giải 2009.",
        "rows": [(2009, "Cúp Quốc gia", None)],
        "source_url": "https://vff.org.vn/ket-qua-vong-1-16-cup-quoc-gia-the-vissai-cement-cup-2009/",
    },
]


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
            notes.append("Chỉ có số liệu một phần cho: " + ", ".join(partial_fields) + " (tổng hiển thị là mức tối thiểu hoặc '—').")
    p["missing_data_notes"] = notes


def update_era_and_years(p):
    rows = p.get("seasons_stats", [])
    if not rows:
        return
    yrs = sorted({r["season"] for r in rows})
    existing_yrs = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", p.get("years_at_club") or "")]
    all_yrs = sorted(set(yrs + existing_yrs))
    if all_yrs:
        if len(all_yrs) == 1:
            p["years_at_club"] = str(all_yrs[0])
        elif p["id"] == "christian-nsi-amougou":
            p["years_at_club"] = "2010, 2015"
        elif p["id"] == "tran-dang-binh":
            p["years_at_club"] = "2009 – 2010, 2014"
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


def upsert_row(p, yr, comp, goals_val):
    for r in p["seasons_stats"]:
        if r["season"] == yr and r["competition"] == comp:
            if r.get("goals") is None and goals_val is not None:
                r["goals"] = goals_val
            return
    p["seasons_stats"].append(make_season_row(yr, comp, goals=goals_val))


def main():
    players = json.load(PLAYERS_PATH.open(encoding="utf-8"))
    by_id = {p["id"]: p for p in players}

    # Capture existing career_total_only values before updating seasons_stats
    preserved_cto = {}
    for p in players:
        cov = p.get("career_coverage", {})
        ct = p.get("career_totals", {})
        cto = {k: ct.get(k) for k, v in cov.items() if v.get("status") == "career_total_only"}
        if cto:
            preserved_cto[p["id"]] = cto

    # Also clean any legacy "Chưa đủ" inside existing appearances_note
    for p in players:
        an = p.get("appearances_note")
        if an and "chưa đủ" in an.lower():
            p["appearances_note"] = re.sub(r";?\s*chưa đủ.*$", "", an, flags=re.I).strip()

    # 1. Apply verified 2008 & 2009 updates to existing players
    updated_ids = []
    for pid, spec in EXISTING_UPDATES.items():
        if pid not in by_id:
            raise KeyError(f"Missing expected existing player: {pid}")
        p = by_id[pid]
        if spec.get("shirt_numbers"):
            p["shirt_numbers"] = sorted(set((p.get("shirt_numbers") or []) + spec["shirt_numbers"]))
        if "bio_note" in spec:
            p["bio_note"] = spec["bio_note"]
        for yr, comp, gval in spec.get("rows", []):
            upsert_row(p, yr, comp, gval)
        updated_ids.append(pid)

    # 2. Add new verified 2008 & 2009 players
    added_names = []
    for spec in NEW_PLAYERS_2008_2009:
        pid = spec["id"]
        if pid in by_id:
            raise KeyError(f"Duplicate new player ID: {pid}")
        seasons_stats = [make_season_row(yr, comp, gval) for yr, comp, gval in spec["rows"]]
        new_p = {
            "id": pid,
            "full_name": spec["full_name"],
            "nationality": spec["nationality"],
            "is_foreign": spec["is_foreign"],
            "birth_date": None,
            "position": spec["position"],
            "shirt_numbers": sorted(spec["shirt_numbers"]),
            "years_at_club": spec["years_at_club"],
            "photo_url": None,
            "bio_note": spec["bio_note"],
            "seasons_stats": seasons_stats,
            "career_totals": {},
            "source": {
                "verified": True,
                "source_name": "VFF",
                "source_url": spec["source_url"],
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
        added_names.append(spec["full_name"])

    # 3. Recompute era, years_at_club, career_totals, coverage, missing_data_notes
    for p in players:
        update_era_and_years(p)
        recompute_totals_and_coverage(p, preserved_cto.get(p["id"]))

    # 4. Sort consistently: goals desc -> appearances desc -> full_name asc
    players.sort(key=lambda p: (
        -(p["career_totals"].get("goals") if p["career_totals"].get("goals") is not None else -1),
        -(p["career_totals"].get("appearances") if p["career_totals"].get("appearances") is not None else -1),
        p["full_name"],
    ))

    PLAYERS_PATH.write_text(json.dumps(players, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Updated {PLAYERS_PATH}: total {len(players)} players (+{len(added_names)} new, {len(updated_ids)} existing verified)")
    for yr in range(2008, 2022):
        cnt = sum(1 for p in players if any(r["season"] == yr for r in p["seasons_stats"]))
        print(f"  Season {yr}: {cnt} players")

    g08 = sum((r["goals"] or 0) for p in players for r in p["seasons_stats"] if r["season"] == 2008 and r["competition"] == "V.League 2")
    g09 = sum((r["goals"] or 0) for p in players for r in p["seasons_stats"] if r["season"] == 2009 and r["competition"] == "V.League 2")
    print(f"Verified V.League 2 goals totals: 2008={g08}/34 | 2009={g09}/34")


if __name__ == "__main__":
    main()
