import glob, json, os, re

NAT_CUP_PATH = os.path.join("src", "data", "competitions", "national_cup.json")

nat_cup = json.load(open(NAT_CUP_PATH, encoding="utf-8"))

for m in nat_cup:
    # Fix 2016-04-02 vs Bình Phước (0-2 away -> TQN won 2-0)
    if m["date"] == "2016-04-02" and "Bình Phước" in m["opponent"]:
        m["events"] = [
            {
                "minute": 45,
                "extra_minute": 1,
                "minute_display": "45+1'",
                "type": "goal",
                "player_name": "Bùi Văn Hiếu",
                "assist_by": None,
                "team": "TQN",
            },
            {
                "minute": 50,
                "extra_minute": None,
                "minute_display": "50'",
                "type": "goal",
                "player_name": "Nguyễn Hải Huy",
                "assist_by": None,
                "team": "TQN",
            },
        ]
        print("Fixed 2016-04-02 vs Bình Phước -> 2 TQN goals")

    # Fix 2015-06-20 vs Hà Nội FC (2-5)
    elif m["date"] == "2015-06-20" and "Hà Nội" in m["opponent"]:
        m["events"] = [
            {
                "minute": 10,
                "extra_minute": None,
                "minute_display": "10'",
                "type": "goal",
                "player_name": "Gonzalo Marronkle",
                "assist_by": None,
                "team": "OPP",
            },
            {
                "minute": 41,
                "extra_minute": None,
                "minute_display": "41'",
                "type": "goal",
                "player_name": "Đinh Hoàng Max",
                "assist_by": None,
                "team": "TQN",
            },
            {
                "minute": 70,
                "extra_minute": None,
                "minute_display": "70'",
                "type": "goal",
                "player_name": "Nguyễn Văn Biển",
                "assist_by": None,
                "team": "OPP",
            },
            {
                "minute": 72,
                "extra_minute": None,
                "minute_display": "72'",
                "type": "goal",
                "player_name": "Nguyễn Văn Quyết",
                "assist_by": None,
                "team": "OPP",
            },
            {
                "minute": 74,
                "extra_minute": None,
                "minute_display": "74'",
                "type": "goal",
                "player_name": "Vũ Minh Tuấn",
                "assist_by": None,
                "team": "TQN",
            },
            {
                "minute": 78,
                "extra_minute": None,
                "minute_display": "78'",
                "type": "goal",
                "player_name": "Nguyễn Văn Quyết",
                "assist_by": None,
                "team": "OPP",
            },
            {
                "minute": 90,
                "extra_minute": 1,
                "minute_display": "90+1'",
                "type": "goal",
                "player_name": "Hoàng Vũ Samson",
                "assist_by": None,
                "team": "OPP",
            },
        ]
        m["source"]["source_name"] = "Flashscore.vn, Wikipedia & Bongdaplus"
        print("Fixed 2015-06-20 vs Hà Nội FC -> 7 goals (2-5)")

    # Fix 2016-06-29 vs Long An: check Phạm Thanh Cường OG team/display (OPP player scored own goal -> team='TQN', type='own_goal')
    elif m["date"] == "2016-06-29" and "Long An" in m["opponent"]:
        for ev in m["events"]:
            if "Phạm Thanh Cường" in (ev.get("player_name") or ""):
                ev["type"] = "own_goal"
                ev["team"] = "TQN"
        print("Checked 2016-06-29 vs Long An own goal:", m["events"])

with open(NAT_CUP_PATH, "w", encoding="utf-8") as f:
    json.dump(nat_cup, f, ensure_ascii=False, indent=2)

# Verify ALL 363 matches across seasons + competitions
all_files = sorted(glob.glob("src/data/seasons/*.json")) + sorted(glob.glob("src/data/competitions/*.json"))
total = 0
mismatches = 0
for fp in all_files:
    ms = json.load(open(fp, encoding="utf-8"))
    for m in ms:
        total += 1
        evs = m.get("events", [])
        if not evs:
            continue
        tqn_g = sum(1 for e in evs if e["team"] == "TQN" and e["type"] in ("goal", "penalty", "own_goal"))
        opp_g = sum(1 for e in evs if e["team"] == "OPP" and e["type"] in ("goal", "penalty", "own_goal"))
        if tqn_g != m["score_tqn"] or opp_g != m["score_opp"]:
            mismatches += 1
            print(f"MISMATCH {os.path.basename(fp)} {m['date']} vs {m['opponent']}: {m['score_tqn']}-{m['score_opp']} vs {tqn_g}-{opp_g}")

print(f"\nVerified {total} matches -> Score vs events mismatches: {mismatches}")
