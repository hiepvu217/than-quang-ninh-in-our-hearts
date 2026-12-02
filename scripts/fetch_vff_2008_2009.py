import concurrent.futures
import html
import json
import re
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

OUT_PATH = Path("scripts/raw_vff_2008_2009.json")

CANONICAL_URLS = [
    "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-anpha-petrol-2008/",
    "https://vff.org.vn/ket-qua-vong-26-giai-hnqg-anpha-petrol-2008/",
    "https://vff.org.vn/tong-hop-so-lieu-chuyen-mon-giai-hnqg-cup-sino-2009/",
    "https://vff.org.vn/so-lieu-chuyen-mon-truoc-vong-26-giai-hnqg-cup-sino-2009/",
]

SEARCH_QUERIES = [
    "Anpha Petrol 2008",
    "Cúp Sino 2009",
    "Than Quảng Ninh 2008",
    "Than Quảng Ninh 2009",
    "Than Q.Ninh 2008",
    "Than Q.Ninh 2009",
]

# Club labels strictly belonging to Than Quảng Ninh
TQN_LABEL_RE = re.compile(
    r"^(?:CLB\s+)?(?:Than\s*Quảng\s*Ninh|Than\s*Q\.?\s*Ninh|Than\s*QN|T\.?\s*Quảng\s*Ninh|T\.?\s*QN)\s*:?$",
    re.I,
)
TQN_INLINE_RE = re.compile(
    r"(?:CLB\s+)?(?:Than\s*Quảng\s*Ninh|Than\s*Q\.?\s*Ninh|Than\s*QN|T\.?\s*Quảng\s*Ninh|T\.?\s*QN)\s*:",
    re.I,
)

# Stop markers indicating another club, section, referee/supervisor block, or article footer
STOP_LINE_RE = re.compile(
    r"^(?:"
    r"An\s*Đô|Anđô|TN[\s\-]*TB|STN|Quảng\s*Ngãi|XM\s*Vinakansai|XM\s*The\s*Vissai|Vissai|Ninh\s*Bình|"
    r"GTC\s*Tây\s*Ninh|XM\s*Fico\s*Tây\s*Ninh|Tây\s*Ninh|Đồng\s*Nai|CS\s*Đồng\s*Tháp|Cao\s*su\s*Đồng\s*Tháp|"
    r"Huda\s*Huế|H\.?\s*Huế|SHS\s*Tiền\s*Giang|TPK\s*Tiền\s*Giang|Tiền\s*Giang|Hancofood\s*Cần\s*Thơ|TP\.?\s*Cần\s*Thơ|Cần\s*Thơ|"
    r"Quân\s*khu|QK\s*[457]|T\s*&\s*T\s*Hà\s*Nội|TT\s*Hà\s*Nội|Hòa\s*Phát|Hoà\s*Phát|HPHN|"
    r"Bình\s*Định|Hà\s*Nội\s*ACB|Sài\s*Gòn\s*United|SG\s*United|NHS\s*Quảng\s*Nam|Quảng\s*Nam|"
    r"Quảng\s*Ninh\b(?<!Than\sQuảng\sNinh)|"  # caution
    r"Giám\s*sát|Trọng\s*tài|Các\s*trợ\s*lý|Trợ\s*lý|Khán\s*giả|Sân\s|>>|>>|Cầu\s*thủ\s*(?:ghi|đá\s*phản)|"
    r"DANH\s*SÁCH|Lịch\s*thi\s*đấu|Bảng\s*xếp\s*hạng|Xếp\s*hạng|Tin\s*liên\s*quan|Nguồn\b|Thẻ\s*(?:vàng|đỏ)|Bàn\s*thắng"
    r")",
    re.I,
)

OTHER_CLUB_HEADER_RE = re.compile(
    r"^(?:"
    r"An\s*Đô(?:\s+G\.?)?\s*An\s*Giang|Anđô\s*G\.?\s*An\s*Giang|A\.?\s*Giang|An\s*Giang|"
    r"TN[\s\-]*TB[\s\-]*Q(?:uảng)?\.?\s*Ngãi|STN\s*Quảng\s*Ngãi|Quảng\s*Ngãi|"
    r"XM\s*Vinakansai\s*NB|XM\s*The\s*Vissai\s*Ninh\s*Bình|Vissai\s*NB|Ninh\s*Bình|"
    r"GTC\.?\s*Tây\s*Ninh|XM\s*Fico\s*Tây\s*Ninh|Tây\s*Ninh|"
    r"Đồng\s*Nai\s*Berjaya|Đ\.?\s*Nai|"
    r"C\.?S\.?\s*Đồng\s*Tháp|Cao\s*Su\s*Đồng\s*Tháp|Đ\.?\s*Tháp|"
    r"Huda\s*Huế|H\.?\s*Huế|Huế|"
    r"SHS\s*Tiền\s*Giang|TPK\s*Tiền\s*Giang|T\.?\s*Giang|"
    r"Hancofood\s*Cần\s*Thơ|TP\.?\s*Cần\s*Thơ|C\.?\s*Thơ|"
    r"Quân\s*khu\s*[457]|QK\s*[457]|"
    r"T\s*&\s*T\s*Hà\s*Nội|T&T\s*HN|TT\s*Hà\s*Nội|"
    r"H[oò]a\s*Phát\s*(?:HN|Hà\s*Nội)?|HPHN|"
    r"(?:SQC\s*)?Bình\s*Định|Hà\s*Nội\s*ACB|HN\.?\s*ACB|"
    r"Sài\s*Gòn\s*United|SG\.?\s*United|"
    r"NHS\s*Quảng\s*Nam|Q\.?\s*Nam|"
    r"Giám\s*sát.*|Trọng\s*tài.*|Các\s*trợ\s*lý.*|Trợ\s*lý.*|Khán\s*giả.*|"
    r"Sân\s+.*|Lịch\s*thi\s*đấu.*|Tin\s*liên\s*quan.*|Nguồn\b.*"
    r")\s*:?$",
    re.I,
)


def fetch(url):
    res = subprocess.run(
        ["curl.exe", "-sL", "--connect-timeout", "8", "--max-time", "15", url],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    return res.stdout or ""


def strip_to_lines(raw_html):
    # Narrow down to article content if possible
    body = raw_html
    m = re.search(r'<div[^>]+class="[^"]*(?:entry-content|post-content|td-post-content|single-content|article-content)[^"]*"[^>]*>(.*)', body, re.S | re.I)
    if m:
        body = m.group(1)
    # Cut footer/related news
    for marker in ("Tin liên quan", "fb-comments", "post-tags", "sharedaddy", "related-posts"):
        idx = body.find(marker)
        if idx != -1:
            body = body[:idx]
    # Remove scripts and styles
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    # Replace block tags with newlines, keep inline tags tight so player names split across spans join cleanly
    body = re.sub(r"</?(?:p|div|tr|li|h[1-6]|br|hr|table|tbody|thead|td|th|ul|ol|blockquote)[^>]*>", "\n", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    body = html.unescape(body)
    lines = [re.sub(r"\s+", " ", l).strip() for l in body.splitlines()]
    return [l for l in lines if l]


def extract_title(raw_html):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", raw_html, re.S | re.I)
    if not m:
        m = re.search(r"<title>(.*?)</title>", raw_html, re.S | re.I)
    if not m:
        return ""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip()


def discover_urls():
    urls = set(CANONICAL_URLS)
    for q in SEARCH_QUERIES:
        encoded = quote(q)
        q_count = 0
        for page in range(1, 10):
            search_url = (
                f"https://vff.org.vn/?s={encoded}"
                if page == 1
                else f"https://vff.org.vn/page/{page}/?s={encoded}"
            )
            page_html = fetch(search_url)
            time.sleep(0.1)
            if not page_html or "Không tìm thấy" in page_html or "<title>Page not found" in page_html:
                break
            links = re.findall(r'href="(https://vff\.org\.vn/[a-z0-9-]+/)"', page_html, re.I)
            relevant_found = 0
            for u in links:
                ul = u.lower()
                if any(bad in ul for bad in ("/category/", "/tag/", "/page/", "/author/", "/wp-", "/feed/")):
                    continue
                if any(k in ul for k in ("2008", "2009", "anpha-petrol", "cup-sino")):
                    if u not in urls:
                        q_count += 1
                    urls.add(u)
                    relevant_found += 1
                elif "than-quang-ninh" in ul and any(k in ul for k in ("08", "09", "hang-nhat", "hnqg")):
                    if u not in urls:
                        q_count += 1
                    urls.add(u)
                    relevant_found += 1
            if relevant_found == 0:
                break
        print(f"  Query '{q}': +{q_count} URLs (total {len(urls)})", flush=True)
    return sorted(urls)


def classify_year(url, title):
    u = url.lower()
    t = title.lower()
    if "2009" in u or "cup-sino-2009" in u or "sino 2009" in t or "2009" in t:
        if "2008" not in u and "anpha" not in u:
            return 2009
        # Edge case: e.g., mentions 2009 in 2008 title? Usually Sino is 2009
        if "cup-sino-2009" in u or "sino 2009" in t:
            return 2009
    if "2008" in u or "anpha-petrol" in u or "anpha petrol" in t or "2008" in t:
        return 2008
    return None


def parse_tqn_spans(lines):
    """Extract text spans strictly attributable to Than Quảng Ninh."""
    spans = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        # Case 1: Line has inline `Than Q.Ninh:` / `Than Quảng Ninh:` prefix
        m_inline = TQN_INLINE_RE.search(line)
        if m_inline:
            after = line[m_inline.end():].strip()
            # Check if another club colon appears later on the SAME line!
            # Collect subsequent continuation lines if `after` is empty or partial, stopping at any stop header
            chunk = [after] if after else []
            j = i + 1
            while j < n and j <= i + 8:
                nxt = lines[j]
                if OTHER_CLUB_HEADER_RE.match(nxt) or STOP_LINE_RE.match(nxt) or TQN_INLINE_RE.search(nxt):
                    break
                # Also stop if another club name + ":" appears on nxt
                if re.search(r"(?:An\s*Đô|Anđô|Quảng\s*Ngãi|Ninh\s*Bình|Tây\s*Ninh|Đồng\s*Nai|Đồng\s*Tháp|Huế|Tiền\s*Giang|Cần\s*Thơ|QK[457]|Quân\s*khu|Hà\s*Nội|Hòa\s*Phát|Hoà\s*Phát|Bình\s*Định|Sài\s*Gòn|Quảng\s*Nam)\s*:", nxt, re.I):
                    break
                # Stop if line looks like match header `Sân ...:` or scorecard `2-1` or `15h30`
                if re.match(r"^(?:\*?\s*Sân\b|\d+\s*[-–]\s*\d+$|\d+h\d+$)", nxt, re.I):
                    break
                # Stop if we are inside a standings table row (line is purely numbers after club name)
                if re.match(r"^\d+$", nxt) and (not chunk or re.match(r"^\d+$", chunk[-1])):
                    break
                chunk.append(nxt)
                j += 1
            joined = " ".join(c for c in chunk if c).strip()
            # Truncate joined if another club colon leaked mid-line
            m_other_col = re.search(
                r"\b(?:An\s*Đô(?:\s+G\.?)?\s*An\s*Giang|Anđô\s*G\.?\s*An\s*Giang|TN[\s\-]*TB[\s\-]*Q(?:uảng)?\.?\s*Ngãi|STN\s*Quảng\s*Ngãi|XM\s*Vinakansai\s*NB|XM\s*The\s*Vissai\s*Ninh\s*Bình|GTC\.?\s*Tây\s*Ninh|XM\s*Fico\s*Tây\s*Ninh|Đồng\s*Nai\s*Berjaya|C\.?S\.?\s*Đồng\s*Tháp|Cao\s*Su\s*Đồng\s*Tháp|Huda\s*Huế|SHS\s*Tiền\s*Giang|TPK\s*Tiền\s*Giang|Hancofood\s*Cần\s*Thơ|TP\.?\s*Cần\s*Thơ|Quân\s*khu\s*[457]|QK[457]|T\s*&\s*T\s*Hà\s*Nội|TT\s*Hà\s*Nội|H[oò]a\s*Phát\s*(?:HN|Hà\s*Nội)?|HPHN|SQC\s*Bình\s*Định|Bình\s*Định|Hà\s*Nội\s*ACB|Sài\s*Gòn\s*United|NHS\s*Quảng\s*Nam)\s*:",
                joined,
                re.I,
            )
            if m_other_col:
                joined = joined[:m_other_col.start()].strip()
            if joined and not re.match(r"^[\d\s\-–+.]+$", joined):
                # Ignore scoreline like `GTC Tây Ninh: 1-0` or schedule lines
                spans.append(joined)
            i = j
            continue
        # Case 2: Discipline or prose sentence explicitly mentioning Than Quảng Ninh + cầu thủ
        if re.search(r"CLB\s+Than\s*(?:Quảng\s*Ninh|Q\.?\s*Ninh)", line, re.I) and ("cầu thủ" in line.lower() or "(" in line):
            spans.append(line)
        i += 1
    return spans


# Match player tokens like `Olaley S.Kayole (19)` or `Nguyễn Mạnh Tuấn Anh (24)` or `Lê Quang Long (21)`
PLAYER_NUM_RE = re.compile(
    r"([A-ZÀ-Ỹ][A-Za-zÀ-ỹĐđ.\s'’-]{1,42}?)\s*\(\s*(\d{1,2})\s*(?:[-–,].*?)?\)"
)

# Tokens that are NOT player names
NON_PLAYER_RE = re.compile(
    r"^(?:ngày|vòng|phút|sân|clb|đội|trận|bảng|giải|kỷ luật|tổng|thẻ|bàn|xem|nguồn|từ|sau|vì|do|bởi|tại)$",
    re.I,
)


def extract_players_from_span(span_text):
    found = []
    for m in PLAYER_NUM_RE.finditer(span_text):
        raw_name = re.sub(r"^[\s,;:\-–•]+", "", m.group(1)).strip()
        # Trim leading minute/context artifacts like `88' ` or `13' ` or `thành viên `
        raw_name = re.sub(r"^(?:\d+[′'’]?\+?\s*[,;]?\s*)+", "", raw_name).strip()
        raw_name = re.sub(r"^(?:cầu\s*thủ|thẻ\s*vàng|thẻ\s*đỏ|ghi\s*bàn|phản\s*lưới\s*nhà|và)\s+", "", raw_name, flags=re.I).strip()
        num = int(m.group(2))
        if not raw_name or len(raw_name) < 3 or NON_PLAYER_RE.match(raw_name):
            continue
        if re.search(r"\d", raw_name):
            continue
        # Skip referee/club abbreviations that sometimes look like `2-1` etc.
        if raw_name.lower().startswith(("than ", "t.qn", "t.quảng", "an đô", "tây ninh", "đồng ", "quảng ", "hà nội", "bình ", "tiền ", "cần ", "huế", "quân ")):
            continue
        found.append((raw_name, num))
    return found


def main():
    print("Discovering VFF 2008 & 2009 URLs...")
    urls = discover_urls()
    print(f"Discovered {len(urls)} candidate archive URLs.")

    articles = []
    by_year_players = {2008: defaultdict(lambda: {"names": defaultdict(int), "urls": set(), "snippets": []}),
                       2009: defaultdict(lambda: {"names": defaultdict(int), "urls": set(), "snippets": []})}

    standings_2009_r26 = None

    print(f"Fetching {len(urls)} article pages with 6 workers...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        html_results = list(ex.map(fetch, urls))

    for url, raw_html in zip(urls, html_results):
        if not raw_html:
            continue
        title = extract_title(raw_html)
        yr = classify_year(url, title)
        if yr not in (2008, 2009):
            continue
        lines = strip_to_lines(raw_html)
        spans = parse_tqn_spans(lines)

        # Capture 2009 R26 standings if this is V26 2009 result
        if yr == 2009 and ("vong-26" in url or "ket-qua-vong-26" in url or "bảng xếp hạng" in "\n".join(lines).lower()):
            for k, l in enumerate(lines):
                if "Than Quảng Ninh" in l and k > len(lines) // 2:
                    window = lines[max(0, k - 1):min(len(lines), k + 14)]
                    if not standings_2009_r26:
                        standings_2009_r26 = {"url": url, "title": title, "window": window}

        extracted = []
        for sp in spans:
            pts = extract_players_from_span(sp)
            for nm, num in pts:
                extracted.append({"name": nm, "num": num, "snippet": sp[:180]})
                rec = by_year_players[yr][num]
                rec["names"][nm] += 1
                rec["urls"].add(url)
                if len(rec["snippets"]) < 4:
                    rec["snippets"].append(f"[{url.split('/')[-2]}] {sp[:160]}")

        articles.append({
            "year": yr,
            "url": url,
            "title": title,
            "spans": spans,
            "players_found": extracted,
        })

    # Convert sets for JSON serialization
    serializable_summary = {}
    for yr in (2008, 2009):
        serializable_summary[str(yr)] = {}
        for num, rec in sorted(by_year_players[yr].items()):
            serializable_summary[str(yr)][str(num)] = {
                "names": dict(sorted(rec["names"].items(), key=lambda x: -x[1])),
                "urls": sorted(rec["urls"]),
                "snippets": rec["snippets"],
            }

    payload = {
        "articles_count": len(articles),
        "articles": articles,
        "by_year_number": serializable_summary,
        "standings_2009_r26": standings_2009_r26,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {OUT_PATH} ({len(articles)} relevant articles processed)")

    for yr in (2008, 2009):
        print(f"\n=== AUDIT CANDIDATES YEAR {yr} ({len(by_year_players[yr])} shirt numbers) ===")
        for num, rec in sorted(by_year_players[yr].items()):
            names_str = ", ".join(f"{nm} x{cnt}" for nm, cnt in sorted(rec["names"].items(), key=lambda x: -x[1]))
            print(f"  #{num:2d} | {names_str}")
            print(f"       ex: {rec['snippets'][0]}")

    if standings_2009_r26:
        print("\n=== 2009 STANDINGS CHECK ===")
        print(standings_2009_r26["url"])
        print(standings_2009_r26["window"])


if __name__ == "__main__":
    main()
