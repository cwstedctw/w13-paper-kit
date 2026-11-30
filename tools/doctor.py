"""檢查這台電腦寫論文的工具齊不齊：一列一樣，最後一行是總結。

用法（在 w13-paper-kit 資料夾裡）：
    uv run tools/doctor.py

最後一行：
    DOCTOR OK need=0 optional_missing=<選配缺幾樣>      必要的工具都有，可以開始
    DOCTOR NEED <缺的必要工具，用頓號分開>             還缺必要的工具（結束代碼 1），照 SETUP.md 補
必要＝uv、Python、gnuplot（要能畫 pngcairo）；其他是選配（連不上 Crossref 時 papers.py 改用離線候選）。
build.py 也用這支的 find_tool() 找 gnuplot、xelatex、bibtex，兩邊找法一樣。
只用 Python 內建模組，不用裝任何套件。
"""
import glob
import json
import locale
import os
import platform
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "w13-paper-kit/0.2 (course exercise)"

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


def _fallbacks(name):
    """PATH 上找不到時，再看這些常見的安裝位置（裝好但終端機還沒重開、或安裝程式沒登記 PATH）。"""
    if os.environ.get("W13_NO_FALLBACK"):   # 只給老師測「缺工具」時用：不找後備位置
        return []
    home = Path.home()
    exe = name + ".exe"
    local = os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local"))
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    if os.name == "nt":
        c = {
            "gnuplot": [Path(pf) / "gnuplot" / "bin" / exe, Path(pf86) / "gnuplot" / "bin" / exe,
                        Path(local) / "Microsoft" / "WinGet" / "Links" / exe]
                       + [Path(p) for p in glob.glob(str(Path(local) / "Microsoft" / "WinGet" / "Packages" / "gnuplot.gnuplot*" / "**" / exe), recursive=True)],
            "uv": [home / ".local" / "bin" / exe, home / ".cargo" / "bin" / exe, Path(local) / "Microsoft" / "WinGet" / "Links" / exe],
            "xelatex": [Path(local) / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64" / exe, Path(pf) / "MiKTeX" / "miktex" / "bin" / "x64" / exe],
            "bibtex": [Path(local) / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64" / exe, Path(pf) / "MiKTeX" / "miktex" / "bin" / "x64" / exe],
        }
    else:
        c = {
            "gnuplot": [Path("/opt/homebrew/bin/gnuplot"), Path("/usr/local/bin/gnuplot"), home / ".local" / "bin" / "gnuplot"],
            "uv": [home / ".local" / "bin" / "uv", home / ".cargo" / "bin" / "uv", Path("/opt/homebrew/bin/uv"), Path("/usr/local/bin/uv")],
            "xelatex": [Path("/Library/TeX/texbin/xelatex")],
            "bibtex": [Path("/Library/TeX/texbin/bibtex")],
        }
    return c.get(name, [])


def find_tool(name):
    """先找 PATH，再找常見安裝位置。找到回傳完整路徑（字串），找不到回傳 None。"""
    p = shutil.which(name)
    if p:
        return p
    if name == "uv" and os.environ.get("UV") and Path(os.environ["UV"]).is_file():   # uv run 會把自己的位置放在 UV
        return os.environ["UV"]
    for cand in _fallbacks(name):
        try:
            if cand.is_file():
                return str(cand)
        except OSError:
            pass
    return None


def _run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, str(e)


def first_line(text):
    for ln in text.splitlines():
        if ln.strip():
            return ln.strip()
    return ""


def gnuplot_has_pngcairo(gp):
    rc, out = _run([gp, "-e", "set terminal pngcairo"])
    return rc == 0 and "unknown" not in out.lower()


def url_ok(url, timeout=10):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return True, f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except Exception as e:   # 逾時、DNS、憑證……
        return False, type(e).__name__ + ": " + str(e)[:80]


def collect():
    """回傳 [(名字, 必要?, 有?, 版本或原因, 缺了怎麼補)]。"""
    rows = []
    win = os.name == "nt"
    uv = find_tool("uv")
    if uv:
        rc, out = _run([uv, "--version"])
        rows.append(("uv", True, rc == 0, first_line(out) + ("" if shutil.which("uv") else f"（不在 PATH，在 {uv}）"), ""))
    else:
        rows.append(("uv", True, False, "找不到", "照 SETUP.md 第 1 步裝 uv；裝好要把 agent 關掉重開"))
    rows.append(("Python", True, sys.version_info >= (3, 10), f"Python {platform.python_version()}（{sys.executable}）",
                 "用 uv run 執行，uv 會自己準備 Python"))
    gp = find_tool("gnuplot")
    if gp:
        rc, out = _run([gp, "--version"])
        cairo = gnuplot_has_pngcairo(gp)
        where = "" if shutil.which("gnuplot") else f"（不在 PATH，在 {gp}）"
        rows.append(("gnuplot", True, rc == 0 and cairo, first_line(out) + where + ("；有 pngcairo" if cairo else "；沒有 pngcairo，畫不出圖 1"),
                     "" if cairo else "照 SETUP.md 第 2 步重裝 gnuplot（要有 pngcairo）"))
    else:
        rows.append(("gnuplot", True, False, "找不到", "照 SETUP.md 第 2 步裝 gnuplot（Windows 用 winget，Mac 用 Homebrew）"))
    for name in ("xelatex", "bibtex"):
        p = find_tool(name)
        if p:
            rc, out = _run([p, "--version"])
            rows.append((name, False, rc == 0, first_line(out) + ("" if shutil.which(name) else f"（不在 PATH，在 {p}）"), ""))
        else:
            rows.append((name, False, False, "找不到（沒關係：build 會做好 output/overleaf.zip，上傳 Overleaf 編）",
                         "要在這台出 PDF 才照 SETUP.md 第 3 步裝（Windows：MiKTeX；Mac 不裝）"))
    ok, why = url_ok("https://api.crossref.org/works?rows=0")
    rows.append(("連得到 Crossref", False, ok, why if ok else "連不上：" + why + "（papers.py 會改用預設資料夾附的離線候選）",
                 "換網路（例如手機熱點）再試；連不上也能用離線候選做完"))
    ok, why = url_ok("https://doi.org/api/handles/10.1038/s41539-019-0055-z")
    rows.append(("連得到 doi.org", False, ok, why if ok else "連不上：" + why, "換網路再試；查 DOI 也可以用瀏覽器開 https://doi.org/"))
    mcp = ROOT / ".mcp.json"
    try:
        good = "paper-kit" in json.loads(mcp.read_text(encoding="utf-8")).get("mcpServers", {})
        rows.append((".mcp.json", False, good, "在，裡面有 paper-kit" if good else "在，但裡面沒有 paper-kit",
                     "" if good else "從老師給的預設資料夾重新拿一份 .mcp.json"))
    except (OSError, ValueError):
        rows.append((".mcp.json", False, False, "不在或讀不出來", "從老師給的預設資料夾重新拿一份（MCP 是選做，不影響命令列）"))
    ok, why = url_ok("http://127.0.0.1:23119/connector/ping", timeout=2)
    rows.append(("Zotero 開著", False, ok, "開著" if ok else "沒開或沒裝（選配）", "要用 Zotero 存文獻就把 Zotero 打開；不用也能做完"))
    return rows


def report():
    """回傳 (印出來的每一行, 結束代碼)。MCP 版也呼叫這個。"""
    rows = collect()
    out = [f"工具檢查（{platform.system()} {platform.release()}；資料夾 {ROOT.name}）", ""]
    out.append("狀態  工具             必要/選配  版本或原因")
    for name, need, have, info, fix in rows:
        out.append(f"{'有  ' if have else '缺  '}  {name:<15}  {'必要' if need else '選配'}       {info}")
        if not have and fix:
            out.append(f"                                 缺了怎麼補：{fix}")
    need_missing = [name for name, need, have, _, _ in rows if need and not have]
    opt_missing = sum(1 for _, need, have, _, _ in rows if not need and not have)
    out.append("")
    out.append(f"終端機文字編碼：stdout={sys.stdout.encoding}，系統預設={locale.getpreferredencoding(False)}"
               "（cp950 是中文 Windows 的舊編碼，印不出的字會變成 ?，不影響檔案內容）")
    out.append("MCP 啟動指令（完整路徑版，要加進 agent 的全域設定時照抄；說明見 SETUP.md〈用 MCP 接上〉）：")
    out.append(f'  uv --directory "{ROOT}" run tools/paper_mcp.py')
    out.append("")
    tex = all(have for name, _, have, _, _ in rows if name in ("xelatex", "bibtex"))
    out.append("這台可以直接編出 PDF。" if tex else
               "這台沒有 xelatex：build 會產生 output/overleaf.zip，要上傳 Overleaf 才有 PDF。")
    if need_missing:
        out.append("DOCTOR NEED " + "、".join(need_missing))
        return out, 1
    out.append(f"DOCTOR OK need=0 optional_missing={opt_missing}")
    return out, 0


def main():
    lines, rc = report()
    print("\n".join(lines), flush=True)
    sys.exit(rc)


if __name__ == "__main__":
    main()
