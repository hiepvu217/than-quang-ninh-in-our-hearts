import asyncio
import json
import os
import re
import urllib.parse
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

PLAYERS_PATH = os.path.join("src", "data", "players.json")
ENRICH_PATH = os.path.join("scripts", "raw_enrichment.json")
OUT_PHOTO_AUDIT = os.path.join("scripts", "photo_audit_results.json")

VPF_DOBS_TO_CHECK = [
    "nguyen-anh-tuan",
    "nguyen-van-son",
    "nguyen-van-tam",
    "tran-trung-hieu",
    "bach-dang-khoa",
    "nguyen-hong-phong",
    "nguyen-van-hau",
    "nguyen-the-hung",
    "hoang-danh-ngoc",
    "hoang-tuan-anh",
    "bui-ngoc-long",
    "le-tuan-tu",
    "pham-trung-hieu",
    "vu-hong-quan",
    "doan-van-quy",
    "nguyen-huu-khoi",
    "dang-quang-huy",
    "nguyen-van-viet",
    "le-ngoc-bao",
    "nguyen-hai-long",
    "bui-tien-dung",
    "nguyen-hoai-anh",
    "doan-anh-viet",
    "dao-duy-khanh",
    "phan-minh-thanh",
    "vu-viet-trieu",
    "phan-dinh-vu-hai",
]


async def check_vpf_player(ctx, sem, pid, url, expected_dob, expected_name):
    async with sem:
        page = await ctx.new_page()
        try:
            await page.route(
                "**/*",
                lambda r: r.abort() if r.request.resource_type in ("image", "media", "font", "stylesheet") else r.continue_(),
            )
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            await asyncio.sleep(0.5)
            soup = BeautifulSoup(await page.content(), "html.parser")
            main = soup.select_one("#main, .site-main, article, .joomsport_content") or soup
            txt = main.get_text(" ", strip=True)

            # Look for DOB patterns like dd-mm-yyyy or dd/mm/yyyy
            dob_m = re.search(r"(?:Ngày sinh|Birth|Sinh ngày|Năm sinh)[^0-9]{0,20}(\d{2}[-/]\d{2}[-/]\d{4})", txt, re.I)
            if not dob_m:
                dob_m = re.search(r"\b(\d{2}-\d{2}-(?:19|20)\d{2})\b", txt)
            vpf_dob = None
            if dob_m:
                parts = re.split(r"[-/]", dob_m.group(1))
                vpf_dob = f"{parts[2]}-{parts[1]}-{parts[0]}"

            has_tqn = "than quảng ninh" in txt.lower()
            # Check portrait url on page
            portrait = None
            for img in main.select("img.img-thumbnail, img.wp-post-image, .jsplayer_photo img"):
                src = img.get("src") or ""
                cls = " ".join(img.get("class", []))
                if "emblInline" in cls or "sub-player-ico" in cls:
                    continue
                if "wp-content/uploads" in src and "player_st.png" not in src:
                    portrait = src
                    break

            dob_match = None
            if expected_dob and vpf_dob:
                dob_match = (expected_dob == vpf_dob)

            return pid, {
                "name": expected_name,
                "url": url,
                "expected_dob": expected_dob,
                "vpf_dob": vpf_dob,
                "dob_match": dob_match,
                "has_tqn": has_tqn,
                "portrait": portrait,
            }
        except Exception as e:
            return pid, {"name": expected_name, "url": url, "error": str(e)}
        finally:
            await page.close()


async def try_find_coach_and_missing_photos(ctx):
    results = {"coaches": {}, "missing_players": {}}
    page = await ctx.new_page()

    # Check PVF.com.vn for Coach Hoàng Thọ
    try:
        await page.goto("https://www.pvf.com.vn/?s=Ho%C3%A0ng+Th%E1%BB%8D", wait_until="domcontentloaded", timeout=20000)
        await asyncio.sleep(1.5)
        soup = BeautifulSoup(await page.content(), "html.parser")
        links = [a.get("href") for a in soup.select("a[href]") if "hoang-tho" in (a.get("href") or "").lower()]
        results["coaches"]["hoang_tho_pvf_links"] = links[:3]
        if links:
            await page.goto(links[0], wait_until="domcontentloaded", timeout=20000)
            await asyncio.sleep(1.2)
            psoup = BeautifulSoup(await page.content(), "html.parser")
            imgs = [i.get("src") for i in psoup.select("article img, .entry-content img, .post-thumbnail img") if i.get("src") and not "logo" in i.get("src").lower()]
            results["coaches"]["hoang_tho_imgs"] = imgs[:4]
    except Exception as e:
        results["coaches"]["hoang_tho_err"] = str(e)

    # Check VPF for Kizito Trung Hiếu / Trương Văn Huy / Nguyễn Văn Điều / Hoàng Văn Hưng / Nguyễn Minh Phong / Phạm Như Thuần
    for key, q in [
        ("geoffrey-kizito", "Kizito Trung Hiếu"),
        ("truong-van-huy", "Trương Văn Huy"),
        ("nguyen-van-ieu", "Nguyễn Văn Điều"),
        ("hoang-van-hung", "Hoàng Văn Hưng"),
        ("nguyen-minh-phong", "Nguyễn Minh Phong"),
        ("nguyen-van-phong", "Nguyễn Văn Phong"),
        ("ngo-uc-thang", "Ngô Đức Thắng"),
        ("vu-thanh-tung", "Vũ Thanh Tùng"),
        ("nguyen-xuan-quyet", "Nguyễn Xuân Quyết"),
    ]:
        try:
            await page.goto(f"https://vpf.vn/?s={urllib.parse.quote(q)}", wait_until="domcontentloaded", timeout=18000)
            await asyncio.sleep(0.8)
            soup = BeautifulSoup(await page.content(), "html.parser")
            main = soup.select_one("#main, .site-main, .td-ss-main-content") or soup
            pl_links = [a.get("href") for a in main.select("a[href*='/player/']")]
            if pl_links:
                await page.goto(pl_links[0], wait_until="domcontentloaded", timeout=18000)
                await asyncio.sleep(0.6)
                psoup = BeautifulSoup(await page.content(), "html.parser")
                pmain = psoup.select_one("#main, .site-main, article, .joomsport_content") or psoup
                ptxt = pmain.get_text(" ", strip=True)
                has_tqn = "than quảng ninh" in ptxt.lower()
                dob_m = re.search(r"\b(\d{2}-\d{2}-(?:19|20)\d{2})\b", ptxt)
                vpf_dob = None
                if dob_m:
                    pts = dob_m.group(1).split("-")
                    vpf_dob = f"{pts[2]}-{pts[1]}-{pts[0]}"
                portrait = None
                for img in pmain.select("img.img-thumbnail, img.wp-post-image, .jsplayer_photo img"):
                    src = img.get("src") or ""
                    cls = " ".join(img.get("class", []))
                    if "emblInline" in cls or "sub-player-ico" in cls:
                        continue
                    if "wp-content/uploads" in src and "player_st.png" not in src:
                        portrait = src
                        break
                results["missing_players"][key] = {
                    "url": pl_links[0],
                    "has_tqn": has_tqn,
                    "vpf_dob": vpf_dob,
                    "portrait": portrait,
                }
        except Exception as e:
            results["missing_players"][key] = {"err": str(e)}

    await page.close()
    return results


async def main():
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    enr = json.load(open(ENRICH_PATH, encoding="utf-8"))
    by_id = {p["id"]: p for p in players}

    print("wiki_en_imgs Quang Hai 1985:", enr.get("wiki_en_imgs", {}).get("Nguyễn Quang Hải (footballer, born 1985)"))

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )
        sem = asyncio.Semaphore(5)
        tasks = []
        for pid in VPF_DOBS_TO_CHECK:
            pl = by_id.get(pid)
            if not pl:
                continue
            vpf_url = (
                enr.get("vpf_profiles", {}).get(pid, {}).get("vpf_url")
                or enr.get("vpf_extra_photos", {}).get(pid, {}).get("vpf_url")
            )
            if not vpf_url:
                # Try slug guess
                vpf_url = f"https://vpf.vn/player/{pid}/"
            tasks.append(check_vpf_player(ctx, sem, pid, vpf_url, pl.get("birth_date"), pl["full_name"]))

        checked = await asyncio.gather(*tasks)
        extra = await try_find_coach_and_missing_photos(ctx)
        await browser.close()

    dob_audit = {}
    print("\n=== VPF DOB CROSS-CHECK ===")
    for pid, res in checked:
        dob_audit[pid] = res
        flag = ""
        if res.get("dob_match") is False:
            flag = " <-- [MISMATCH! WRONG PERSON!]"
        elif not res.get("has_tqn") and res.get("portrait"):
            flag = " <-- [NO TQN IN VPF HISTORY!]"
        print(f"  {pid:<22} | exp:{str(res.get('expected_dob')):<10} | vpf:{str(res.get('vpf_dob')):<10} | tqn:{str(res.get('has_tqn')):<5} | match:{res.get('dob_match')}{flag}")

    print("\n=== EXTRA COACH & MISSING PLAYER SEARCH ===")
    print(json.dumps(extra, ensure_ascii=False, indent=2))

    out = {"dob_audit": dob_audit, "extra": extra}
    with open(OUT_PHOTO_AUDIT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    asyncio.run(main())
