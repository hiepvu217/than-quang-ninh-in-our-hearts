import asyncio
import json
import os
import re
import unicodedata
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

PLAYERS_PATH = os.path.join("src", "data", "players.json")
RAW_TM_PATH = os.path.join("scripts", "raw_tm_squads_coaches.json")
RAW_WIKI_PATH = os.path.join("scripts", "raw_wiki_and_early_tm.json")
OUT_ENRICH = os.path.join("scripts", "raw_enrichment.json")

VPF_SEASONS = [
    (2016, 27949),
    (2017, 443),
    (2018, 441),
    (2019, 29624),
    (2020, 40721),
    (2021, 48808),
]


def slugify_vi(text: str) -> str:
    s = re.sub(r"\s*\(\d{4}\)$", "", text or "").strip()
    s = s.replace("đ", "d").replace("Đ", "D")
    n = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8")
    return re.sub(r"[^a-zA-Z0-9]+", "-", n).strip("-").lower()


def norm_key(text: str) -> str:
    return slugify_vi(text).replace("-", " ")


def is_valid_vpf_photo(url: str) -> bool:
    if not url:
        return False
    low = url.lower()
    if any(bad in low for bad in ("player_st.png", "default", "placeholder", "goal.png", "yellow_card", "red_card", "own_goal")):
        return False
    return "wp-content/uploads" in low


def upgrade_vpf_photo(url: str) -> str:
    # VPF uses WordPress -150x150 thumbnails; keep clean URL or full size
    # Note: Keep the exact verified URL from VPF (or full size if verified on player page)
    return url


def fetch_wiki_pageimages(lang: str, titles: list[str]) -> dict:
    photos = {}
    for i in range(0, len(titles), 30):
        batch = titles[i : i + 30]
        params = {
            "action": "query",
            "titles": "|".join(batch),
            "prop": "pageimages",
            "pithumbsize": "400",
            "redirects": "1",
            "format": "json",
        }
        url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "TQNDigitalMuseum/1.0 (historical archive)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.loads(r.read().decode("utf-8"))
            # Map normalized/redirected titles back
            redir_map = {}
            for rd in data.get("query", {}).get("redirects", []):
                redir_map[rd["to"]] = rd["from"]
            for pg in data.get("query", {}).get("pages", {}).values():
                thumb = pg.get("thumbnail", {}).get("source")
                t = pg.get("title", "")
                if thumb and not thumb.lower().endswith(".svg.png"):
                    photos[t] = thumb
                    if t in redir_map:
                        photos[redir_map[t]] = thumb
        except Exception as e:
            print(f"[WIKI IMG {lang} ERR]", e)
    return photos


async def scrape_vpf_rosters(context):
    vpf_rosters = {}
    page = await context.new_page()
    await page.route(
        "**/*",
        lambda route: route.abort()
        if route.request.resource_type in ("image", "media", "font", "stylesheet")
        else route.continue_(),
    )

    for yr, sid in VPF_SEASONS:
        url = f"https://vpf.vn/team/than-quang-ninh/?sid={sid}"
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await asyncio.sleep(1.5)
            soup = BeautifulSoup(await page.content(), "html.parser")
            main = soup.select_one("#main, .site-main, article, .joomsport_content") or soup
            ptable = None
            for t in main.select("table"):
                if len(t.select("a[href*='/player/']")) >= 3:
                    ptable = t
                    break
            rows_out = []
            if ptable:
                for tr in ptable.select("tr")[1:]:
                    tds = [td.get_text(" ", strip=True) for td in tr.select("td")]
                    if len(tds) < 6:
                        continue
                    a = tr.select_one("a[href*='/player/']")
                    p_url = a.get("href") if a else None
                    img = tr.select_one("img")
                    img_src = img.get("src") if img else None
                    photo = img_src if is_valid_vpf_photo(img_src) else None

                    def to_int(s):
                        d = re.sub(r"[^\d]", "", s or "")
                        return int(d) if d else None

                    rows_out.append(
                        {
                            "name": tds[0],
                            "position_vi": tds[1],
                            "shirt": to_int(tds[2]),
                            "height_cm": to_int(tds[3]),
                            "weight_kg": to_int(tds[4]),
                            "birth_raw": tds[5],
                            "goals": to_int(tds[6]) if len(tds) > 6 else None,
                            "yellow_cards": to_int(tds[8]) if len(tds) > 8 else None,
                            "red_cards": to_int(tds[9]) if len(tds) > 9 else None,
                            "photo_url": photo,
                            "vpf_url": p_url,
                        }
                    )
            vpf_rosters[str(yr)] = {"url": url, "players": rows_out}
            print(f"[VPF ROSTER {yr} (sid={sid})] {len(rows_out)} players (photos: {sum(1 for x in rows_out if x['photo_url'])})")
        except Exception as e:
            print(f"[VPF ROSTER {yr} ERR]", e)
            vpf_rosters[str(yr)] = {"url": url, "players": []}

    await page.close()
    return vpf_rosters


async def fetch_vpf_player_page(context, sem, key_name, slug, direct_url=None):
    async with sem:
        url = direct_url or f"https://vpf.vn/player/{slug}/"
        page = await context.new_page()
        try:
            await page.route(
                "**/*",
                lambda route: route.abort()
                if route.request.resource_type in ("image", "media", "font", "stylesheet")
                else route.continue_(),
            )
            resp = await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            if not resp or resp.status >= 400:
                return key_name, None
            await asyncio.sleep(0.5)
            soup = BeautifulSoup(await page.content(), "html.parser")
            main = soup.select_one("#main, .site-main, article, .joomsport_content") or soup

            # Portrait image inside main (.img-thumbnail.img-responsive)
            photo = None
            for img in main.select("img.img-thumbnail, img.wp-post-image, .jsplayer_photo img, img"):
                src = img.get("src") or ""
                cls = " ".join(img.get("class", []))
                if "emblInline" in cls or "sub-player-ico" in cls:
                    continue
                if is_valid_vpf_photo(src):
                    # Avoid club logos
                    if any(x in src.lower() for x in ("logo", "fc-", "bacninh", "cahcm", "hlht", "hnfc", "slna", "tcvt", "ninh_binh", "hagl", "haiphong", "thanh-hoa", "dong-nai")):
                        continue
                    photo = src
                    break

            # Also extract VPF career stats for Than Quảng Ninh (2018-2021)
            tqn_stats = []
            for t in main.select("table"):
                if "Than Quảng Ninh" not in t.get_text(" ", strip=True):
                    continue
                for tr in t.select("tr"):
                    cols = [c.get_text(" ", strip=True) for c in tr.select("td")]
                    if len(cols) >= 9 and "than quảng ninh" in cols[1].lower():
                        season_txt = cols[0]
                        if "v.league" not in season_txt.lower() and "vô địch quốc gia" not in season_txt.lower():
                            continue
                        ym = re.search(r"(20\d{2})", season_txt)
                        if not ym:
                            continue
                        yr = int(ym.group(1))
                        def ti(v):
                            d = re.sub(r"[^\d]", "", v or "")
                            return int(d) if d else 0
                        # cols: [0:Season, 1:Team, 2:MatchesPlayed, 3:LineUp, 4:Minutes, 5:SubIn, 6:SubOut, 7:Goals, 8:Yellow, 9:Red]
                        tqn_stats.append({
                            "season": yr,
                            "matches_played": ti(cols[2]),
                            "starts": ti(cols[3]),
                            "yellow_cards": ti(cols[8]) if len(cols) > 8 else None,
                            "red_cards": ti(cols[9]) if len(cols) > 9 else None,
                            "goals": ti(cols[7]) if len(cols) > 7 else None,
                        })

            return key_name, {"photo_url": photo, "vpf_url": url, "tqn_stats": tqn_stats}
        except Exception:
            return key_name, None
        finally:
            await page.close()


async def fetch_tm_player_photo(context, sem, key_name, tm_url):
    async with sem:
        page = await context.new_page()
        try:
            await page.route(
                "**/*",
                lambda route: route.abort()
                if route.request.resource_type in ("image", "media", "font", "stylesheet")
                else route.continue_(),
            )
            await page.goto(tm_url, wait_until="domcontentloaded", timeout=20000)
            await asyncio.sleep(0.8)
            soup = BeautifulSoup(await page.content(), "html.parser")
            img = soup.select_one("img.data-header__profile-image, .modal-trigger img, img[src*='portrait/header'], img[src*='portrait/big']")
            src = (img.get("src") or img.get("data-src") or "") if img else ""
            if src and "default.jpg" not in src and "portrait" in src:
                return key_name, src
            return key_name, None
        except Exception:
            return key_name, None
        finally:
            await page.close()


async def main():
    players = json.load(open(PLAYERS_PATH, encoding="utf-8"))
    wiki_raw = json.load(open(RAW_WIKI_PATH, encoding="utf-8"))

    # 1. Wikipedia batch pageimages (EN & VI) for players + coaches
    en_titles = [w["wiki_title"] for w in wiki_raw.get("wiki_players", [])] + [
        "Phan Thanh Hùng",
        "Phạm Như Thuần",
        "Đinh Cao Nghĩa",
    ]
    vi_titles = [p["full_name"] for p in players] + [
        "Phan Thanh Hùng",
        "Phạm Như Thuần",
        "Đinh Cao Nghĩa",
        "Hoàng Thọ",
    ]
    print("[*] Querying Wikipedia EN & VI pageimages...")
    wiki_en_imgs = fetch_wiki_pageimages("en", en_titles)
    wiki_vi_imgs = fetch_wiki_pageimages("vi", vi_titles)
    print(f"    -> Wiki EN photos: {len(wiki_en_imgs)}, Wiki VI photos: {len(wiki_vi_imgs)}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            locale="vi-VN",
        )

        # 2. Scrape VPF official rosters (2016-2021)
        vpf_rosters = await scrape_vpf_rosters(ctx)

        # Collect VPF player URLs from rosters
        vpf_url_by_norm = {}
        for yr, blk in vpf_rosters.items():
            for row in blk["players"]:
                if row.get("vpf_url"):
                    vpf_url_by_norm[norm_key(row["name"])] = row["vpf_url"]

        # 3. Visit VPF player pages concurrently for ALL players (to get full-res portrait + VPF stats!)
        print(f"[*] Fetching VPF player profile pages for {len(players)} players...")
        sem = asyncio.Semaphore(6)
        tasks = []
        for pl in players:
            nk = norm_key(pl["full_name"])
            direct = vpf_url_by_norm.get(nk)
            slug = slugify_vi(pl["full_name"])
            # Always query VPF if we have a direct URL OR if Vietnamese player (or foreign without photo)
            if direct or not pl["is_foreign"] or not pl.get("photo_url"):
                tasks.append(fetch_vpf_player_page(ctx, sem, pl["id"], slug, direct))

        vpf_profiles = {}
        res_list = await asyncio.gather(*tasks)
        for pid, data in res_list:
            if data and (data.get("photo_url") or data.get("tqn_stats")):
                vpf_profiles[pid] = data
        print(f"    -> VPF profiles found: {len(vpf_profiles)} (with photos: {sum(1 for v in vpf_profiles.values() if v.get('photo_url'))})")

        # 4. For remaining players still without photo (especially foreign players with TM URL), check TM profile page
        tm_tasks = []
        for pl in players:
            pid = pl["id"]
            has_vpf_photo = bool(vpf_profiles.get(pid, {}).get("photo_url"))
            has_existing = bool(pl.get("photo_url"))
            tm_url = pl.get("source", {}).get("source_url", "")
            if not has_vpf_photo and not has_existing and "transfermarkt.com" in tm_url and "/spieler/" in tm_url:
                tm_tasks.append(fetch_tm_player_photo(ctx, sem, pid, tm_url))

        print(f"[*] Checking Transfermarkt profile portraits for {len(tm_tasks)} remaining players...")
        tm_profile_photos = {}
        if tm_tasks:
            tm_res = await asyncio.gather(*tm_tasks)
            for pid, src in tm_res:
                if src:
                    tm_profile_photos[pid] = src
        print(f"    -> Extra TM portraits found: {len(tm_profile_photos)}")

        await browser.close()

    out = {
        "vpf_rosters": vpf_rosters,
        "vpf_profiles": vpf_profiles,
        "tm_profile_photos": tm_profile_photos,
        "wiki_en_imgs": wiki_en_imgs,
        "wiki_vi_imgs": wiki_vi_imgs,
    }
    with open(OUT_ENRICH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nSaved enrichment data to {OUT_ENRICH}")


if __name__ == "__main__":
    asyncio.run(main())
