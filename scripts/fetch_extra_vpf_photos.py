import asyncio
import json
import os
import re
import urllib.parse
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

PLAYERS_PATH = os.path.join("src", "data", "players.json")
ENRICH_PATH = os.path.join("scripts", "raw_enrichment.json")

# Aliases from VPF roster names to players.json IDs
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


def is_valid_photo(src: str) -> bool:
    if not src:
        return False
    low = src.lower()
    if any(b in low for b in ("player_st.png", "default", "placeholder", "goal.png", "yellow_card", "red_card", "own_goal", "logo", "bacninh", "cahcm", "hlht", "hnfc", "slna", "tcvt", "ninh_binh", "hagl", "haiphong", "thanh-hoa", "dong-nai", "shb-da-nang", "the-cong", "viettel")):
        return False
    return "wp-content/uploads" in low


async def search_vpf_photo(ctx, sem, key, query_name, direct_url=None):
    async with sem:
        page = await ctx.new_page()
        try:
            await page.route(
                "**/*",
                lambda route: route.abort()
                if route.request.resource_type in ("image", "media", "font", "stylesheet")
                else route.continue_(),
            )
            target_url = direct_url
            if not target_url:
                surl = f"https://vpf.vn/?s={urllib.parse.quote(query_name)}"
                await page.goto(surl, wait_until="domcontentloaded", timeout=18000)
                await asyncio.sleep(0.6)
                ssoup = BeautifulSoup(await page.content(), "html.parser")
                main = ssoup.select_one("#main, .site-main, .td-ss-main-content") or ssoup
                for a in main.select("a[href*='/player/']"):
                    href = a.get("href", "")
                    if "/player/" in href:
                        target_url = href
                        break
            if not target_url:
                return key, None

            await page.goto(target_url, wait_until="domcontentloaded", timeout=18000)
            await asyncio.sleep(0.5)
            psoup = BeautifulSoup(await page.content(), "html.parser")
            main = psoup.select_one("#main, .site-main, article, .joomsport_content") or psoup
            for img in main.select("img.img-thumbnail, img.wp-post-image, .jsplayer_photo img"):
                src = img.get("src") or ""
                cls = " ".join(img.get("class", []))
                if "emblInline" in cls or "sub-player-ico" in cls:
                    continue
                if is_valid_photo(src):
                    return key, {"photo_url": src, "vpf_url": target_url}
            return key, None
        except Exception:
            return key, None
        finally:
            await page.close()


async def main():
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    enr = json.load(open(ENRICH_PATH, encoding="utf-8"))

    # Collect direct VPF URLs for aliased players from vpf_rosters
    alias_vpf_urls = {}
    for yr, blk in enr["vpf_rosters"].items():
        for r in blk["players"]:
            nm = r["name"]
            if nm in VPF_ALIAS_TO_ID and r.get("vpf_url"):
                alias_vpf_urls[VPF_ALIAS_TO_ID[nm]] = r["vpf_url"]
            elif nm in ("Bạch Đăng Khoa", "Trần Trung Hiếu") and r.get("vpf_url"):
                alias_vpf_urls[nm] = r["vpf_url"]

    # Find players who STILL don't have a photo from TM, VPF profiles, Wiki EN, or Wiki VI
    missing = []
    for p in players:
        pid = p["id"]
        fn = p["full_name"]
        has_any = (
            bool(p.get("photo_url"))
            or bool(enr["vpf_profiles"].get(pid, {}).get("photo_url"))
            or bool(enr["tm_profile_photos"].get(pid))
            or bool(enr["wiki_en_imgs"].get(fn))
            or bool(enr["wiki_vi_imgs"].get(fn))
        )
        if not has_any or pid in alias_vpf_urls:
            missing.append((pid, fn, alias_vpf_urls.get(pid)))

    # Add the 2 new VPF players
    for extra_nm in ("Bạch Đăng Khoa", "Trần Trung Hiếu"):
        if extra_nm in alias_vpf_urls:
            missing.append((extra_nm, extra_nm, alias_vpf_urls[extra_nm]))

    print(f"[*] Searching VPF.vn for {len(missing)} remaining/aliased players...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        sem = asyncio.Semaphore(6)
        tasks = [search_vpf_photo(ctx, sem, pid, fn, durl) for pid, fn, durl in missing]
        results = await asyncio.gather(*tasks)
        await browser.close()

    found = 0
    extra_vpf = enr.get("vpf_extra_photos", {})
    for k, val in results:
        if val and val.get("photo_url"):
            extra_vpf[k] = val
            found += 1
    enr["vpf_extra_photos"] = extra_vpf
    with open(ENRICH_PATH, "w", encoding="utf-8") as f:
        json.dump(enr, f, ensure_ascii=False, indent=2)
    print(f"[*] Found {found} additional high-res VPF portraits! Saved to {ENRICH_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
