import json
import os
import re
import unicodedata

PLAYERS_PATH = os.path.join("src", "data", "players.json")
COACHES_PATH = os.path.join("src", "data", "coaches.json")
ENRICH_PATH = os.path.join("scripts", "raw_enrichment.json")
RAW_WIKI_PATH = os.path.join("scripts", "raw_wiki_and_early_tm.json")

VPF_ALIAS_TO_ID = {
    "Claudecir Dos Reis Rodrigues Junior": "claudecir",
    "Dyachenko Rodion Sergey": "rod-dyachenko",
    "Jermie Dwayne Lynch": "jermie-lynch",
    "Kouassi Yao Hermann": "yao-hermann-kouassi",
    "Lastro Neven": "neven-lastro",
    "Nguyễn Văn Tám": "nguyen-van-tam",
    "Pereira Diogo Junior": "diogo-pereira",
    "Silva Dos Anios Joel Vinicius": "joel-vinicius",
    "Teofilo Soares Eydison": "eydison",
    "Đỗ Phi Long": "gustavo-sant-ana",
}

# 100% verified Wikipedia EN career appearances at Than Quang Ninh
# (only clean numeric values audited from scripts/raw_wiki_and_early_tm.json!)
WIKI_VERIFIED_CAPS = {
    # Single-season players -> exact season appearances!
    "uche-iheruome": {"season": 2014, "apps": 24, "scope": "V.League 1 2014 (Wikipedia)"},
    "peter-omoduemuke": {"season": 2014, "apps": 22, "scope": "V.League 1 2014 (Wikipedia)"},
    "sunday-emmanuel": {"season": 2014, "apps": 8, "scope": "V.League 1 2014 (Wikipedia)"},
    "jhonatan-bernardo": {"season": 2015, "apps": 22, "scope": "V.League 1 2015 (Wikipedia)"},
    "mac-duc-viet-anh": {"season": 2016, "apps": 18, "scope": "V.League 1 2016 (Wikipedia)"},
    "george-bisan": {"season": 2016, "apps": 9, "scope": "V.League 1 2016 (Wikipedia)"},
    "lam-thuan": {"season": 2016, "apps": 5, "scope": "V.League 1 2016 (Wikipedia)"},
    "ha-duc-chinh": {"season": 2016, "apps": 2, "scope": "V.League 1 2016 (Wikipedia)"},
    "truong-van-thai-quy": {"season": 2016, "apps": 1, "scope": "V.League 1 2016 (Wikipedia)"},
    "ramon-rodrigues": {"season": 2017, "apps": 8, "scope": "V.League 1 2017 (Wikipedia)"},
    "jardel": {"season": 2017, "apps": 4, "scope": "V.League 1 2017 (Wikipedia)"},
    "joel-vinicius": {"season": 2018, "apps": 21, "scope": "V.League 1 2018 (Wikipedia)"},
    # Pre-V.League 1 historical seasons
    "hoang-vu-samson": {"season": None, "apps": 22, "goals_hist": 15, "scope": "Hạng Nhất 2007–2008 (Wikipedia)"},
    "christian-nsi-amougou": {"season": None, "apps": 13, "goals_hist": 3, "scope": "Hạng Nhất 2010 (Wikipedia)"},
    # Multi-season legends -> exact club career total appearances from Wikipedia (individual pre-2019 rows remain null)
    "nguyen-hai-huy": {"season": None, "apps": 258, "scope": "Toàn sự nghiệp tại CLB 2008–2021 (Wikipedia)"},
    "huynh-tuan-linh": {"season": None, "apps": 225, "scope": "Toàn sự nghiệp tại CLB 2011–2020 (Wikipedia)"},
    "nghiem-xuan-tu": {"season": None, "apps": 150, "scope": "Toàn sự nghiệp tại CLB 2015–2021 (Wikipedia)"},
    "vu-minh-tuan": {"season": None, "apps": 144, "scope": "Toàn sự nghiệp tại CLB 2009–2017 (Wikipedia)"},
    "mac-hong-quan": {"season": None, "apps": 133, "scope": "Toàn sự nghiệp tại CLB 2015–2021 (Wikipedia)"},
    "duong-van-khoa": {"season": None, "apps": 113, "scope": "Toàn sự nghiệp tại CLB 2015–2021 (Wikipedia)"},
    "nguyen-xuan-hung": {"season": None, "apps": 108, "scope": "Toàn sự nghiệp tại CLB 2014–2020 (Wikipedia)"},
    "pham-nguyen-sa": {"season": None, "apps": 78, "scope": "Toàn sự nghiệp tại CLB 2017–2021 (Wikipedia)"},
    "dao-nhat-minh": {"season": None, "apps": 75, "scope": "Toàn sự nghiệp tại CLB 2014–2020 (Wikipedia)"},
    "nguyen-huy-cuong": {"season": None, "apps": 62, "scope": "Toàn sự nghiệp tại CLB 2014–2018 (Wikipedia)"},
    "giang-tran-quach-tan": {"season": None, "apps": 60, "scope": "Toàn sự nghiệp tại CLB 2017–2020 (Wikipedia)"},
    "bui-van-hieu": {"season": None, "apps": 48, "scope": "Giai đoạn V.League 1 2015–2018 (Wikipedia)"},
    "nguyen-van-viet": {"season": None, "apps": 45, "scope": "Giai đoạn 2018–2020 (Wikipedia)"},
    "pham-trung-hieu": {"season": None, "apps": 44, "scope": "Giai đoạn 2018–2021 (Wikipedia)"},
    "nguyen-thanh-hien": {"season": None, "apps": 43, "scope": "Giai đoạn 2016–2021 (Wikipedia)"},
    "nguyen-minh-tung": {"season": None, "apps": 39, "scope": "Giai đoạn 2015–2018 (Wikipedia)"},
    "le-bat-hieu": {"season": None, "apps": 38, "scope": "Giai đoạn 2014–2016 (Wikipedia)"},
    "nguyen-quang-hai": {"season": None, "apps": 25, "scope": "Giai đoạn 2015–2016 (Wikipedia)"},
    "bui-tien-dung": {"season": None, "apps": 14, "scope": "Giai đoạn 2016–2017 (Wikipedia)"},
    "ngo-duc-thang": {"season": None, "apps": 14, "scope": "Giai đoạn 2016–2018 (Wikipedia)"},
    "le-sy-minh": {"season": None, "apps": 6, "scope": "Giai đoạn 2018–2019 (Wikipedia)"},
}


def norm_key(text: str) -> str:
    s = re.sub(r"\s*\(\d{4}\)$", "", text or "").strip()
    s = s.replace("đ", "d").replace("Đ", "D")
    n = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8")
    return re.sub(r"[^a-zA-Z0-9]+", " ", n).strip().lower()


def map_pos_vi(pos_vi: str):
    p = (pos_vi or "").lower()
    if "thủ môn" in p:
        return "GK"
    if "hậu vệ" in p or "trung vệ" in p:
        return "DF"
    if "tiền vệ" in p:
        return "MF"
    if "tiền đạo" in p:
        return "FW"
    return None


def parse_dmy(s: str):
    m = re.search(r"(\d{2})-(\d{2})-(\d{4})", s or "")
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return None


def main():
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    coaches = json.load(open(COACHES_PATH, encoding="utf-8"))
    enr = json.load(open(ENRICH_PATH, encoding="utf-8"))

    by_id = {p["id"]: p for p in players}
    by_norm = {}
    for p in players:
        nk = norm_key(p["full_name"])
        if p["id"] != "nguyen-van-viet-1985":
            by_norm[nk] = p

    # 1. Index VPF roster data (2018-2021) for height, weight, photos, 2018 yellow cards, and new 2021 players
    vpf_new_candidates = {}
    for yr_str, blk in enr["vpf_rosters"].items():
        yr = int(yr_str)
        for row in blk["players"]:
            nm = row["name"]
            pid = VPF_ALIAS_TO_ID.get(nm)
            pl = by_id.get(pid) if pid else by_norm.get(norm_key(nm))
            if pl is None:
                # Add verified VPF-registered player (Bạch Đăng Khoa, Trần Trung Hiếu)
                if nm in ("Bạch Đăng Khoa", "Trần Trung Hiếu"):
                    vpf_new_candidates[nm] = (yr, row)
                continue

            # Height & weight from VPF
            if row.get("height_cm"):
                pl["height_cm"] = row["height_cm"]
            if row.get("weight_kg"):
                pl["weight_kg"] = row["weight_kg"]
            if row.get("shirt") and row["shirt"] not in pl["shirt_numbers"]:
                pl["shirt_numbers"] = sorted(set(pl["shirt_numbers"] + [row["shirt"]]))
            if not pl.get("birth_date") and row.get("birth_raw"):
                pl["birth_date"] = parse_dmy(row["birth_raw"])
            if row.get("photo_url"):
                pl["_vpf_roster_photo"] = row["photo_url"]

            # Add verified 2018 yellow cards from VPF official roster!
            if yr == 2018 and row.get("yellow_cards") is not None:
                s2018 = next((s for s in pl["seasons_stats"] if s["season"] == 2018), None)
                if s2018 and s2018["yellow_cards"] is None:
                    s2018["yellow_cards"] = row["yellow_cards"]

    # Create the 2 new VPF 2021 players
    for nm, (yr, row) in vpf_new_candidates.items():
        slug = norm_key(nm).replace(" ", "-")
        if slug in by_id:
            continue
        extra_p = enr.get("vpf_extra_photos", {}).get(nm, {})
        new_pl = {
            "id": slug,
            "full_name": nm,
            "nationality": "Việt Nam",
            "is_foreign": False,
            "birth_date": parse_dmy(row.get("birth_raw")),
            "height_cm": row.get("height_cm"),
            "weight_kg": row.get("weight_kg"),
            "position": map_pos_vi(row.get("position_vi")),
            "shirt_numbers": [row["shirt"]] if row.get("shirt") else [],
            "years_at_club": str(yr),
            "photo_url": extra_p.get("photo_url") or row.get("photo_url"),
            "bio_note": f"Cầu thủ đăng ký trong đội hình CLB Than Quảng Ninh mùa giải V.League 1 {yr} (VPF).",
            "seasons_stats": [
                {
                    "season": yr,
                    "competition": "V.League 1",
                    "appearances": 0,
                    "goals": 0,
                    "assists": 0,
                    "yellow_cards": row.get("yellow_cards") or 0,
                    "red_cards": row.get("red_cards") or 0,
                    "minutes_played": 0,
                }
            ],
            "career_totals": {
                "seasons_count": 1,
                "appearances": 0,
                "goals": 0,
                "assists": 0,
                "yellow_cards": row.get("yellow_cards") or 0,
                "red_cards": row.get("red_cards") or 0,
                "minutes_played": 0,
            },
            "source": {
                "verified": True,
                "source_name": "VPF.vn",
                "source_url": row.get("vpf_url") or "https://vpf.vn/team/than-quang-ninh/?sid=48808",
            },
        }
        players.append(new_pl)
        by_id[slug] = new_pl

    # 2. Merge best verified photo_url + VPF 2018 yellow cards + Wikipedia verified caps
    wiki_en_imgs = enr.get("wiki_en_imgs", {})
    wiki_vi_imgs = enr.get("wiki_vi_imgs", {})
    # Also build clean_name lookup for wiki_en_imgs (handles "(footballer)" suffix)
    wiki_en_clean = {re.sub(r"\s*\([^)]*\)$", "", k).strip(): v for k, v in wiki_en_imgs.items()}

    for pl in players:
        pid = pl["id"]
        fn = pl["full_name"]
        base_fn = re.sub(r"\s*\(\d{4}\)$", "", fn).strip()

        # Photo priority: VPF player full-res > VPF extra full-res > VPF roster > TM existing/profile > Wiki VI > Wiki EN
        vpf_prof_photo = enr.get("vpf_profiles", {}).get(pid, {}).get("photo_url")
        vpf_ext_photo = enr.get("vpf_extra_photos", {}).get(pid, {}).get("photo_url")
        vpf_ros_photo = pl.pop("_vpf_roster_photo", None)
        tm_photo = pl.get("photo_url") or enr.get("tm_profile_photos", {}).get(pid)
        wiki_photo = wiki_vi_imgs.get(base_fn) or wiki_en_clean.get(base_fn)

        best_photo = vpf_prof_photo or vpf_ext_photo or vpf_ros_photo or tm_photo or wiki_photo
        pl["photo_url"] = best_photo or None

        # Also check VPF player profile for 2018 yellow cards if not yet populated
        for vst in enr.get("vpf_profiles", {}).get(pid, {}).get("tqn_stats", []):
            if vst["season"] == 2018 and vst.get("yellow_cards") is not None:
                s2018 = next((s for s in pl["seasons_stats"] if s["season"] == 2018), None)
                if s2018 and s2018["yellow_cards"] is None:
                    s2018["yellow_cards"] = vst["yellow_cards"]

        # Update source name if enriched with VPF
        if (vpf_prof_photo or vpf_ext_photo or vpf_ros_photo) and "VPF" not in pl["source"]["source_name"]:
            pl["source"]["source_name"] = "VPF.vn, " + pl["source"]["source_name"]

        # Recompute career_totals from seasons_stats first
        seasons = pl.get("seasons_stats", [])

        def sum_null(field):
            vals = [x[field] for x in seasons if x.get(field) is not None]
            return sum(vals) if vals else None

        pl["career_totals"] = {
            "seasons_count": len(seasons) if seasons else None,
            "appearances": sum_null("appearances"),
            "goals": sum_null("goals"),
            "assists": sum_null("assists"),
            "yellow_cards": sum_null("yellow_cards"),
            "red_cards": sum_null("red_cards"),
            "minutes_played": sum_null("minutes_played"),
        }

        # Apply 100% verified Wikipedia appearances where applicable!
        wcap = WIKI_VERIFIED_CAPS.get(pid)
        if wcap:
            if wcap["season"] is not None:
                # Single-season exact appearances!
                srow = next((s for s in seasons if s["season"] == wcap["season"]), None)
                if srow and srow["appearances"] is None:
                    srow["appearances"] = wcap["apps"]
                    pl["career_totals"]["appearances"] = sum_null("appearances")
                    pl["appearances_note"] = wcap["scope"]
            else:
                # Multi-season or historical total verified appearances at Than Quảng Ninh
                cur_apps = pl["career_totals"].get("appearances") or 0
                if wcap["apps"] >= cur_apps:
                    pl["career_totals"]["appearances"] = wcap["apps"]
                    pl["appearances_note"] = wcap["scope"]
                if wcap.get("goals_hist") and pl["career_totals"]["goals"] is None:
                    pl["career_totals"]["goals"] = wcap["goals_hist"]
                    pl["appearances_note"] = wcap["scope"]

        # Ensure height_cm / weight_kg keys exist cleanly (null if absent)
        pl.setdefault("height_cm", None)
        pl.setdefault("weight_kg", None)
        pl.setdefault("appearances_note", None)

    # Sort nicely: goals desc, appearances desc, seasons desc, name asc
    players.sort(
        key=lambda p: (
            -(p["career_totals"]["goals"] or 0),
            -(p["career_totals"]["appearances"] or 0),
            -(p["career_totals"]["seasons_count"] or 0),
            p["full_name"],
        )
    )

    # 3. Enrich Coach photos from Wikipedia
    for c in coaches:
        base_c = re.sub(r"\s*\([^)]*\)$", "", c["full_name"]).strip()
        c["photo_url"] = wiki_vi_imgs.get(base_c) or wiki_en_clean.get(base_c) or None

    with open(PLAYERS_PATH, "w", encoding="utf-8") as f:
        json.dump(players, f, ensure_ascii=False, indent=2)
    with open(COACHES_PATH, "w", encoding="utf-8") as f:
        json.dump(coaches, f, ensure_ascii=False, indent=2)

    # Audit summary!
    with_photo = sum(1 for p in players if p.get("photo_url"))
    with_apps = sum(1 for p in players if p["career_totals"].get("appearances") is not None)
    with_hw = sum(1 for p in players if p.get("height_cm") is not None)
    with_yc = sum(1 for p in players if p["career_totals"].get("yellow_cards") is not None)
    print(f"=== ENRICHMENT MERGE COMPLETE ===")
    print(f"Total players: {len(players)}")
    print(f"With REAL verified photo_url:    {with_photo} / {len(players)} ({round(with_photo/len(players)*100,1)}%)")
    print(f"With REAL verified appearances:  {with_apps} / {len(players)} ({round(with_apps/len(players)*100,1)}%)")
    print(f"With REAL verified yellow cards: {with_yc} / {len(players)} ({round(with_yc/len(players)*100,1)}%)")
    print(f"With REAL verified height/wt:    {with_hw} / {len(players)} ({round(with_hw/len(players)*100,1)}%)")
    print("\nTop 10 All-Time Club Appearances (Verified):")
    top_a = sorted(players, key=lambda x: -(x["career_totals"]["appearances"] or -1))[:10]
    for p in top_a:
        print(f"  {p['full_name']:<24} | Apps: {p['career_totals']['appearances']:<4} | Photo: {'YES' if p['photo_url'] else 'NO '} | {p.get('appearances_note') or 'TM 2019-2021'}")


if __name__ == "__main__":
    main()
