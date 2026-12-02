import asyncio
import json
import os
import re
import urllib.parse
import urllib.request
from playwright.async_api import async_playwright

OUT_MEDIA = os.path.join("scripts", "raw_media_verified.json")

MATCH_QUERIES = [
    {
        "key": "2016-12-29|Siêu Cúp Quốc gia",
        "title_vi": "Siêu Cúp Quốc gia 2016: Hà Nội FC 3–3 Than Quảng Ninh (Pen 2–4)",
        "category": "Ký ức Vô địch",
        "year": "2016",
        "venue": "SVĐ Hàng Đẫy",
        "match_date": "2016-12-29",
        "match_comp": "Siêu Cúp Quốc gia",
        "description": "Chiến thắng kịch tính sau màn rượt đuổi tỷ số 3–3 trong 90 phút và loạt luân lưu 11m giúp thầy trò HLV Phan Thanh Hùng giành Siêu Cúp Quốc gia 2016.",
        "seed_ids": ["sIhShcAUK_8"],
        "query": "Hà Nội FC vs Than Quảng Ninh Siêu cúp Quốc gia 2016",
        "must_have": ["quảng ninh", "hà nội", "siêu cúp"],
    },
    {
        "key": "2016-09-29|Cúp Quốc gia",
        "title_vi": "Chung kết lượt về Cúp Quốc gia 2016: Hà Nội T&T 1–2 Than Quảng Ninh",
        "category": "Ký ức Vô địch",
        "year": "2016",
        "venue": "SVĐ Hàng Đẫy",
        "match_date": "2016-09-29",
        "match_comp": "Cúp Quốc gia",
        "description": "Chiến thắng 2–1 tại Hàng Đẫy ngày 29/09/2016 (tổng tỷ số 6–5 sau 2 lượt), đưa CLB Than Quảng Ninh lần đầu tiên nâng cao chiếc Cúp Quốc gia.",
        "seed_ids": [],
        "query": "Hà Nội T&T Than Quảng Ninh chung kết cúp quốc gia 2016",
        "must_have": ["quảng ninh", "cúp quốc gia", "2016"],
    },
    {
        "key": "2016-09-24|Cúp Quốc gia",
        "title_vi": "Chung kết lượt đi Cúp Quốc gia 2016: Than Quảng Ninh 4–4 Hà Nội T&T",
        "category": "Ký ức Vô địch",
        "year": "2016",
        "venue": "SVĐ Cẩm Phả",
        "match_date": "2016-09-24",
        "match_comp": "Cúp Quốc gia",
        "description": "Trận chung kết lượt đi bùng nổ 8 bàn thắng trên Chảo lửa Cẩm Phả với cú đúp của Nguyễn Hải Huy và Vũ Minh Tuấn.",
        "seed_ids": [],
        "query": "Than Quảng Ninh 4-4 Hà Nội T&T chung kết lượt đi cúp quốc gia 2016",
        "must_have": ["quảng ninh", "hà nội", "2016"],
    },
    {
        "key": "2017-11-25|V.League 1",
        "title_vi": "Vòng 26 V.League 2017: Than Quảng Ninh 4–4 Hà Nội FC",
        "category": "Trận cầu Kinh điển",
        "year": "2017",
        "venue": "SVĐ Cẩm Phả",
        "match_date": "2017-11-25",
        "match_comp": "V.League 1",
        "description": "Cơn mưa 8 bàn thắng kinh điển tại Cẩm Phả với cú poker của Rod Dyachenko và Ganiyu Oseni ở vòng hạ màn V.League 2017.",
        "seed_ids": [],
        "query": "Than Quảng Ninh 4-4 Hà Nội FC V.League 2017",
        "must_have": ["quảng ninh", "hà nội", "2017"],
    },
    {
        "key": "2019-10-23|V.League 1",
        "title_vi": "Vòng 26 V.League 2019: Than Quảng Ninh 4–2 Hà Nội FC",
        "category": "Huy chương Đồng",
        "year": "2019",
        "venue": "SVĐ Cẩm Phả",
        "match_date": "2019-10-23",
        "match_comp": "V.League 1",
        "description": "Chiến thắng 4–2 rực lửa trên sân nhà Cẩm Phả khép lại mùa giải V.League 2019 lịch sử với tấm Huy chương Đồng đầu tiên.",
        "seed_ids": [],
        "query": "Than Quảng Ninh 4-2 Hà Nội FC V.League 2019",
        "must_have": ["quảng ninh", "hà nội", "2019"],
    },
    {
        "key": "2020-03-15|V.League 1",
        "title_vi": "Vòng 2 V.League 2020: Than Quảng Ninh 3–1 Hà Nội FC",
        "category": "Trận cầu Kinh điển",
        "year": "2020",
        "venue": "SVĐ Cẩm Phả",
        "match_date": "2020-03-15",
        "match_comp": "V.League 1",
        "description": "Màn trình diễn thuyết phục đánh bại nhà ĐKVĐ Hà Nội FC 3–1 tại sân Cẩm Phả với các pha lập công của Lynch, Fagan và Hai Long.",
        "seed_ids": [],
        "query": "Than Quảng Ninh 3-1 Hà Nội FC V.League 2020",
        "must_have": ["quảng ninh", "hà nội", "2020"],
    },
    {
        "key": "2020-03-11|AFC Cup",
        "title_vi": "AFC Cup 2020: PKR Svay Rieng 1–4 Than Quảng Ninh",
        "category": "Đấu trường Châu Á",
        "year": "2020",
        "venue": "Campuchia",
        "match_date": "2020-03-11",
        "match_comp": "AFC Cup",
        "description": "Chiến thắng đậm 4–1 trên sân khách tại bảng G AFC Cup 2020 với các bàn thắng của Nguyễn Hải Huy, Neven Lastro, Jermie Lynch và Đào Nhật Minh.",
        "seed_ids": [],
        "query": "Svay Rieng Than Quang Ninh AFC Cup 2020",
        "must_have": ["quang ninh", "svay rieng"],
    },
    {
        "key": "2017-04-05|AFC Cup",
        "title_vi": "AFC Cup 2017: Than Quảng Ninh 4–5 Home United",
        "category": "Đấu trường Châu Á",
        "year": "2017",
        "venue": "SVĐ Mỹ Đình",
        "match_date": "2017-04-05",
        "match_comp": "AFC Cup",
        "description": "Cuộc rượt đuổi tỷ số nghẹt thở 9 bàn thắng tại bảng H AFC Cup 2017 trước đại diện Singapore.",
        "seed_ids": [],
        "query": "Than Quang Ninh 4-5 Home United AFC Cup 2017",
        "must_have": ["quang ninh", "home united"],
    },
    {
        "key": "2020-09-12|Cúp Quốc gia",
        "title_vi": "Tứ kết Cúp Quốc gia 2020: Hồng Lĩnh Hà Tĩnh 2–3 Than Quảng Ninh",
        "category": "Cúp Quốc gia",
        "year": "2020",
        "venue": "SVĐ Hà Tĩnh",
        "match_date": "2020-09-12",
        "match_comp": "Cúp Quốc gia",
        "description": "Chiến thắng kịch tính 3–2 đưa Than Quảng Ninh tiến vào Bán kết Cúp Quốc gia 2020.",
        "seed_ids": [],
        "query": "Hồng Lĩnh Hà Tĩnh 2-3 Than Quảng Ninh Cúp Quốc gia 2020",
        "must_have": ["quảng ninh", "hà tĩnh", "2020"],
    },
    {
        "key": "2021-05-02|V.League 1",
        "title_vi": "Vòng 12 V.League 2021: Bình Định 1–1 Than Quảng Ninh (Trận đấu cuối cùng)",
        "category": "Ký ức 2021",
        "year": "2021",
        "venue": "SVĐ Quy Nhơn",
        "match_date": "2021-05-02",
        "match_comp": "V.League 1",
        "description": "Trận đấu chính thức cuối cùng trong lịch sử 65 năm CLB Than Quảng Ninh trước khi V.League 2021 bị hủy và đội bóng giải thể.",
        "seed_ids": [],
        "query": "Bình Định 1-1 Than Quảng Ninh V.League 2021",
        "must_have": ["quảng ninh", "bình định", "2021"],
    },
    {
        "key": "2013-07-06|V.League 2",
        "title_vi": "Thăng hạng V.League 2013: Than Quảng Ninh 3–0 XSKT Cần Thơ",
        "category": "Bước ngoặt Thăng hạng",
        "year": "2013",
        "venue": "SVĐ Cẩm Phả",
        "match_date": "2013-07-06",
        "match_comp": "V.League 2",
        "description": "Chiến thắng quyết định ngày 06/07/2013 cùng cú hat-trick của Vũ Minh Tuấn đưa Than Quảng Ninh lần đầu lên chơi V.League 1.",
        "seed_ids": [],
        "query": "Than Quảng Ninh Cần Thơ thăng hạng V-League 2013",
        "must_have": ["quảng ninh"],
    },
    {
        "key": "cam-pha-fans",
        "title_vi": "Không khí Chảo lửa Cẩm Phả & Hội CĐV Than Quảng Ninh",
        "category": "Khán đài Vùng Mỏ",
        "year": "2014 – 2021",
        "venue": "SVĐ Cẩm Phả",
        "match_date": None,
        "match_comp": None,
        "description": "Biển người áo xanh và tinh thần cổ vũ cuồng nhiệt, văn minh từng nhiều năm được vinh danh Hội CĐV xuất sắc nhất V.League.",
        "seed_ids": [],
        "query": "Chảo lửa Cẩm Phả cổ động viên Than Quảng Ninh",
        "must_have": ["quảng ninh"],
    },
]

SONG_QUERIES = [
    {
        "id": "bai-ca-than-quang-ninh",
        "title": "Bài Ca Bóng Đá Than Quảng Ninh",
        "author": "Lê Đăng Vệ – Tô Minh Thắng",
        "performer": "Ca sĩ Tô Minh Thắng",
        "description_vi": "Ca khúc cổ động truyền thống gắn liền với CLB và Hội Cổ động viên bóng đá Than Quảng Ninh, thường được phát và hát vang trên khán đài sân Cẩm Phả.",
        "source_url": "https://www.youtube.com/results?search_query=B%C3%A0i+ca+b%C3%B3ng+%C4%91%C3%A1+Than+Qu%E1%BA%A3ng+Ninh",
        "query": "Bài ca bóng đá Than Quảng Ninh Tô Minh Thắng",
        "must_have": ["quảng ninh"],
    },
    {
        "id": "toi-la-nguoi-tho-lo",
        "title": "Tôi Là Người Thợ Lò",
        "author": "Nhạc sĩ Hoàng Vân (1964)",
        "performer": "Nhiều nghệ sĩ (NSND Quang Thọ / Tốp ca)",
        "description_vi": "Ca khúc biểu tượng của giai cấp công nhân mỏ Quảng Ninh (Cẩm Phả, Hòn Gai, núi Bài Thơ), nguồn cảm hứng tinh thần 'Kỷ luật và Đồng tâm' của người hâm mộ vùng Mỏ.",
        "source_url": "https://vi.wikipedia.org/wiki/T%C3%B4i_l%C3%A0_ng%C6%B0%E1%BB%9Di_th%E1%BB%A3_l%C3%B2",
        "query": "Tôi là người thợ lò Hoàng Vân",
        "must_have": ["thợ lò"],
    },
    {
        "id": "tinh-ca-nguoi-tho-mo",
        "title": "Tình Ca Người Thợ Mỏ",
        "author": "Nhạc sĩ Hoàng Vân",
        "performer": "Trọng Tấn",
        "description_vi": "Tác phẩm âm nhạc kinh điển về vùng mỏ Quảng Ninh, thường được người hâm mộ và các hội nhóm CĐV Than Quảng Ninh chia sẻ trong các chương trình cổ vũ đội bóng quê hương.",
        "source_url": "https://www.youtube.com/results?search_query=T%C3%ACnh+ca+ng%C6%B0%E1%BB%9Di+th%E1%BB%A3+m%E1%BB%8F+Ho%C3%A0ng+V%C3%A2n",
        "query": "Tình ca người thợ mỏ Trọng Tấn Hoàng Vân",
        "must_have": ["thợ mỏ"],
    },
]


def verify_oembed(vid: str):
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            if r.status == 200:
                data = json.loads(r.read().decode("utf-8"))
                return {
                    "youtube_id": vid,
                    "oembed_title": data.get("title", ""),
                    "author_name": data.get("author_name", ""),
                    "url": f"https://www.youtube.com/watch?v={vid}",
                }
    except Exception:
        return None
    return None


def norm_no_accent(s: str) -> str:
    import unicodedata
    s = (s or "").replace("đ", "d").replace("Đ", "D")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8").lower()


def title_matches(title: str, must_have: list[str]) -> bool:
    t_low = title.lower()
    t_ascii = norm_no_accent(title)
    for kw in must_have:
        kw_ascii = norm_no_accent(kw)
        if kw not in t_low and kw_ascii not in t_ascii:
            return False
    return True


async def search_yt_candidates(page, query: str):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
    await page.goto(url, wait_until="domcontentloaded", timeout=25000)
    await asyncio.sleep(2.0)
    html = await page.content()
    # Extract videoId occurrences in ytInitialData order (deduplicated)
    ids = []
    seen = set()
    for m in re.finditer(r'"videoId"\s*:\s*"([a-zA-Z0-9_-]{11})"', html):
        vid = m.group(1)
        if vid not in seen:
            seen.add(vid)
            ids.append(vid)
            if len(ids) >= 12:
                break
    return ids


async def main():
    os.makedirs("scripts", exist_ok=True)
    matches_out = []
    songs_out = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        page = await ctx.new_page()

        print("=== VERIFYING MATCH VIDEOS ===")
        for item in MATCH_QUERIES:
            cands = list(item.get("seed_ids", []))
            yt_ids = await search_yt_candidates(page, item["query"])
            for vid in yt_ids:
                if vid not in cands:
                    cands.append(vid)

            verified = []
            for vid in cands:
                info = verify_oembed(vid)
                if info and title_matches(info["oembed_title"], item["must_have"]):
                    verified.append(info)
                    if len(verified) >= 2:
                        break
            matches_out.append(
                {
                    "key": item["key"],
                    "title_vi": item["title_vi"],
                    "category": item["category"],
                    "year": item["year"],
                    "venue": item["venue"],
                    "match_date": item["match_date"],
                    "match_comp": item["match_comp"],
                    "description": item["description"],
                    "search_query": item["query"],
                    "videos": verified,
                    "not_found_reason": None if verified else "Chưa tìm thấy video cho phép nhúng khớp chính xác qua YouTube oEmbed HTTP 200.",
                }
            )
            print(f"  [{len(verified)} vid] {item['title_vi'][:55]} -> {[v['youtube_id'] + ': ' + v['oembed_title'][:40] for v in verified]}")

        print("\n=== VERIFYING TRADITIONAL FAN SONGS ===")
        for s in SONG_QUERIES:
            yt_ids = await search_yt_candidates(page, s["query"])
            verified = []
            for vid in yt_ids:
                info = verify_oembed(vid)
                if info and title_matches(info["oembed_title"], s["must_have"]):
                    verified.append(info)
                    if len(verified) >= 2:
                        break
            songs_out.append(
                {
                    "id": s["id"],
                    "title": s["title"],
                    "author": s["author"],
                    "performer": s["performer"],
                    "description_vi": s["description_vi"],
                    "source_url": s["source_url"],
                    "search_query": s["query"],
                    "videos": verified,
                }
            )
            print(f"  [{len(verified)} vid] {s['title']} -> {[v['youtube_id'] + ': ' + v['oembed_title'][:45] for v in verified]}")

        await browser.close()

    with open(OUT_MEDIA, "w", encoding="utf-8") as f:
        json.dump({"matches": matches_out, "songs": songs_out}, f, ensure_ascii=False, indent=2)
    print(f"\nSaved verified media to {OUT_MEDIA}")


if __name__ == "__main__":
    asyncio.run(main())
