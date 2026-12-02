import json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup

TARGETS = [
    ("nguyen-van-hau", "https://vpf.vn/player/nguyen-van-hau/", "1984-02-07"),
    ("hoang-tuan-anh", "https://vpf.vn/player/hoang-tuan-anh/", "1987-09-20"),
    ("nguyen-huu-khoi", "https://vpf.vn/player/nguyen-huu-khoi/", "1991-04-01"),
    ("nguyen-van-viet", "https://vpf.vn/player/nguyen-van-viet/", "1989-12-08"),
    ("tran-trung-hieu", "https://vpf.vn/player/tran-trung-hieu/", "1993-02-02"),
    ("le-tuan-tu", "https://vpf.vn/player/le-tuan-tu-2/", "1993-09-12"),
    ("pham-trung-hieu", "https://vpf.vn/player/pham-trung-hieu/", "1998-09-02"),
    ("le-ngoc-bao", "https://vpf.vn/player/le-ngoc-bao/", "1998-03-29"),
    ("bui-tien-dung", "https://vpf.vn/player/bui-tien-dung/", "1998-11-23"),
    ("vu-viet-trieu", "https://vpf.vn/player/vu-viet-trieu/", "1997-02-23"),
]


def fetch_one(item):
    pid, url, exp_dob = item
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0 Safari/537.36"})
        with urllib.request.urlopen(req, timeout=12) as r:
            html = r.read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        main_el = soup.select_one("#main, .site-main, article, .joomsport_content") or soup
        txt = main_el.get_text(" ", strip=True)
        dob_m = re.search(r"\b(\d{2}-\d{2}-(?:19|20)\d{2})\b", txt)
        vpf_dob = None
        if dob_m:
            pts = dob_m.group(1).split("-")
            vpf_dob = f"{pts[2]}-{pts[1]}-{pts[0]}"
        tqn_rows = []
        for tr in main_el.select("table tr"):
            rt = tr.get_text(" | ", strip=True)
            if "than quảng ninh" in rt.lower():
                tqn_rows.append(rt[:95])
        return {"pid": pid, "exp": exp_dob, "vpf": vpf_dob, "tqn_rows": tqn_rows[:3]}
    except Exception as e:
        return {"pid": pid, "exp": exp_dob, "err": str(e)}


with ThreadPoolExecutor(max_workers=5) as ex:
    res = list(ex.map(fetch_one, TARGETS))

for r in res:
    print(json.dumps(r, ensure_ascii=False), flush=True)

# Check PVF coach Hoàng Thọ
try:
    req = urllib.request.Request("https://pvf.com.vn/huan-luyen-vien-hoang-tho/", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        ps = BeautifulSoup(resp.read().decode("utf-8", errors="ignore"), "html.parser")
    imgs = [i.get("src") for i in ps.select("img") if i.get("src") and "wp-content/uploads" in i.get("src") and not i.get("src").endswith(".svg")]
    print("PVF HOANG THO:", imgs[:4], flush=True)
except Exception as e:
    print("PVF ERR:", e, flush=True)
