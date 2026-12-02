import json
enr = json.load(open("scripts/raw_enrichment.json", encoding="utf-8"))
for yr, blk in enr["vpf_rosters"].items():
    for r in blk["players"]:
        if r["name"] in ("Trần Trung Hiếu", "Phạm Trung Hiếu", "Đoàn Văn Quý", "Lê Tuấn Tú", "Hoàng Tuấn Anh", "Nguyễn Văn Hậu"):
            print(yr, r)
print("\nWiki VI Pham Nhu Thuan:", enr["wiki_vi_imgs"].get("Phạm Như Thuần"))
print("Wiki EN Pham Nhu Thuan:", enr["wiki_en_imgs"].get("Phạm Như Thuần"))
