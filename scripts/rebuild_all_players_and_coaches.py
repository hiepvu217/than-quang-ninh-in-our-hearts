import glob
import json
import os
import re
import unicodedata
from collections import defaultdict

PLAYERS_PATH = os.path.join("src", "data", "players.json")
COACHES_PATH = os.path.join("src", "data", "coaches.json")
SEASONS_DIR = os.path.join("src", "data", "seasons")
COMPS_DIR = os.path.join("src", "data", "competitions")

HOANG_THO_PHOTO = "https://pvf.com.vn/wp-content/uploads/2024/11/hoang-tho-300x400.png"
QUANG_HAI_1985_PHOTO = "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b2/Nguyen_Quang_Hai%2C_V-League_2009.jpg/500px-Nguyen_Quang_Hai%2C_V-League_2009.jpg?utm_source=en.wikipedia.org&utm_campaign=api&utm_content=thumbnail"

STAT_FIELDS = ["appearances", "goals", "assists", "yellow_cards", "red_cards", "minutes_played"]

# Verified historical players (1956-2013) from Báo Quảng Ninh, VFF, PVF, Wikipedia
HISTORICAL_PLAYERS = [
    # 1956–1969: Đội bóng đá Thanh niên / Công nhân Hồng Quảng -> Than Quảng Ninh
    {
        "id": "tran-chinh",
        "full_name": "Trần Chính",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": "FW",
        "era": "1956–1995",
        "years_at_club": "1956 – thập niên 1960",
        "bio_note": "Tiền phong kỳ cựu quê Hồng Gai của Đội bóng đá Công nhân Hồng Quảng; nổi tiếng với khả năng chơi đầu và là cầu thủ đầu tiên của vùng Mỏ được gọi vào Đội tuyển Thanh niên Việt Nam (1958).",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "bui-mam",
        "full_name": "Bùi Mấm",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "1956 – thập niên 1960",
        "bio_note": "Danh thủ thế hệ tiên phong đặt nền móng cho Đội bóng đá Công nhân Hồng Quảng (thành lập 24/04/1956).",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "tran-duy-long",
        "full_name": "Trần Duy Long",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1950 – 1960",
        "bio_note": "Cựu cầu thủ thế hệ đầu của bóng đá Công nhân Hồng Quảng, sau này trở thành chuyên gia và huấn luyện viên bóng đá danh tiếng của Việt Nam.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "nguyen-manh-uong",
        "full_name": "Nguyễn Mạnh Uông",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1950 – 1960",
        "bio_note": "Cựu cầu thủ thế hệ đầu của Đội bóng đá Công nhân Hồng Quảng giai đoạn vô địch hạng C (1956), hạng B (1959) và hạng A miền Bắc (1961–1962).",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    # 1970–1995: Thời kỳ Giải A1 miền Bắc & Toàn quốc, lớp Than trẻ
    {
        "id": "nguyen-dinh-hung-a",
        "full_name": "Nguyễn Đình Hùng A",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "birth_year": 1948,
        "position": "FW",
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Sinh năm 1948, mệnh danh 'Cơn lốc biển', một trong cặp 'song Hùng' lừng danh trên hàng công Than Quảng Ninh thập niên 1970–1980 (góp công trong chiến thắng 2–0 trước Thể Công năm 1981).",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "nguyen-dinh-hung-b",
        "full_name": "Nguyễn Đình Hùng B",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "birth_year": 1949,
        "position": "FW",
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Sinh 1949 – mất 2016; cùng Nguyễn Đình Hùng A tạo thành cặp 'song Hùng' nổi tiếng của bóng đá Than Quảng Ninh thời kỳ giải hạng A1 toàn quốc.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "bui-huu-uy",
        "full_name": "Bùi Hữu Uy",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Còn gọi là Bùi Uy — danh thủ kỳ cựu thế hệ công nhân mỏ khoác áo Than Quảng Ninh thời kỳ giải hạng A1 miền Bắc và toàn quốc.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "vu-ba-tong",
        "full_name": "Vũ Bá Tòng",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ kỳ cựu của Đội bóng đá Than Quảng Ninh giai đoạn Á quân miền Bắc 1970 và giải hạng A1 toàn quốc.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "truong-cong-lich",
        "full_name": "Trương Công Lịch",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu danh thủ vùng Mỏ khoác áo Than Quảng Ninh thời kỳ thập niên 1970–1980.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "bui-truong",
        "full_name": "Bùi Trường",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ thế hệ vàng thập niên 1970–1980 của CLB Than Quảng Ninh.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "pham-van-thong",
        "full_name": "Phạm Văn Thông",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ công nhân mỏ gắn bó với Than Quảng Ninh ở thời kỳ giải A1 toàn quốc.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "dinh-cao-nghia-player",
        "full_name": "Đinh Cao Nghĩa",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "birth_year": 1959,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1990 (Cầu thủ)",
        "bio_note": "Sinh năm 1959; trưởng thành từ lớp 'Than trẻ' Quảng Ninh, thi đấu cho đội bóng quê hương trước khi trở thành HLV trưởng lịch sử (2005–2015).",
        "source_name": "Báo Quảng Ninh & VFF",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "bui-trong-chuyen",
        "full_name": "Bùi Trọng Chuyên",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cầu thủ thuộc thế hệ 'Than trẻ' tiếp nối truyền thống bóng đá vùng Mỏ từ thập niên 1970–1980.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "tu-viet-ha",
        "full_name": "Từ Viết Hà",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ thế hệ 'Than trẻ' Quảng Ninh.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "vu-van-kha",
        "full_name": "Vũ Văn Khả",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ thế hệ 'Than trẻ' Quảng Ninh.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "tran-dinh-ai",
        "full_name": "Trần Đình Ái",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ thế hệ 'Than trẻ' Quảng Ninh.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "nguyen-van-lai",
        "full_name": "Nguyễn Văn Lai",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "1956–1995",
        "years_at_club": "Thập niên 1970 – 1980",
        "bio_note": "Cựu cầu thủ thế hệ 'Than trẻ' Quảng Ninh.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
    # 2002–2013: Thời kỳ Hạng Ba -> Hạng Nhì -> V.League 2 (Hạng Nhất)
    {
        "id": "hoang-tho-player",
        "full_name": "Hoàng Thọ",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": "1977-07-24",
        "position": "MF",
        "era": "2002–2013",
        "years_at_club": "2002 – 2004 (Cầu thủ)",
        "photo_url": HOANG_THO_PHOTO,
        "bio_note": "Sinh ngày 24/07/1977 tại Yên Bái; thi đấu vị trí tiền vệ cho Than Quảng Ninh giai đoạn 2002–2004 trước khi chuyển sang công tác huấn luyện từ năm 2006 (Trợ lý, HLV tạm quyền 2015, HLV trưởng 2021).",
        "source_name": "PVF.com.vn",
        "source_url": "https://pvf.com.vn/huan-luyen-vien-hoang-tho/",
    },
    {
        "id": "nguyen-manh-tuan",
        "full_name": "Nguyễn Mạnh Tuấn",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": "FW",
        "era": "2002–2013",
        "years_at_club": "2010 – 2013",
        "bio_note": "Tiền đạo trụ cột của Than Quảng Ninh tại giải Hạng Nhất Quốc gia (V.League 2) giai đoạn 2010–2013.",
        "source_name": "Báo Quảng Ninh & Wikipedia",
        "source_url": "https://baoquangninh.vn/",
    },
    {
        "id": "nguyen-xuan-quyen",
        "full_name": "Nguyễn Xuân Quyền",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": None,
        "era": "2002–2013",
        "years_at_club": "2008 – 2011",
        "bio_note": "Cầu thủ gắn bó với Than Quảng Ninh trong giai đoạn thi đấu tại giải Hạng Nhất Quốc gia.",
        "source_name": "VFF.org.vn",
        "source_url": "https://vff.org.vn/",
    },
    {
        "id": "nguyen-xuan-quyet",
        "full_name": "Nguyễn Xuân Quyết",
        "nationality": "Việt Nam",
        "is_foreign": False,
        "birth_date": None,
        "position": "MF",
        "era": "2002–2013",
        "years_at_club": "2013 – 2014",
        "bio_note": "Tiền vệ kỳ cựu (biệt danh Quyết 'ma'), góp mặt trong giai đoạn thăng hạng 2013 và mùa đầu V.League 1 năm 2014.",
        "source_name": "Báo Quảng Ninh",
        "source_url": "https://baoquangninh.vn/",
    },
]

# Verified career span updates for existing players who also played in V.League 2 (pre-2014)
PRE_2014_SPANS = {
    "nguyen-hai-huy": ("2008 – 2021", "2002–2013 & 2014–2021"),
    "huynh-tuan-linh": ("2010 – 2020", "2002–2013 & 2014–2021"),
    "vu-minh-tuan": ("2009 – 2017", "2002–2013 & 2014–2021"),
    "bui-van-hieu": ("2009 – 2010, 2014 – 2018", "2002–2013 & 2014–2021"),
    "nguyen-huy-cuong": ("2007 – 2010, 2014 – 2018", "2002–2013 & 2014–2021"),
    "nguyen-tien-duy": ("2011 – 2021", "2002–2013 & 2014–2021"),
    "didier-celestin-belibi": ("2011 – 2014", "2002–2013 & 2014–2021"),
    "hoang-vu-samson": ("2007 – 2008", "2002–2013"),
    "christian-nsi-amougou": ("2010, 2015", "2002–2013 & 2014–2021"),
    "leonel-felice": ("2013 – 2014", "2002–2013 & 2014–2021"),
}

# Verified multi-season historical appearances from Wikipedia EN (for players without full year-by-year breakdowns)
WIKI_CAREER_APPS = {
    "nguyen-hai-huy": (258, "Toàn sự nghiệp tại CLB 2008–2021 (Wikipedia)"),
    "nghiem-xuan-tu": (150, "Toàn sự nghiệp tại CLB 2015–2021 (Wikipedia)"),
    "duong-van-khoa": (113, "Toàn sự nghiệp tại CLB 2015–2021 (Wikipedia)"),
    "nguyen-xuan-hung": (108, "Toàn sự nghiệp tại CLB 2014–2020 (Wikipedia)"),
    "pham-nguyen-sa": (78, "Toàn sự nghiệp tại CLB 2017–2021 (Wikipedia)"),
    "dao-nhat-minh": (75, "Toàn sự nghiệp tại CLB 2014–2020 (Wikipedia)"),
    "nguyen-huy-cuong": (62, "Toàn sự nghiệp tại CLB 2014–2018 (Wikipedia)"),
    "giang-tran-quach-tan": (60, "Toàn sự nghiệp tại CLB 2017–2020 (Wikipedia)"),
    "bui-van-hieu": (48, "Giai đoạn V.League 1 2015–2018 (Wikipedia)"),
    "nguyen-van-viet": (45, "Giai đoạn 2018–2020 (Wikipedia)"),
    "pham-trung-hieu": (44, "Giai đoạn 2018–2021 (Wikipedia)"),
    "nguyen-thanh-hien": (43, "Giai đoạn 2016–2021 (Wikipedia)"),
    "le-bat-hieu": (38, "Giai đoạn 2014–2016 (Wikipedia)"),
    "nguyen-quang-hai": (25, "Giai đoạn 2015–2016 (Wikipedia)"),
    "bui-tien-dung": (14, "Giai đoạn 2016–2017 (Wikipedia)"),
    "ngo-uc-thang": (14, "Giai đoạn 2016–2018 (Wikipedia)"),
    "le-sy-minh": (6, "Giai đoạn 2018–2019 (Wikipedia)"),
}


def compute_honest_totals_and_coverage(pl):
    rows = pl.get("seasons_stats") or []
    total_rows = len(rows)
    coverage = {}
    totals = {}

    uniq_years = sorted({r["season"] for r in rows})
    totals["seasons_count"] = len(uniq_years) if uniq_years else None

    for field in STAT_FIELDS:
        vals = [r[field] for r in rows if r.get(field) is not None]
        known = len(vals)
        if total_rows == 0 or known == 0:
            totals[field] = None
            coverage[field] = {"status": "missing", "known_rows": 0, "total_rows": total_rows}
        elif known == total_rows:
            totals[field] = sum(vals)
            coverage[field] = {"status": "complete", "known_rows": known, "total_rows": total_rows}
        else:
            s = sum(vals)
            # CRITICAL: Never output a false-zero total when only a subset of rows has data!
            totals[field] = s if s > 0 else None
            coverage[field] = {"status": "partial", "known_rows": known, "total_rows": total_rows}

    # Check Wikipedia career total override for appearances (when individual pre-2019 rows are missing)
    pid = pl["id"]
    if pid in WIKI_CAREER_APPS and coverage["appearances"]["status"] != "complete":
        w_apps, w_note = WIKI_CAREER_APPS[pid]
        totals["appearances"] = w_apps
        coverage["appearances"]["status"] = "career_total_only"
        pl["appearances_note"] = w_note

    # Also keep V.League 1 goals count for display clarity
    vl1_goals = [r["goals"] for r in rows if r["competition"] == "V.League 1" and r.get("goals") is not None]
    totals["vleague1_goals"] = sum(vl1_goals) if vl1_goals else None

    # Special case: Christian Nsi Amougou (2010 Hạng Nhất 13 apps, 3 goals; 2015 V.League 1 unknown apps, 0 goals)
    if pid == "christian-nsi-amougou":
        totals["appearances"] = 13
        coverage["appearances"] = {"status": "career_total_only", "known_rows": 0, "total_rows": total_rows}
        totals["goals"] = 3
        coverage["goals"] = {"status": "partial", "known_rows": 1, "total_rows": total_rows}
        pl["appearances_note"] = "13 trận / 3 bàn tại Hạng Nhất 2010 (Wikipedia); chưa có số trận V.League 2015."

    return totals, coverage


def build_missing_notes(pl):
    notes = []
    if not pl.get("photo_url"):
        notes.append("Chưa tìm thấy ảnh chân dung xác thực đúng người trên VPF.vn, Transfermarkt hoặc Wikipedia.")
    if not pl.get("birth_date"):
        if pl.get("birth_year"):
            notes.append(f"Chỉ xác thực được năm sinh ({pl['birth_year']}), chưa rõ ngày/tháng sinh.")
        else:
            notes.append("Chưa có ngày sinh từ nguồn chính thống.")
    if not pl.get("position"):
        notes.append("Chưa có thông tin vị trí thi đấu cụ thể từ nguồn chính thống.")

    rows = pl.get("seasons_stats") or []
    if not rows:
        notes.append("Giai đoạn trước kỷ nguyên số hóa V.League (1956–2013) chưa có biên bản thống kê trận đấu chi tiết theo mùa.")
    else:
        cov = pl.get("career_coverage", {})
        field_labels = {
            "appearances": "số trận ra sân",
            "goals": "bàn thắng",
            "assists": "kiến tạo",
            "yellow_cards": "thẻ vàng",
            "red_cards": "thẻ đỏ",
            "minutes_played": "phút thi đấu",
        }
        missing_fields = []
        partial_fields = []
        for f, lbl in field_labels.items():
            st = cov.get(f, {}).get("status")
            kn = cov.get(f, {}).get("known_rows", 0)
            tot = cov.get(f, {}).get("total_rows", 0)
            if st == "missing":
                missing_fields.append(lbl)
            elif st == "partial":
                partial_fields.append(f"{lbl} ({kn}/{tot} dòng)")
        if missing_fields:
            notes.append(f"Chưa có dữ liệu nguồn cho: {', '.join(missing_fields)}.")
        if partial_fields:
            notes.append(f"Số liệu chỉ có ở một phần các mùa (hiển thị dấu + hoặc Chưa đủ): {', '.join(partial_fields)}.")
        if cov.get("appearances", {}).get("status") == "career_total_only" and pl.get("appearances_note"):
            notes.append(f"Tổng số trận ra sân lấy theo: {pl['appearances_note']}; chưa có số liệu tách lẻ cho từng mùa 2014–2018.")

    return notes


def rebuild_players():
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    by_id = {p["id"]: p for p in players}

    # 1. Merge duplicate tran-trung-hieu into geoffrey-kizito
    if "geoffrey-kizito" in by_id and "tran-trung-hieu" in by_id:
        gk = by_id["geoffrey-kizito"]
        tth = by_id["tran-trung-hieu"]
        gk["full_name"] = "Geoffrey Kizito (Trần Trung Hiếu)"
        gk["nationality"] = "Uganda / Việt Nam"
        gk["photo_url"] = tth.get("photo_url") or gk.get("photo_url")
        gk["height_cm"] = tth.get("height_cm") or gk.get("height_cm")
        gk["weight_kg"] = tth.get("weight_kg") or gk.get("weight_kg")
        gk["shirt_numbers"] = sorted(set((gk.get("shirt_numbers") or []) + (tth.get("shirt_numbers") or [])))
        gk["bio_note"] = "Tiền vệ trung tâm nhập tịch (tên tiếng Việt: Trần Trung Hiếu, số áo #39), gắn bó nhiều mùa cùng Than Quảng Ninh (2015–2016, 2020–2021)."
        gk["source"]["source_name"] = "VPF.vn, Transfermarkt & Flashscore.vn"
        players = [p for p in players if p["id"] != "tran-trung-hieu"]
        by_id = {p["id"]: p for p in players}
        print("[FIX] Merged duplicate tran-trung-hieu into geoffrey-kizito")

    # 2. Fix wrong-person photos & unverified DOBs/positions
    if "nguyen-quang-hai" in by_id:
        by_id["nguyen-quang-hai"]["photo_url"] = QUANG_HAI_1985_PHOTO
        print("[FIX] Replaced wrong CAHN 1997 Quang Hải photo with 2009 V-League Wikipedia photo for Quang Hải (1985)")

    for bad_photo_pid in ("hoang-van-ha", "nguyen-van-viet-1985-1985", "nguyen-hong-phong"):
        if bad_photo_pid in by_id:
            by_id[bad_photo_pid]["photo_url"] = None
            print(f"[FIX] Cleared wrong-person photo for {bad_photo_pid}")

    # Align VPF-verified DOBs for Nguyễn Văn Hậu (1989-03-27) & Hoàng Tuấn Anh (1990-08-23)
    if "nguyen-van-hau" in by_id:
        by_id["nguyen-van-hau"]["birth_date"] = "1989-03-27"
    if "hoang-tuan-anh" in by_id:
        by_id["hoang-tuan-anh"]["birth_date"] = "1990-08-23"

    # Remove unverified guessed positions/DOBs for Flashscore-only players
    for fs_pid in ("bui-trong-nghia", "nguyen-xuan-ngoc", "hoang-van-ha"):
        if fs_pid in by_id:
            by_id[fs_pid]["position"] = None
            by_id[fs_pid]["birth_date"] = None
            by_id[fs_pid]["bio_note"] = "Cầu thủ CLB Than Quảng Ninh được ghi nhận ghi bàn tại V.League 1 trên Flashscore.vn (chưa có hồ sơ đăng ký chi tiết trên VPF/Transfermarkt)."

    # Fix Hoàng Vũ Samson's V.League 2 2008 row (15 goals, 22 apps)
    if "hoang-vu-samson" in by_id:
        hvs = by_id["hoang-vu-samson"]
        hvs["seasons_stats"] = [
            {
                "season": 2008,
                "competition": "V.League 2",
                "appearances": 22,
                "goals": 15,
                "assists": None,
                "yellow_cards": None,
                "red_cards": None,
                "minutes_played": None,
            }
        ]
        hvs["appearances_note"] = None

    # 3. Assign era & pre-2014 spans to existing players
    for pl in players:
        pid = pl["id"]
        if pid in PRE_2014_SPANS:
            yrs, era = PRE_2014_SPANS[pid]
            pl["years_at_club"] = yrs
            pl["era"] = era
        else:
            pl["era"] = "2014–2021"

    # 4. Add historical 1956-2013 players
    added_hist = 0
    for hp in HISTORICAL_PLAYERS:
        if hp["id"] in by_id:
            continue
        new_obj = {
            "id": hp["id"],
            "full_name": hp["full_name"],
            "nationality": hp["nationality"],
            "is_foreign": hp["is_foreign"],
            "birth_date": hp.get("birth_date"),
            "birth_year": hp.get("birth_year"),
            "height_cm": None,
            "weight_kg": None,
            "position": hp.get("position"),
            "era": hp["era"],
            "shirt_numbers": [],
            "years_at_club": hp["years_at_club"],
            "photo_url": hp.get("photo_url"),
            "bio_note": hp["bio_note"],
            "appearances_note": None,
            "seasons_stats": [],
            "career_totals": {},
            "career_coverage": {},
            "missing_data_notes": [],
            "source": {
                "verified": True,
                "source_name": hp["source_name"],
                "source_url": hp["source_url"],
            },
        }
        players.append(new_obj)
        by_id[hp["id"]] = new_obj
        added_hist += 1

    # 5. Recompute honest career_totals, career_coverage & missing_data_notes for ALL players
    for pl in players:
        pl.setdefault("birth_year", int(pl["birth_date"][:4]) if pl.get("birth_date") else None)
        totals, coverage = compute_honest_totals_and_coverage(pl)
        pl["career_totals"] = totals
        pl["career_coverage"] = coverage
        pl["missing_data_notes"] = build_missing_notes(pl)

    # Sort: goals desc, appearances desc, seasons desc, historical era order, name asc
    era_rank = {"2002–2013 & 2014–2021": 0, "2014–2021": 1, "2002–2013": 2, "1956–1995": 3}
    players.sort(
        key=lambda p: (
            -(p["career_totals"]["goals"] or 0),
            -(p["career_totals"]["appearances"] or 0),
            -(p["career_totals"]["seasons_count"] or 0),
            era_rank.get(p.get("era", "2014–2021"), 9),
            p["full_name"],
        )
    )

    with open(PLAYERS_PATH, "w", encoding="utf-8") as f:
        json.dump(players, f, ensure_ascii=False, indent=2)

    print(f"[PLAYERS REBUILD] Added {added_hist} historical players -> Total players: {len(players)}")
    # Verify V.League 1 goals sum
    vl1_sum = sum(
        r["goals"] or 0
        for p in players
        for r in p["seasons_stats"]
        if r["competition"] == "V.League 1"
    )
    print(f"  -> V.League 1 total player goals in players.json: {vl1_sum}")
    print(f"  -> Sample Vũ Minh Tuấn totals: {by_id['vu-minh-tuan']['career_totals']}")
    print(f"  -> Sample Vũ Minh Tuấn coverage: {by_id['vu-minh-tuan']['career_coverage']}")


def rebuild_coaches():
    # Load ALL 357 official matches (exclude Friendlies)
    all_official = []
    for fp in sorted(glob.glob(os.path.join(SEASONS_DIR, "*.json"))) + sorted(glob.glob(os.path.join(COMPS_DIR, "*.json"))):
        if os.path.basename(fp) == "friendlies.json":
            continue
        all_official.extend(json.load(open(fp, encoding="utf-8")))

    old_coaches = {c["id"]: c for c in json.load(open(COACHES_PATH, encoding="utf-8"))}

    specs = [
        {
            "id": "phan-thanh-hung",
            "full_name": "Phan Thanh Hùng",
            "nationality": "Việt Nam",
            "birth_date": "1960-07-30",
            "birth_year": 1960,
            "tenure_start": "2016-03-16",
            "tenure_end": "2020-12-16",
            "role": "HLV trưởng",
            "photo_url": old_coaches.get("phan-thanh-hung", {}).get("photo_url"),
            "bio_note": "Kiến trúc sư trưởng của kỷ nguyên vàng bóng đá Quảng Ninh. Dẫn dắt CLB giành cú đúp lịch sử Cúp Quốc gia & Siêu Cúp 2016, HCĐ V.League 1 2019 và 2 lần dự AFC Cup (2017, 2020).",
            "honors": [
                "Vô địch Cúp Quốc gia 2016",
                "Vô địch Siêu Cúp Quốc gia 2016",
                "Huy chương Đồng V.League 1 2019",
                "Top 4 V.League 1 (2016, 2017, 2020)",
                "Tham dự AFC Cup 2017 & 2020",
            ],
            "match_filter": lambda m: "2016-03-16" <= (m["date"] or "") <= "2020-12-16",
            "stats_scope_note": "Thống kê đầy đủ 144 trận chính thức (120 V.League 1, 16 Cúp Quốc gia, 1 Siêu Cúp Quốc gia, 7 AFC Cup).",
            "missing_data_notes": [],
            "source": {
                "verified": True,
                "source_name": "Transfermarkt, Wikipedia & Flashscore.vn",
                "source_url": "https://www.transfermarkt.com/than-quang-ninh-fc/mitarbeiterhistorie/verein/36046",
            },
        },
        {
            "id": "dinh-cao-nghia",
            "full_name": "Đinh Cao Nghĩa",
            "nationality": "Việt Nam",
            "birth_date": None,
            "birth_year": 1959,
            "tenure_start": "2005",
            "tenure_end": "2015-07-12",
            "role": "HLV trưởng",
            "photo_url": None,
            "bio_note": "Người con đất Mỏ gắn bó hơn một thập kỷ trên ghế nóng, trực tiếp đưa Than Quảng Ninh từ Giải Hạng Nhì (2005) lên Hạng Nhất (2006), Á quân Hạng Nhất 2010 & 2013 và bước lên V.League 1 năm 2014.",
            "honors": [
                "Á quân Giải Hạng Nhì 2006 (Thăng hạng Nhất)",
                "Á quân Giải Hạng Nhất 2010",
                "Á quân Giải Hạng Nhất 2013 (Thăng hạng V.League 1)",
                "Hạng 6 V.League 1 2014",
            ],
            "match_filter": lambda m: (m["date"] or "") <= "2015-07-12",
            "stats_scope_note": "Thống kê 186 trận chính thức giai đoạn 2008 – 12/07/2015 (140 V.League 2, 38 V.League 1, 8 Cúp Quốc gia).",
            "missing_data_notes": [
                "Giai đoạn 2005–2007 (Hạng Nhì 2005–2006, Hạng Nhất 2007) và trận Play-off 2010 chưa có dữ liệu trận đấu số hóa trên Flashscore.vn.",
                "Chỉ xác thực được năm sinh 1959 (Báo Quảng Ninh / VFF), chưa rõ ngày/tháng sinh.",
                "Chưa có ảnh chân dung bản quyền xác thực trên Wikipedia/VPF/Transfermarkt.",
            ],
            "source": {
                "verified": True,
                "source_name": "Wikipedia, Báo Quảng Ninh, VFF & Flashscore.vn",
                "source_url": "https://en.wikipedia.org/wiki/2015_V.League_1",
            },
        },
        {
            "id": "hoang-tho",
            "full_name": "Hoàng Thọ",
            "nationality": "Việt Nam",
            "birth_date": "1977-07-24",
            "birth_year": 1977,
            "tenure_start": "2020-12-16",
            "tenure_end": "2021-08-25",
            "role": "HLV trưởng",
            "photo_url": HOANG_THO_PHOTO,
            "bio_note": "Sinh ngày 24/07/1977; cựu tiền vệ Than Quảng Ninh (2002–2004) và trợ lý HLV từ năm 2006. Tiếp quản ghế HLV trưởng mùa 2021 giữa khủng hoảng tài chính nhưng vẫn đưa đội đứng hạng 3 V.League sau 12 vòng trước khi giải hủy vì COVID-19.",
            "honors": [
                "Hạng 3 V.League 1 2021 (khi giải tạm dừng sau Vòng 12)",
            ],
            "match_filter": lambda m: (m["date"] or "") >= "2020-12-16",
            "stats_scope_note": "Thống kê 12 trận chính thức tại V.League 1 2021.",
            "missing_data_notes": [],
            "source": {
                "verified": True,
                "source_name": "Transfermarkt, PVF.com.vn & Flashscore.vn",
                "source_url": "https://pvf.com.vn/huan-luyen-vien-hoang-tho/",
            },
        },
        {
            "id": "pham-nhu-thuan",
            "full_name": "Phạm Như Thuần",
            "nationality": "Việt Nam",
            "birth_date": "1975-10-22",
            "birth_year": 1975,
            "tenure_start": "2015-08-07",
            "tenure_end": "2016-03-16",
            "role": "HLV trưởng",
            "photo_url": None,
            "bio_note": "Cựu danh thủ ĐTQG tiếp quản Than Quảng Ninh từ Vòng 20 V.League 2015, giúp đội bứt tốc cán đích Hạng 4 chung cuộc mùa 2015 và dẫn dắt 4 vòng đầu V.League 2016.",
            "honors": [
                "Hạng 4 V.League 1 2015",
            ],
            "match_filter": lambda m: "2015-08-07" <= (m["date"] or "") <= "2016-03-15",
            "stats_scope_note": "Thống kê 11 trận chính thức tại V.League 1 (cuối mùa 2015 và 4 vòng đầu mùa 2016).",
            "missing_data_notes": [
                "Chưa có ảnh chân dung bản quyền xác thực trên Wikipedia/VPF/Transfermarkt.",
            ],
            "source": {
                "verified": True,
                "source_name": "Wikipedia, VPF & Flashscore.vn",
                "source_url": "https://en.wikipedia.org/wiki/2016_V.League_1",
            },
        },
        {
            "id": "hoang-tho-caretaker-2015",
            "full_name": "Hoàng Thọ (Giai đoạn tạm quyền 2015)",
            "nationality": "Việt Nam",
            "birth_date": "1977-07-24",
            "birth_year": 1977,
            "tenure_start": "2015-07-13",
            "tenure_end": "2015-08-06",
            "role": "HLV tạm quyền",
            "photo_url": HOANG_THO_PHOTO,
            "bio_note": "Đảm nhận điều hành chuyên môn tạm quyền trong 4 vòng đấu (Vòng 16–19 V.League 1 2015) sau khi HLV Đinh Cao Nghĩa xin rút lui vì lý do sức khỏe.",
            "honors": [],
            "match_filter": lambda m: "2015-07-13" <= (m["date"] or "") <= "2015-08-06",
            "stats_scope_note": "Thống kê 4 trận chính thức tại V.League 1 2015 (Vòng 16–19).",
            "missing_data_notes": [],
            "source": {
                "verified": True,
                "source_name": "Bongdaplus, PVF.com.vn & Flashscore.vn",
                "source_url": "https://pvf.com.vn/huan-luyen-vien-hoang-tho/",
            },
        },
    ]

    comp_order = {"V.League 1": 1, "V.League 2": 2, "Cúp Quốc gia": 3, "Siêu Cúp Quốc gia": 4, "AFC Cup": 5}
    coaches_out = []
    total_managed = 0

    for spec in specs:
        managed = [m for m in all_official if spec["match_filter"](m)]
        total_managed += len(managed)

        by_sc = defaultdict(list)
        for m in managed:
            by_sc[(m["season"], m["competition"])].append(m)

        def calc_st(ms):
            p = len(ms)
            w = sum(1 for x in ms if x["result"] == "W")
            d = sum(1 for x in ms if x["result"] == "D")
            l = sum(1 for x in ms if x["result"] == "L")
            gf = sum(x["score_tqn"] for x in ms)
            ga = sum(x["score_opp"] for x in ms)
            return {
                "matches_managed": p,
                "wins": w,
                "draws": d,
                "losses": l,
                "win_rate": round((w / p) * 100, 1) if p > 0 else None,
                "goals_for": gf,
                "goals_against": ga,
            }

        seasons_stats = []
        for (yr, comp) in sorted(by_sc.keys(), key=lambda k: (k[0], comp_order.get(k[1], 9))):
            seasons_stats.append({"season": yr, "competition": comp, **calc_st(by_sc[(yr, comp)])})

        coaches_out.append({
            "id": spec["id"],
            "full_name": spec["full_name"],
            "nationality": spec["nationality"],
            "birth_date": spec["birth_date"],
            "birth_year": spec["birth_year"],
            "tenure_start": spec["tenure_start"],
            "tenure_end": spec["tenure_end"],
            "role": spec["role"],
            "photo_url": spec["photo_url"],
            "bio_note": spec["bio_note"],
            "honors": spec["honors"],
            "stats_scope_note": spec["stats_scope_note"],
            "missing_data_notes": spec["missing_data_notes"],
            "seasons_stats": seasons_stats,
            **calc_st(managed),
            "source": spec["source"],
        })

    with open(COACHES_PATH, "w", encoding="utf-8") as f:
        json.dump(coaches_out, f, ensure_ascii=False, indent=2)

    print(f"\n[COACHES REBUILD] Total official matches accounted: {total_managed} / {len(all_official)}")
    for c in coaches_out:
        print(f"  {c['full_name']:<38} | {c['matches_managed']:3d}M ({c['wins']}W-{c['draws']}D-{c['losses']}L, {c['win_rate']}%) | Photo: {'YES' if c['photo_url'] else 'NO'}")


if __name__ == "__main__":
    rebuild_players()
    rebuild_coaches()
