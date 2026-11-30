"""找文獻、查 DOI、加文獻、核對文獻：每一篇都是去 Crossref（公開的學術書目資料庫）查回來的。

用法（在 w13-paper-kit 資料夾裡）：
    uv run tools/papers.py search "smartphone use sleep college students"   # 搜候選（預設 5 筆）
    uv run tools/papers.py search "..." --rows 10
    uv run tools/papers.py search "..." --sort cited                       # 最相關的 20 筆照被引用次數排
    uv run tools/papers.py show 10.1038/s41539-019-0055-z                   # 看一篇的書目與摘要
    uv run tools/papers.py add 10.1038/s41539-019-0055-z                    # 加進 source/refs.bib（查得到才加）
    uv run tools/papers.py check                                            # refs.bib 每一篇回 Crossref 核對

每個指令的最後一行是總結（SEARCH OK／SHOW OK／ADD OK／CHECK OK，或 …FAILED: 原因）。
AI 憑記憶講的文獻可能是編的；這支查不到的，就加不進來。
不帶任何人的 email 或帳號；連線只到 api.crossref.org、doi.org、Europe PMC（Crossref 沒有摘要時）。
只用 Python 內建模組，不用裝任何套件。
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "source" / "refs.bib"
ABS = ROOT / "source" / "abstracts"
UA = "w13-paper-kit/0.2 (course exercise)"
MAILTO = os.environ.get("PAPER_KIT_MAILTO", "").strip()   # 預設不帶任何信箱；有設這個環境變數才帶（Crossref 給帶信箱的請求較寬的額度）
if MAILTO:
    UA += f" (mailto:{MAILTO})"
CROSSREF = "https://api.crossref.org/works"

for _s in (sys.stdout, sys.stderr):   # 終端機印不出某個字時用 ? 代替，不要整支停掉
    try:
        "中".encode(_s.encoding or "ascii")
        _s.reconfigure(errors="replace")
    except (UnicodeEncodeError, LookupError):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    except Exception:
        pass


class NetError(Exception):
    """連線出問題。kind＝"limited"（被限流 429）或 "offline"（連不上、逾時、伺服器錯誤）。"""
    def __init__(self, kind, detail):
        super().__init__(detail)
        self.kind = kind
        self.detail = detail

    def human(self, site="Crossref"):
        if self.kind == "limited":
            return f"{site} 說請求太多、請稍後再試（被限流，HTTP 429）。這不代表文獻是編的"
        return f"連不上 {site}（{self.detail}）。這不代表文獻是編的"


CACHE = ROOT / ".cache"
_OFFLINE_SEEN = False
OFFLINE = ROOT / "tools" / "offline_pack.json"


def _cache_file(url):
    return CACHE / (hashlib.sha1(url.encode("utf-8")).hexdigest() + ".json")


def get_json(url, timeout=20, use_cache=True):
    """GET 一個網址拿 JSON。查不到（404）回傳 None。
    被限流（429）先照回應的 Retry-After 等，沒有就隨機等 2 到 6 秒；連不上、逾時、5xx 也等了再試；最多試 4 次。
    成功的回應存進 .cache/，同一個網址下次直接用，不重打。還是不行就丟 NetError。"""
    cf = _cache_file(url)
    if use_cache and cf.exists():
        try:
            return json.loads(cf.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    global _OFFLINE_SEEN
    kind, last = "offline", ""
    tries = 4
    for attempt in range(4):
        if attempt >= tries:
            break
        wait = random.uniform(2, 6)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8")
            data = json.loads(raw)
            try:
                CACHE.mkdir(exist_ok=True)
                cf.write_text(raw, encoding="utf-8", newline="\n")
            except OSError:
                pass
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                kind, last = "limited", "HTTP 429"
                ra = (e.headers.get("Retry-After") or "").strip() if e.headers else ""
                if ra.isdigit():
                    wait = min(float(ra), 30.0)
            elif e.code >= 500:
                kind, last = "offline", f"HTTP {e.code}"
            else:
                raise NetError("offline", f"HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            kind, last = "offline", type(e).__name__ + ": " + str(getattr(e, "reason", e))[:100]
            tries = 1 if _OFFLINE_SEEN else 2   # 連不上（不是限流）只再試一次；同一次執行已經連不上過就不再等
        if attempt < tries - 1:
            print(f"  （{last}，等 {wait:.0f} 秒再試，第 {attempt + 2} 次）", file=sys.stderr, flush=True)
            time.sleep(wait)
    if kind == "offline":
        _OFFLINE_SEEN = True
    raise NetError(kind, last or "不明的錯誤")


def load_offline():
    try:
        return json.loads(OFFLINE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def offline_work(doi):
    pack = load_offline()
    if not pack:
        return None
    return pack.get("works", {}).get(doi.lower())


def offline_not_found(doi):
    pack = load_offline()
    return (pack or {}).get("not_found", {}).get(doi.lower())


def offline_no_abstract(doi):
    return f"離線候選不附這一篇的摘要（出版社保留權利），請打開 https://doi.org/{doi} 讀"


def offline_credit(w):
    """離線候選附的摘要都是開放授權（CC）的：註明出處與授權。"""
    return f"出處：https://doi.org/{w['doi']}；授權：{w['license'] or '（不明）'}" + (f"（{w['license_url']}）" if w["license_url"] else "")


OFFLINE_NOTE = "這是預設資料夾附的離線候選（2026-11-30 抓的），不是剛剛上網查的。"


def clean_doi(doi):
    d = doi.strip().strip("<>").strip()
    d = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", d, flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().rstrip(".")


def plain(text):
    """去掉 JATS／HTML 標記、轉回 &amp; 這類符號、合併空白。
    先去標記（真的標記是字面上的 <jats:p>），再解實體；有些摘要被編碼兩次（&amp;lt;），解到不再變為止。
    順序不能反：先解再去標記，「p < 0.001 … >」中間的字會被當成標記刪掉。"""
    t = re.sub(r"<[^>]+>", " ", text or "")
    for _ in range(3):
        u = html.unescape(t)
        if u == t:
            break
        t = u
    return re.sub(r"\s+", " ", t).strip()


def year_of(m):
    for k in ("issued", "published", "published-print", "published-online", "created"):
        try:
            y = m[k]["date-parts"][0][0]
            if y:
                return int(y)
        except (KeyError, IndexError, TypeError, ValueError):
            pass
    return None


def fix_case(name):
    """全大寫的名字（例如 CURCIO）轉成一般大小寫（Curcio）。"""
    if name and name.isupper() and len(name) > 2:   # 兩個字母的多半是縮寫（例如 SS），不改
        return "-".join(" ".join(w.capitalize() for w in part.split(" ")) for part in name.split("-"))
    return name


def authors_of(m):
    out = []
    for a in m.get("author") or []:
        fam = fix_case(plain(a.get("family") or ""))
        giv = fix_case(plain(a.get("given") or ""))
        if not fam and a.get("name"):
            fam = plain(a["name"])
        if fam:
            out.append((fam, giv))
    return out


def crossref_work(doi):
    d = get_json(CROSSREF + "/" + urllib.parse.quote(doi, safe="/:;()"))
    return d.get("message") if d else None


def fetch_work(doi):
    """回傳 (Crossref 的一筆或 None, "crossref" 或 "offline")。連不上或被限流時，離線候選裡有就用它；沒有就丟 NetError。"""
    try:
        return crossref_work(doi), "crossref"
    except NetError:
        w = offline_work(doi)
        if w is not None:
            return w, "offline"
        raise


def describe(m):
    """把 Crossref 的一筆整理成我們要的欄位。"""
    title = plain((m.get("title") or [""])[0])
    journal = plain((m.get("container-title") or [""])[0])
    pages = m.get("page") or m.get("article-number") or ""
    raw = m.get("abstract") or ""
    clean = re.sub(r"\s+", " ", raw).strip() if m.get("abstract_clean") else plain(raw)   # 離線包裡存的已經清過，不再去標記
    abstract = re.sub(r"^(Abstract|ABSTRACT)\s*[:.]?\s*", "", clean)
    return dict(doi=m.get("DOI", ""), title=title, authors=authors_of(m), year=year_of(m), journal=journal,
                volume=m.get("volume") or "", number=m.get("issue") or "", pages=pages,
                cited=m.get("is-referenced-by-count", 0), abstract=abstract,
                abstract_source=m.get("abstract_source", "Crossref"), type=m.get("type", ""),
                license=m.get("license_name", ""), license_url=m.get("license") if isinstance(m.get("license"), str) else "")


def author_short(authors):
    if not authors:
        return "（沒有作者資料）"
    fam, giv = authors[0]
    first = f"{fam}, {giv}".strip(", ")
    return first if len(authors) == 1 else f"{first} 等 {len(authors)} 位"


def list_lines(works):
    out = []
    for i, w in enumerate(works, 1):
        out.append(f"{i}. {w['title'] or '（沒有題目）'}")
        out.append(f"   {author_short(w['authors'])} | {w['year'] or '年份不明'} | {w['journal'] or '期刊不明'} | 被引用 {w['cited']} 次 | DOI {w['doi']}")
    return out


# ---------------- search ----------------

STOP = {"the", "and", "for", "with", "among", "from", "use", "of", "in", "on", "a", "an", "to", "is", "are"}


def sort_works(works, sort, rows):
    """sort="cited"：照被引用次數由多到少排；同數的維持原本（相關度）的先後（Python 的 sort 是穩定排序）。"""
    if sort == "cited":
        works = sorted(works, key=lambda w: -(w["cited"] or 0))
    return works[:rows]


def offline_search(q, rows, sort="relevance"):
    pack = load_offline()
    if not pack:
        return None
    words = [w for w in re.findall(r"[a-z]{3,}", q.lower()) if w not in STOP]
    scored = []
    for m in pack.get("works", {}).values():
        w = describe(m)
        hay_t = (w["title"] + " " + w["journal"]).lower()
        hay_a = w["abstract"].lower()
        score = sum(3 for x in words if x[:5] in hay_t) + sum(1 for x in words if x[:5] in hay_a)
        if score:
            scored.append((score, w["cited"] or 0, w))
    scored.sort(key=lambda s: (-s[0], -s[1]))   # 離線的「相關度」＝對到的關鍵字多的在前，一樣多的被引用多的在前
    return sort_works([w for _, _, w in scored], sort, rows), pack


def cmd_search(query, rows=5, sort="relevance"):
    q = (query or "").strip()
    if not q:
        return ["SEARCH FAILED: 沒有給關鍵字。例：uv run tools/papers.py search \"smartphone use sleep college students\""], 1
    rows = max(1, min(int(rows), 20))
    sort = "cited" if sort == "cited" else "relevance"
    ask = 20 if sort == "cited" else rows   # 照被引用排：先要最相關的 20 筆，再排、取前 rows 筆
    url = (CROSSREF + "?" + urllib.parse.urlencode({"query.bibliographic": q, "filter": "type:journal-article", "rows": ask,
                                                     "select": "DOI,title,author,issued,published,container-title,is-referenced-by-count,type"}))
    try:
        d = get_json(url)
    except NetError as e:
        res = offline_search(q, rows, sort)
        if res is None:
            return [f"SEARCH FAILED: {e.human()}。等一下再試、換網路（例如手機熱點），或改用 paper-tool.html。"], 1
        works, pack = res
        out = [f"{e.human()}。", f"改用離線候選：{OFFLINE_NOTE}", f"在離線候選裡找「{q}」，對到 {len(works)} 筆：", ""]
        out += list_lines(works)
        if not works:
            out.append("離線候選裡沒有對得上的。離線候選只有這幾個題目：")
            for t in pack.get("topics", []):
                out.append(f"  - {t.get('name')}（搜尋字：{t.get('query')}）")
        out += ["", "提醒：這些是候選，不代表相關。加之前先用 show 自己讀摘要。", f"SEARCH OK n={len(works)} source=offline sort={sort}"]
        return out, 0
    items = (d or {}).get("message", {}).get("items", [])
    works = sort_works([describe(m) for m in items], sort, rows)
    how = "（只看期刊文章）" if sort == "relevance" else "（只看期刊文章；最相關的 20 筆照被引用次數由多到少排）"
    out = [f"在 Crossref 搜「{q}」{how}，前 {len(works)} 筆：", ""]
    out += list_lines(works)
    out += ["", "提醒：這些是候選，不代表相關。加之前先用 show 或打開 https://doi.org/<DOI> 自己讀摘要。",
            f"SEARCH OK n={len(works)} source=crossref sort={sort}"]
    return out, 0


# ---------------- show ----------------

def handle_exists(doi):
    """問 doi.org：這個 DOI 有沒有登記。回傳 True／False；連不上丟 NetError。"""
    d = get_json("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/:;()"))
    return bool(d and d.get("responseCode") == 1)


def cmd_show(doi):
    doi = clean_doi(doi or "")
    if not doi.startswith("10."):
        return [f"SHOW FAILED: 「{doi}」看起來不是 DOI（DOI 都是 10. 開頭，例如 10.1038/s41539-019-0055-z）。"], 1
    try:
        m, src = fetch_work(doi)
    except NetError as e:
        nf = offline_not_found(doi)
        if nf:
            return [f"{e.human()}。改看離線紀錄：{OFFLINE_NOTE}",
                    f"SHOW FAILED: 查不到這個 DOI（離線紀錄：{nf}）。很可能是編的或打錯。source=offline"], 1
        return [f"SHOW FAILED: {e.human()}。等一下再試，或用瀏覽器打開 https://doi.org/{doi}"], 1
    if m is None:
        try:
            exists = handle_exists(doi)
        except NetError as e:
            why = "被限流（請求太多）" if e.kind == "limited" else "連不上"
            return [f"SHOW FAILED: Crossref 查不到這個 DOI，但 doi.org 現在{why}（{e.detail}），還不能確定是不是編的。等一下再查一次。"], 1
        if not exists:
            return ["SHOW FAILED: 查不到這個 DOI（Crossref 與 doi.org 都沒有）。很可能是編的或打錯。"], 1
        return ["這個 DOI 在 doi.org 有登記（存在），但 Crossref 沒有它的書目（可能是資料集、學位論文、或別的登記機構的東西）。",
                f"請用瀏覽器打開 https://doi.org/{doi} 自己看是什麼。tools/papers.py add 加不進來。",
                f"SHOW OTHER doi={doi} source=doi.org"], 0
    w = describe(m)
    out = [OFFLINE_NOTE] if src == "offline" else []
    out.append(f"題目：{w['title']}")
    names = [f"{f}, {g}".strip(", ") for f, g in w["authors"]]
    if len(names) > 8:
        out.append(f"作者（{len(names)} 位）：{'; '.join(names[:8])}; ……")
    else:
        out.append(f"作者（{len(names)} 位）：{'; '.join(names) if names else '（沒有作者資料）'}")
    out.append(f"年份：{w['year'] or '不明'}")
    out.append(f"期刊：{w['journal'] or '（沒有）'}")
    out.append(f"卷 {w['volume'] or '-'}、期 {w['number'] or '-'}、頁（或文章編號） {w['pages'] or '-'}")
    out.append(f"類型：{w['type']}；被引用 {w['cited']} 次")
    out.append(f"網址：https://doi.org/{w['doi']}")
    if w["abstract"]:
        out.append(f"摘要（{w['abstract_source'] if src == 'offline' else 'Crossref'}）：" + w["abstract"])
        if src == "offline":
            out.append(offline_credit(w))
    elif src == "offline":
        out.append("摘要：" + offline_no_abstract(w["doi"]) + "。")
    else:
        ep = europepmc_abstract(w["doi"])   # Crossref 沒有摘要：跟 add 一樣再問 Europe PMC
        if ep:
            out.append("摘要（Europe PMC）：" + ep)
        elif EPMC_FAILED:
            out.append(f"摘要：Crossref 沒有摘要，Europe PMC 這次沒回應（{EPMC_FAILED}），等一下再 show 一次，或打開 https://doi.org/{w['doi']} 讀。")
        else:
            out.append(f"摘要：查不到摘要（Crossref 與 Europe PMC 都沒有），請打開 https://doi.org/{w['doi']} 讀。")
    out.append(f"SHOW OK doi={w['doi']} year={w['year'] or 'unknown'}" + (" source=offline" if src == "offline" else ""))
    return out, 0


# ---------------- refs.bib ----------------

def read_entries():
    """回傳 [(代號, 欄位 dict)]。"""
    if not REFS.exists():
        return []
    bib = REFS.read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)(?=\n\s*@|\Z)", bib, re.S):
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*$", m.group(3), re.M | re.S):
            fields[f.group(1).lower()] = f.group(2)
        out.append((m.group(2), fields))
    return out


def tex_escape(s):
    s = s.replace("\\", " ").replace("{", "").replace("}", "")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$")):
        s = s.replace(a, b)
    return s.replace("@", " at ")   # BibTeX 看到小老鼠符號會當成一篇新文獻的開頭


def make_key(authors, year, existing):
    fam = authors[0][0] if authors else "anon"
    base = unicodedata.normalize("NFKD", fam).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z]", "", base) or "anon"
    base += str(year or "nd")
    key = base
    for suffix in "bcdefghijklmnopqrstuvwxyz":
        if key not in existing:
            return key
        key = base + suffix
    return key


EPMC_FAILED = ""   # Europe PMC 這次沒回應的原因（空字串＝有回應）


def europepmc_abstract(doi):
    global EPMC_FAILED
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" +
           urllib.parse.urlencode({"query": f'DOI:"{doi}"', "resultType": "core", "format": "json"}))
    try:
        d = get_json(url, timeout=30)
    except NetError as e:
        EPMC_FAILED = e.detail
        return ""
    for r in (d or {}).get("resultList", {}).get("result", []):
        if (r.get("doi") or "").lower() == doi.lower() and r.get("abstractText"):
            return plain(r["abstractText"])
    return ""


def cmd_add(doi):
    doi = clean_doi(doi or "")
    if not doi.startswith("10."):
        return [f"ADD FAILED: 「{doi}」看起來不是 DOI（DOI 都是 10. 開頭）。"], 1
    entries = read_entries()
    for key, f in entries:
        if f.get("doi", "").lower() == doi.lower():
            return [f"ADD SKIP: 已經有了 key={key}"], 0
    try:
        m, src = fetch_work(doi)
    except NetError as e:
        return [f"ADD FAILED: {e.human()}。沒有加，等一下再試。"], 1
    if m is None:
        return [f"ADD FAILED: Crossref 查不到 {doi}，沒有加。先用 uv run tools/papers.py show {doi} 看看是不是編的或打錯。"], 1
    w = describe(m)
    if w["type"] != "journal-article":
        return [f"ADD FAILED: 這個 DOI 在 Crossref 的類型是 {w['type'] or '不明'}，不是期刊文章，這份作業只收期刊文章，沒有加。"], 1
    if w["doi"] and any(f.get("doi", "").lower() == w["doi"].lower() for _, f in entries):
        key = next(k for k, f in entries if f.get("doi", "").lower() == w["doi"].lower())
        return [f"ADD SKIP: 已經有了 key={key}"], 0
    key = make_key(w["authors"], w["year"], {k for k, _ in entries})
    today = datetime.date.today().isoformat()
    when = "離線候選，2026-11-30 抓的" if src == "offline" else f"Crossref 查於 {today}"
    lines = [f"% 由 tools/papers.py add 加入，{when}", f"@article{{{key},"]
    if w["authors"]:
        lines.append("  author = {" + " and ".join(tex_escape(f"{f}, {g}".strip(", ")) for f, g in w["authors"]) + "},")
    lines.append("  title = {" + tex_escape(w["title"]) + "},")
    if w["journal"]:
        lines.append("  journal = {" + tex_escape(w["journal"]) + "},")
    if w["year"]:
        lines.append(f"  year = {{{w['year']}}},")
    if w["volume"]:
        lines.append("  volume = {" + tex_escape(str(w["volume"])) + "},")
    if w["number"]:
        lines.append("  number = {" + tex_escape(str(w["number"])) + "},")
    if w["pages"]:
        pg = str(w["pages"])
        m2 = re.fullmatch(r"\s*(\S+?)\s*-+\s*(\S+)\s*", pg)
        if m2 and m2.group(1) == m2.group(2):   # Crossref 有時給 e77796-e77796：起訖一樣就只寫一個
            pg = m2.group(1)
        lines.append("  pages = {" + tex_escape(re.sub(r"-+", "--", pg)) + "},")
    lines.append("  doi = {" + w["doi"] + "}")
    lines.append("}")
    if w["abstract"]:
        abstract, asrc = w["abstract"], (w["abstract_source"] if src == "offline" else "Crossref")
    elif src == "offline":
        abstract, asrc = "", ""
    else:
        abstract, asrc = europepmc_abstract(w["doi"]), "Europe PMC"
    REFS.parent.mkdir(parents=True, exist_ok=True)
    old = REFS.read_text(encoding="utf-8") if REFS.exists() else ""
    sep = "" if old.endswith("\n\n") or not old else ("\n" if old.endswith("\n") else "\n\n")
    REFS.write_text(old + sep + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    ABS.mkdir(parents=True, exist_ok=True)
    head = [f"代號：{key}", f"題目：{w['title']}", f"DOI：https://doi.org/{w['doi']}"]
    if abstract:
        body = head + [f"摘要來源：{asrc}（{'2026-11-30 抓的離線候選' if src == 'offline' else '查於 ' + today}）", "", abstract]
        if src == "offline":
            body += ["", offline_credit(w)]
    elif src == "offline":
        body = head + ["", offline_no_abstract(w["doi"]) + "。"]
    elif EPMC_FAILED:
        body = head + ["", f"這次沒存到摘要：Crossref 沒有摘要，Europe PMC 沒回應（{EPMC_FAILED}）。請用 uv run tools/papers.py show {w['doi']} 再查一次，或打開 https://doi.org/{w['doi']} 讀。"]
    else:
        body = head + ["", f"查不到摘要，請自己打開 https://doi.org/{w['doi']} 讀。"]
    (ABS / f"{key}.txt").write_text("\n".join(body) + "\n", encoding="utf-8", newline="\n")
    n = len(read_entries())
    out = [OFFLINE_NOTE] if src == "offline" else []
    out += [f"加進 source/refs.bib：{key}（{author_short(w['authors'])}，{w['year']}，{w['journal']}）",
            f"摘要存在 source/abstracts/{key}.txt" + ("" if abstract else ("（離線候選不附這一篇的摘要）" if src == "offline" else ("（Europe PMC 這次沒回應，沒存到摘要）" if EPMC_FAILED else "（查不到摘要）"))),
            "提醒：書目是 Crossref 給的，可能缺卷期頁或作者大小寫不對；請自己打開 https://doi.org/" + w["doi"] + " 對一次原文頁。",
            f"ADD OK key={key} refs={n} abstract={'yes' if abstract else 'no'}" + (" source=offline" if src == "offline" else "")]
    return out, 0


def norm_title(t):
    t = re.sub(r"\\[a-zA-Z]+", " ", t or "")
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", t).lower())


def cmd_check():
    entries = read_entries()
    if not entries:
        return ["refs.bib 裡還沒有文獻。", "CHECK OK refs=0 ok=0"], 0
    out, bad, good, skipped = [], [], 0, []
    for i, (key, f) in enumerate(entries):
        doi = clean_doi(f.get("doi", ""))
        if not doi:
            bad.append(key)
            out.append(f"  不對 {key}：沒有 DOI")
            continue
        try:
            m = crossref_work(doi)
        except NetError as e:
            if i == 0:
                return [f"CHECK SKIPPED: 連不上 Crossref（{e.detail}）" if e.kind == "offline" else f"CHECK SKIPPED: {e.human()}，等一下再跑一次"], 0
            skipped.append(key)
            out.append(f"  沒查到 {key}：{e.human()}")
            continue
        if m is None:
            bad.append(key)
            out.append(f"  不對 {key}：Crossref 查不到 DOI {doi}")
            continue
        w = describe(m)
        problems = []
        if norm_title(w["title"]) != norm_title(f.get("title", "")):
            problems.append(f"題目不同（Crossref：{w['title']}）")
        if str(w["year"] or "") != f.get("year", "").strip():
            problems.append(f"年份不同（Crossref：{w['year']}，refs.bib：{f.get('year', '')}）")
        if problems:
            bad.append(key)
            out.append(f"  不對 {key}：" + "；".join(problems))
        else:
            good += 1
            out.append(f"  對   {key}：DOI、題目、年份都跟 Crossref 一樣")
    if bad:
        out.append(f"CHECK FAILED refs={len(entries)} bad={len(bad)}: {' '.join(bad)}")
        return out, 1
    if skipped:
        out.append(f"CHECK SKIPPED: 連不上 Crossref，有 {len(skipped)} 篇沒查完（{' '.join(skipped)}），等一下再跑一次")
        return out, 0
    out.append(f"CHECK OK refs={len(entries)} ok={good}")
    return out, 0


def main():
    ap = argparse.ArgumentParser(description="找文獻、查 DOI、加文獻、核對文獻（Crossref）")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("search", help="用英文關鍵字搜候選")
    s.add_argument("query")
    s.add_argument("--rows", type=int, default=5)
    s.add_argument("--sort", choices=["relevance", "cited"], default="relevance", help="relevance＝最相關（預設）；cited＝最相關的 20 筆照被引用次數排")
    sh = sub.add_parser("show", help="看一個 DOI 的書目與摘要")
    sh.add_argument("doi")
    ad = sub.add_parser("add", help="把一個 DOI 加進 source/refs.bib")
    ad.add_argument("doi")
    sub.add_parser("check", help="refs.bib 每一篇回 Crossref 核對")
    a = ap.parse_args()
    if a.cmd == "search":
        lines, rc = cmd_search(a.query, a.rows, a.sort)
    elif a.cmd == "show":
        lines, rc = cmd_show(a.doi)
    elif a.cmd == "add":
        lines, rc = cmd_add(a.doi)
    elif a.cmd == "check":
        lines, rc = cmd_check()
    else:
        ap.print_help()
        sys.exit(2)
    print("\n".join(lines), flush=True)
    sys.exit(rc)


if __name__ == "__main__":
    main()
