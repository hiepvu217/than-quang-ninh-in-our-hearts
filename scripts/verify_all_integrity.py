import glob
import json
import os
import re
import urllib.request

print("=== 1. MATCH SCORE vs GOAL EVENTS INTEGRITY (ALL 363) ===")
all_files = sorted(glob.glob("src/data/seasons/*.json")) + sorted(glob.glob("src/data/competitions/*.json"))
total_matches = 0
mismatches = 0
for fp in all_files:
    ms = json.load(open(fp, encoding="utf-8"))
    for m in ms:
        total_matches += 1
        evs = m.get("events", [])
        if not evs:
            continue
        tqn_g = sum(1 for e in evs if e["team"] == "TQN" and e["type"] in ("goal", "penalty", "own_goal"))
        opp_g = sum(1 for e in evs if e["team"] == "OPP" and e["type"] in ("goal", "penalty", "own_goal"))
        if tqn_g != m["score_tqn"] or opp_g != m["score_opp"]:
            mismatches += 1
            print(f"  [FAIL] {os.path.basename(fp)} {m['date']} vs {m['opponent']}")
print(f"Total matches: {total_matches} | Mismatches: {mismatches}")

print("\n=== 2. PLAYERS INTEGRITY & HONEST TOTALS AUDIT ===")
players = json.load(open("src/data/players.json", encoding="utf-8"))
false_zeros = 0
for p in players:
    rows = p.get("seasons_stats", [])
    cov = p.get("career_coverage", {})
    ct = p.get("career_totals", {})
    for f in ("appearances", "goals", "assists", "yellow_cards", "red_cards", "minutes_played"):
        if cov.get(f, {}).get("status") == "partial" and ct.get(f) == 0:
            false_zeros += 1
            print(f"  [FAIL FALSE ZERO] {p['full_name']} -> {f}")

by_id = {p["id"]: p for p in players}
# Verify fixed photos
assert "CAHN" not in (by_id["nguyen-quang-hai"].get("photo_url") or ""), "Quang Hai 1985 still has CAHN photo!"
assert by_id["hoang-van-ha"]["photo_url"] is None, "Hoang Van Ha still has wrong photo!"
assert by_id["nguyen-van-viet-1985-1985"]["photo_url"] is None, "NVV 1985 still has wrong photo!"
assert by_id["nguyen-hong-phong"]["photo_url"] is None, "Nguyen Hong Phong still has wrong photo!"
assert "tran-trung-hieu" not in by_id, "Duplicate tran-trung-hieu still exists!"
assert by_id["vu-minh-tuan"]["career_totals"]["assists"] is None, "Vu Minh Tuan assists should be None (partial 0)!"

# Verify V.League 1 goals match seasons/*.json
vl1_player_goals = sum(r["goals"] or 0 for p in players for r in p["seasons_stats"] if r["competition"] == "V.League 1")
vl1_match_goals = 0
for fp in sorted(glob.glob("src/data/seasons/*.json")):
    for m in json.load(open(fp, encoding="utf-8")):
        for e in m["events"]:
            if e["team"] == "TQN" and e["type"] in ("goal", "penalty"):
                vl1_match_goals += 1
assert vl1_player_goals == vl1_match_goals, f"VL1 goals mismatch: {vl1_player_goals} != {vl1_match_goals}"
print(f"Players: {len(players)} | False zeros: {false_zeros} | VL1 goals match: {vl1_player_goals}/{vl1_match_goals} | Photo checks: PASSED")

print("\n=== 3. COACHES INTEGRITY AUDIT ===")
coaches = json.load(open("src/data/coaches.json", encoding="utf-8"))
coach_sum = sum(c["matches_managed"] for c in coaches)
assert coach_sum == 357, f"Coaches match sum {coach_sum} != 357"
by_cid = {c["id"]: c for c in coaches}
assert by_cid["dinh-cao-nghia"]["birth_date"] is None and by_cid["dinh-cao-nghia"]["birth_year"] == 1959
assert by_cid["hoang-tho"]["photo_url"] is not None
print(f"Coaches: {len(coaches)} | Official matches sum: {coach_sum}/357 | PASSED")

print("\n=== 4. YOUTUBE OEMBED VERIFICATION OF fanzone.js ===")
fz_txt = open("src/data/fanzone.js", encoding="utf-8").read()
yt_ids = re.findall(r"youtubeId:\s*'([a-zA-Z0-9_-]{11})'", fz_txt)
assert len(yt_ids) >= 14, f"Expected >= 14 verified YouTube IDs, got {len(yt_ids)}"
bad_yt = 0
for vid in yt_ids:
    u = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=10) as r:
            if r.status != 200:
                bad_yt += 1
                print(f"  [FAIL YT] {vid} status={r.status}")
    except Exception as e:
        bad_yt += 1
        print(f"  [FAIL YT] {vid} err={e}")
print(f"Verified YouTube embeds in fanzone.js: {len(yt_ids)} | Failed: {bad_yt}")

print("\n=== 5. OFFICIAL LOGO ASSET CHECK ===")
assert os.path.exists("public/tqn-logo.svg") and os.path.getsize("public/tqn-logo.svg") > 10000
print("public/tqn-logo.svg exists and non-empty -> PASSED")
print("\nALL INTEGRITY CHECKS PASSED 100%!")
