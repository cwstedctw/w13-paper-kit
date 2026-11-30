"""一個指令跑完整條：算數字 → 畫圖 → 檢查文獻與數字 → 排版成 PDF → 打包給 Overleaf。

用法（在 w13-paper-kit 資料夾裡；Windows、Mac 都一樣）：
    uv run build.py            # 有 xelatex 就編出 output/main.pdf；沒有也會做好 output/overleaf.zip
    uv run build.py --no-pdf   # 不在這台排版，只做 output/overleaf.zip（拿去 Overleaf 編）

原料在 source/（資料、分析程式、畫圖腳本、論文、書目），成品都寫到 output/，每次重做、不要手改。
最後一行是總結，例如：
    BUILD OK pdf=output/main.pdf pages=4 cites=4 refs=4 hand_numbers=0 overleaf=output/overleaf.zip
hand_numbers＝摘要到討論之間「手打的數字」有幾個（應該是 0：結果數字要用 numbers.tex 的代號）。
需要：uv（管 Python）、gnuplot（畫圖）；xelatex＋bibtex（排版，可以沒有，改用 Overleaf）。
只用 Python 內建模組，不用裝任何套件。這支是從 ai-paper-kit 的 build.py 簡化來的學生版。
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source"
OUT = ROOT / "output"
MAIN = SRC / "main.tex"
REFS = SRC / "refs.bib"
OVERLEAF_FILES = ["main.tex", "refs.bib", "numbers.tex", "table1.tex", "fig1.png", "practice_data.csv"]
ALLOWED_NUMBERS = {"0", "100", "95", "0.05"}   # 設計上的固定值（0 到 100 分、95% 信賴區間、p 的門檻 0.05），可以直接寫
sys.path.insert(0, str(ROOT / "tools"))
from doctor import find_tool   # 跟 tools/doctor.py 用同一段程式找 gnuplot、xelatex、bibtex（PATH 找不到再找常見安裝位置）
TOOLS = {}

for _s in (sys.stdout, sys.stderr):   # 終端機印不出某個字時用 ? 代替，不要整支停掉
    try:
        "中".encode(_s.encoding or "ascii")
        _s.reconfigure(errors="replace")    # 中文 Windows（cp950）印得出中文，但有些符號印不出
    except (UnicodeEncodeError, LookupError):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")   # 英文版 Windows（cp1252）印不出中文：改用 UTF-8
        except Exception:
            pass
    except Exception:
        pass


def step(msg):
    print(f"\n== {msg}", flush=True)


def fail(msg):
    print(f"\nBUILD FAILED: {msg}", flush=True)
    sys.exit(1)


def run(cmd, cwd):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def strip_comments(tex):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in tex.splitlines())


def check_tools(want_pdf):
    step("0/5 檢查工具")
    TOOLS["gnuplot"] = find_tool("gnuplot")
    TOOLS["xelatex"] = find_tool("xelatex")
    TOOLS["bibtex"] = find_tool("bibtex")
    if TOOLS["gnuplot"] is None:
        fail("找不到 gnuplot。請 AI 照 SETUP.md 第 2 步裝好（Windows：winget install --id gnuplot.gnuplot -e；Mac：brew install gnuplot），"
             "再跑 uv run tools/doctor.py 確認。裝不了的話改走路線 B：用 tools/data-tool.html 產圖。")
    tex = want_pdf and TOOLS["xelatex"] is not None and TOOLS["bibtex"] is not None
    print("gnuplot 在。" + ("xelatex、bibtex 在：這台會排版出 PDF。" if tex else
                            "這台不排版（沒有 xelatex 或加了 --no-pdf）：最後做好 output/overleaf.zip，上傳 Overleaf 編。"))
    return tex


def analysis():
    step("1/5 算數字（source/analyze.py → output/numbers.tex、table1.tex）")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    r = run([sys.executable, str(SRC / "analyze.py")], ROOT)
    print(r.stdout.rstrip())
    if r.returncode != 0:
        fail((r.stderr.strip() or "analyze.py 出錯了") + "（看上面的訊息）")


def figure():
    step("2/5 畫圖 1（source/fig1.gp → output/fig1.png）")
    r = run([TOOLS["gnuplot"], str(SRC / "fig1.gp")], OUT)
    if r.returncode != 0 or not (OUT / "fig1.png").exists():
        print(r.stderr)
        fail("gnuplot 畫圖 1 失敗，看上面的錯誤訊息。")
    print(f"  output/fig1.png（{(OUT / 'fig1.png').stat().st_size:,} bytes）")


def check_paper():
    step("3/5 檢查論文（引用都在 refs.bib、每篇有 DOI、有練習資料聲明、沒有手打的數字）")
    tex = strip_comments(MAIN.read_text(encoding="utf-8"))
    bib = REFS.read_text(encoding="utf-8")
    entries = re.findall(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)(?=\n@|\Z)", bib, re.S)
    keys = {k for _, k, _ in entries}
    cited = set()
    for m in re.finditer(r"\\cite[a-zA-Z]*\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", tex):
        cited.update(k.strip() for k in m.group(1).split(",") if k.strip())
    missing = sorted(cited - keys)
    if missing:
        fail(f"論文引用了 refs.bib 裡沒有的文獻：{'、'.join(missing)}。這很可能是 AI 編出來的文獻或打錯代號。"
             "不准自己在 refs.bib 補一筆：先查 DOI 確認這篇真的存在，人核對過才加；不然就把這個引用刪掉。")
    no_doi = sorted(k for _, k, body in entries if not re.search(r"\bdoi\s*=", body, re.I))
    if no_doi:
        fail(f"refs.bib 裡這些文獻沒有 DOI：{'、'.join(no_doi)}。查不到 DOI 的文獻這份作業不收。")
    print(f"  refs.bib {len(entries)} 篇；論文引用 {len(cited)} 篇" +
          (f"（refs.bib 有、論文沒用到：{'、'.join(sorted(keys - cited))}）" if keys - cited else ""))
    if "練習資料" not in tex or "\\Seed" not in tex:
        fail("論文裡找不到練習資料聲明（要寫「練習資料」並用 \\Seed 印出種子）。資料是假的，一定要講清楚。")
    m = re.search(r"\\begin\{abstract\}(.*?)\\section\*\{AI", tex, re.S)
    body = m.group(1) if m else ""
    body = re.sub(r"\\(?:cite|ref|label|input|includegraphics|texttt|caption)\s*(?:\[[^\]]*\])?\s*\{[^}]*\}", " ", body)
    body = re.sub(r"\[[^\]]*htbp[^\]]*\]|width=[0-9.]+", " ", body)
    body = re.sub(r"\^\{?\d+\}?", " ", body)   # 次方（例如 r^2）不算手打的數字
    hand = [n for n in re.findall(r"(?<![A-Za-z\\])\d+(?:\.\d+)?", body) if n not in ALLOWED_NUMBERS]
    if hand:
        print(f"  注意：摘要到討論之間有 {len(hand)} 個手打的數字：{'、'.join(hand[:12])}"
              "。結果數字要用 numbers.tex 的代號（例如 \\Rval），不然資料一改，論文就對不上。")
    else:
        print("  沒有手打的數字。")
    return len(cited), len(entries), len(hand)


def latex(cites):
    if cites:
        step("4/5 排版 PDF（xelatex → bibtex → xelatex ×2，在 output/ 裡）")
    else:
        step("4/5 排版 PDF（還沒有引用文獻，不跑 bibtex：xelatex ×2，在 output/ 裡）")
    shutil.copy(MAIN, OUT / "main.tex")
    shutil.copy(REFS, OUT / "refs.bib")
    base = [TOOLS["xelatex"], "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
    seq = [base, [TOOLS["bibtex"], "main"], base, base] if cites else [base, base]
    for i, cmd in enumerate(seq):
        r = run(cmd, OUT)
        if cmd[0] == TOOLS["bibtex"] and r.returncode == 1:   # bibtex 回 1＝只有警告（例如缺卷期），PDF 照樣編得出來
            warn = [ln for ln in r.stdout.splitlines() if ln.startswith("Warning")]
            if warn:
                print("  bibtex 的提醒（書目缺欄位，不影響出 PDF）：" + "；".join(warn[:5]))
            continue
        if r.returncode != 0:
            text = r.stdout + r.stderr
            print("\n".join(text.splitlines()[-20:]))
            und = re.search(r"Undefined control sequence.*?\n.*?(\\[A-Za-z]+)", text, re.S)
            if und:
                fail(f"論文用了一個不存在的代號或指令 {und.group(1)}。數字代號只能用 numbers.tex 裡有的（打開它看清單）。")
            fail(f"{Path(cmd[0]).stem} 第 {i + 1} 步失敗，看上面的訊息；完整紀錄在 output/main.log。")
    log = (OUT / "main.log").read_text(encoding="utf-8", errors="replace")
    pages = re.search(r"Output written on main\.pdf \((\d+) page", log)
    und_c = sorted(set(re.findall(r"Citation `([^']+)' .*undefined", log)))
    und_r = sorted(set(re.findall(r"Reference `([^']+)' .*undefined", log)))
    if und_c or und_r:
        fail(f"PDF 裡有 [?] 或 ??：找不到的引用 {und_c}、找不到的圖表編號 {und_r}。")
    if not pages:
        fail("沒有產生 PDF，看 output/main.log。")
    missing = re.findall(r"Missing character: There is no (\S+)", log)
    if missing:
        fail(f"PDF 裡有 {len(missing)} 個字印不出來（例如 {''.join(dict.fromkeys(missing))[:10]}），多半是缺中文字型。")
    print(f"  output/main.pdf：{pages.group(1)} 頁")
    return int(pages.group(1))


def pack():
    step("5/5 打包給 Overleaf（output/overleaf.zip）")
    shutil.copy(MAIN, OUT / "main.tex")
    shutil.copy(REFS, OUT / "refs.bib")
    shutil.copy(SRC / "data" / "practice_data.csv", OUT / "practice_data.csv")
    with zipfile.ZipFile(OUT / "overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name in OVERLEAF_FILES:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (OUT / name).read_bytes())
    print(f"  {len(OVERLEAF_FILES)} 個檔：{'、'.join(OVERLEAF_FILES)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true", help="不在這台排版，只打包給 Overleaf")
    a = ap.parse_args()
    if not (SRC / "data" / "practice_data.csv").exists():
        fail("還沒有資料檔 source/data/practice_data.csv：先跑 uv run source/make_data.py 做一份練習資料，再跑 uv run build.py。")
    tex = check_tools(not a.no_pdf)
    try:
        analysis()
        figure()
        cites, refs, hand = check_paper()
        if cites == 0:
            print("  提醒：還沒有引用任何文獻（用 uv run tools/papers.py search、add 加文獻，再在論文裡 \\cite{代號}）。")
        pages = latex(cites) if tex else 0
        pack()
    except PermissionError as e:
        fail(f"有檔案被別的程式開著（例如 PDF 閱讀器開著 output/main.pdf）：{e.filename}。關掉再跑一次。")
    pdf = f"pdf=output/main.pdf pages={pages}" if tex else "pdf=none（把 output/overleaf.zip 上傳 Overleaf 編）"
    print(f"\nBUILD OK {pdf} cites={cites} refs={refs} hand_numbers={hand} overleaf=output/overleaf.zip")


if __name__ == "__main__":
    main()
