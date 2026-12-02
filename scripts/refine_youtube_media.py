import asyncio
import json
import os
import re
import urllib.parse
import urllib.request
from playwright.async_api import async_playwright

MEDIA_PATH = os.path.join("scripts", "raw_media_verified.json")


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


async def search_yt(page, query: str):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
    await page.goto(url, wait_until="domcontentloaded", timeout=25000)
    await asyncio.sleep(1.8)
    html = await page.content()
    ids = []
    seen = set()
    for m in re.finditer(r'"videoId"\s*:\s*"([a-zA-Z0-9_-]{11})"', html):
        vid = m.group(1)
        if vid not in seen:
            seen.add(vid)
            ids.append(vid)
            if len(ids) >= 15:
                break
    return ids


async def main():
    queries = {
        "cup_2016_leg2": "Hà Nội T&T Than Quảng Ninh chung kết lượt về cúp quốc gia 2016",
        "vl_2019_4_2": "Than Quảng Ninh 4-2 Hà Nội FC vòng 26",
        "cup_2020_3_2": "Than Quảng Ninh 3-2 Hồng Lĩnh Hà Tĩnh tứ kết cúp quốc gia 2020",
        "vl_2021_binh_dinh": "Bình Định 1-1 Than Quảng Ninh Highlights Next Sports",
        "tqn_official_fans": "Than Quang Ninh Official CĐV Cẩm Phả",
        "tqn_2021_farewell": "Than Quảng Ninh giải thể dừng hoạt động 2021",
        "vl_2018_5_1": "Than Quảng Ninh 5-1 Cần Thơ V.League 2018",
    }
    out = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        page = await ctx.new_page()
        for k, q in queries.items():
            ids = await search_yt(page, q)
            items = []
            for vid in ids:
                info = verify_oembed(vid)
                if info:
                    items.append(info)
                if len(items) >= 6:
                    break
            out[k] = items
            print(f"\n=== {k} ===")
            for it in items:
                print(f"  {it['youtube_id']} | {it['author_name']:<26} | {it['oembed_title']}")
        await browser.close()

    with open("scripts/raw_media_refined_candidates.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    asyncio.run(main())
