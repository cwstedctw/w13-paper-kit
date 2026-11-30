"""開一篇空白的論文：把示範論文收到 示範/，source/ 換成空白骨架。

用法（在 w13-paper-kit 資料夾裡）：
    uv run tools/new_paper.py                       # 預設題目：每天滑手機的時間與睡眠時數
    uv run tools/new_paper.py --title "大學生的運動時間與心情" --x "每週運動時間" --x-unit "小時" --y "心情分數" --y-unit "分"

    uv run tools/new_paper.py --list-topics         # 列出現成題目（tools/topics.json）
    uv run tools/new_paper.py --topic social-anxiety  # 用現成題目開一篇
    uv run tools/new_paper.py --restore             # 把 示範/ 裡的示範論文換回 source/（現在的論文先備份）

做的事：
  1. 目前的 source/（和 output/main.pdf，有的話）先複製到 示範/，確認新的 source/ 做好了才換（中途失敗不留半套）
  2. 新的 source/：程式照舊（make_data.py、analyze.py、fig1.gp），main.tex 換成空白骨架、
     refs.bib 0 篇、abstracts/ 空的、沒有資料檔，另外多一個 topic.json（題目與數字設定）
最後一行：NEW OK title=<題目> refs=0。不會覆蓋任何東西：已經是空白骨架、或 示範/ 已經在，就停下來說明。
只用 Python 內建模組，不用裝任何套件。
"""
import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
DEMO = ROOT / "示範"
SKEL = ROOT / "tools" / "skeleton"
PROGRAMS = ["make_data.py", "analyze.py", "fig1.gp"]
TOPICS = ROOT / "tools" / "topics.json"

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

# 預設題目：數字跟網頁小工具（tools/data-tool.html）「滑手機與睡眠」範本一樣
DEFAULT = {
    "title": "每天滑手機的時間與睡眠時數",
    "n": 40,
    "x_col": "phone_hours", "x_name": "每天滑手機時間", "x_unit": "小時", "x_label_en": "Phone use per day (hours)",
    "x_mean": 4.5, "x_sd": 1.5, "x_min": 0.5, "x_max": 10.0,
    "y_col": "sleep_minutes", "y_name": "每晚睡眠時間", "y_unit": "分鐘", "y_label_en": "Sleep per night (minutes)",
    "y_base": 460, "y_slope": -12, "y_noise": 35, "y_min": 240, "y_max": 600,
}
# 自己的題目：先用通用的數字（第一個變項 0–10、第二個變項 0–100），請學生照 A5 看過再改
GENERIC = {
    "n": 40,
    "x_col": "x_value", "x_label_en": "Variable X", "x_mean": 5.0, "x_sd": 1.5, "x_min": 0.0, "x_max": 10.0,
    "y_col": "y_value", "y_label_en": "Variable Y", "y_base": 50, "y_slope": 3, "y_noise": 8, "y_min": 0, "y_max": 100,
}
README_TEXT = ("這個檔是這篇論文的設定：make_data.py 照它做練習資料，analyze.py 照它取名字、畫圖。"
               "欄位說明見 AGENTS.md〈換題目〉。數字不要加引號；改完跑 uv run source/make_data.py 再 uv run build.py。")


def tex_escape(s):
    for a, b in (("\\", ""), ("{", ""), ("}", ""), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("^", ""), ("~", "")):
        s = s.replace(a, b)
    return s


def load_topics():
    try:
        return json.loads(TOPICS.read_text(encoding="utf-8"))["topics"]
    except (OSError, ValueError, KeyError):
        return [{"id": "phone-sleep", "question": "", "keywords": ["smartphone use sleep duration college students"], "topic": DEFAULT}]


def list_topics():
    ts = load_topics()
    print("現成題目（uv run tools/new_paper.py --topic <代號> 開一篇）：\n")
    for i, t in enumerate(ts, 1):
        x = t["topic"]
        print(f"{i}. {t['id']}：{x['title']}")
        print(f"   在問：{t.get('question', '')}")
        print(f"   兩個變項：{x['x_name']}（{x['x_unit']}，大約 {x['x_min']} 到 {x['x_max']}）、{x['y_name']}（{x['y_unit']}，{x['y_min']} 到 {x['y_max']}）")
        print(f"   建議的英文搜尋關鍵字：" + "；".join(t.get("keywords", [])))
    print("\n這些是做練習資料用的設定，不是真的調查；分數不對應任何正式量表。")
    print(f"TOPICS OK n={len(ts)}")


def is_skeleton():
    return (SRC / "topic.json").exists()


def restore():
    """把 示範/source 換回 source/。現在的 source/ 先完整複製到 我的論文-備份-<時間>/，確認成功才換。"""
    if not (DEMO / "source" / "main.tex").exists():
        print("NEW FAILED: 找不到 示範/source/，沒有東西可以換回來。")
        sys.exit(1)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = ROOT / f"我的論文-備份-{stamp}"
    try:
        if SRC.exists():
            shutil.copytree(SRC, backup / "source")
            if not (backup / "source").is_dir():
                raise OSError("備份沒做成")
            SRC.rename(ROOT / ".source-舊")
        (DEMO / "source").rename(SRC)
    except Exception as e:
        if (ROOT / ".source-舊").exists() and not SRC.exists():
            (ROOT / ".source-舊").rename(SRC)
        print(f"NEW FAILED: 換回示範時出錯（{e}），source/ 維持原樣。常見原因：有檔案被別的程式開著。")
        sys.exit(1)
    shutil.rmtree(ROOT / ".source-舊", ignore_errors=True)
    shutil.rmtree(DEMO, ignore_errors=True)   # 裡面剩下的是說明檔和舊的 PDF，build 一次就有新的
    shutil.rmtree(ROOT / "output", ignore_errors=True)
    print("示範論文換回 source/ 了。" + (f"原本的論文備份在 {backup.name}/source/。" if backup.exists() else ""))
    print("下一步：uv run build.py 重新編示範論文。")
    print(f"NEW OK restored=示範 backup={backup.name if backup.exists() else 'none'}")


def main():
    ap = argparse.ArgumentParser(description="開一篇空白的論文（示範論文收到 示範/）")
    ap.add_argument("--title", help="論文題目（中文可以）")
    ap.add_argument("--x", help="第一個變項的中文名字，例如 每天滑手機時間")
    ap.add_argument("--x-unit", help="第一個變項的單位，例如 小時")
    ap.add_argument("--y", help="第二個變項的中文名字，例如 每晚睡眠時間")
    ap.add_argument("--y-unit", help="第二個變項的單位，例如 分鐘")
    ap.add_argument("--restore", action="store_true", help="把 示範/ 裡的示範論文換回 source/（現在的 source/ 先備份）")
    ap.add_argument("--list-topics", action="store_true", help="列出現成題目")
    ap.add_argument("--topic", help="用現成題目開一篇（代號見 --list-topics）")
    a = ap.parse_args()
    if a.restore:
        restore()
        return
    if a.list_topics:
        list_topics()
        return
    chosen = None
    if a.topic is not None:
        if any(v for v in (a.title, a.x, a.x_unit, a.y, a.y_unit)):
            print("NEW FAILED: --topic 和 --title（或 --x、--y）只能擇一：用現成題目就只給 --topic，自己訂題目就不要給 --topic。")
            sys.exit(1)
        ts = {t["id"]: t for t in load_topics()}
        if a.topic not in ts:
            print(f"NEW FAILED: 沒有這個題目代號「{a.topic}」。可用的：{'、'.join(ts)}（uv run tools/new_paper.py --list-topics 看說明）")
            sys.exit(1)
        chosen = ts[a.topic]

    if is_skeleton():
        print("source/ 已經是一篇用 new_paper 開的論文了（有 source/topic.json），這次沒有改任何檔。\n"
              "想改題目：直接改 source/topic.json 和 main.tex 的題目。想重開一篇：先 uv run tools/new_paper.py --restore 換回示範（現在這篇會自動備份），再跑一次。")
        print("NEW SKIP: source/ 已經是空白骨架")
        sys.exit(1)
    if DEMO.exists():
        print("已經有 示範/ 資料夾，為了不覆蓋它，這次沒有改任何檔。\n"
              "想把示範換回來：uv run tools/new_paper.py --restore。想保留 示範/ 又開新的：請你自己（不是 AI）把 示範/ 改名（例如 示範-舊），再跑一次。")
        print("NEW SKIP: 示範/ 已經存在")
        sys.exit(1)
    if not all((SRC / p).exists() for p in PROGRAMS) or not (SKEL / "main.tex").exists():
        print("NEW FAILED: 找不到 source/ 的程式或 tools/skeleton/main.tex，這不是完整的預設資料夾。")
        sys.exit(1)

    custom = any(v for v in (a.x, a.x_unit, a.y, a.y_unit))
    if chosen is None and not custom and not a.title:
        chosen = {t["id"]: t for t in load_topics()}.get("phone-sleep")   # 不帶旗標＝--topic phone-sleep
    if chosen is not None:
        topic = dict(chosen["topic"])
    elif custom:
        topic = dict(GENERIC)
        topic["x_name"] = a.x or "第一個變項"
        topic["x_unit"] = a.x_unit or "單位"
        topic["y_name"] = a.y or "第二個變項"
        topic["y_unit"] = a.y_unit or "單位"
        topic["title"] = a.title or f"{topic['x_name']}與{topic['y_name']}"
    else:
        topic = dict(DEFAULT)   # 只給 --title：用預設題目的數字，換題目名
        topic["title"] = a.title
    topic = {"說明": README_TEXT, **topic}

    pdf = ROOT / "output" / "main.pdf"
    tmp_demo, tmp_src, old_src = ROOT / ".示範-準備中", ROOT / ".source-新", ROOT / ".source-舊"
    for d in (tmp_demo, tmp_src, old_src):
        if d.exists():
            shutil.rmtree(d)   # 上一次中途失敗留下的半套（這三個暫存資料夾只有這支程式會建）
    try:
        # 1. 先把示範「複製」到暫存的 示範/（原本的 source/ 還沒動）
        shutil.copytree(SRC, tmp_demo / "source")
        if pdf.exists():
            shutil.copy2(pdf, tmp_demo / "main.pdf")
        (tmp_demo / "這是什麼.txt").write_text(
            f"這裡是示範論文（大學生的睡眠時間與考試成績），{datetime.date.today().isoformat()} 由 tools/new_paper.py 收進來。\n"
            "source/ 是示範論文的原料；main.pdf 是收進來之前最後一次 build 的成品（有的話）。\n"
            "想再看示範怎麼寫，打開 示範/source/main.tex。\n", encoding="utf-8", newline="\n")
        # 2. 在暫存資料夾做好新的 source/
        tmp_src.mkdir()
        for p in PROGRAMS:
            shutil.copy2(SRC / p, tmp_src / p)
        (tmp_src / "abstracts").mkdir()
        (tmp_src / "data").mkdir()
        (tmp_src / "refs.bib").write_text(
            "% refs.bib：這篇論文可以引用的文獻（new_paper 開的時候是 0 篇）。\n"
            "% 只能用 uv run tools/papers.py add <DOI> 加（它會先去 Crossref 查，查得到才加），不要手寫或手改。\n"
            "% 加完跑 uv run tools/papers.py check 核對。\n", encoding="utf-8", newline="\n")
        (tmp_src / "topic.json").write_text(json.dumps(topic, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        tex = (SKEL / "main.tex").read_text(encoding="utf-8").replace("<<TITLE>>", tex_escape(topic["title"]))
        (tmp_src / "main.tex").write_text(tex, encoding="utf-8", newline="\n")
        # 3. 兩邊都確認做好了才換
        need = [tmp_demo / "source" / "main.tex", tmp_src / "main.tex", tmp_src / "topic.json", tmp_src / "refs.bib"] + [tmp_src / p for p in PROGRAMS]
        missing = [str(x.relative_to(ROOT)) for x in need if not x.is_file()]
        if missing:
            raise OSError("暫存資料夾少了：" + "、".join(missing))
    except Exception as e:
        for d in (tmp_demo, tmp_src):
            if d.exists():
                shutil.rmtree(d, ignore_errors=True)
        print(f"NEW FAILED: 準備新論文時出錯（{e}），已經清掉做到一半的暫存資料夾，source/ 沒有動。"
              "常見原因：有檔案被別的程式（例如 PDF 閱讀器、編輯器）開著。關掉再跑一次。")
        sys.exit(1)
    try:
        SRC.rename(old_src)
        try:
            tmp_src.rename(SRC)
        except Exception:
            old_src.rename(SRC)   # 換不過去就換回來
            raise
        tmp_demo.rename(DEMO)
    except Exception as e:
        for d in (tmp_demo, tmp_src):
            if d.exists():
                shutil.rmtree(d, ignore_errors=True)
        if old_src.exists() and not SRC.exists():
            old_src.rename(SRC)
        print(f"NEW FAILED: 換資料夾時出錯（{e}），source/ 維持原樣。常見原因：source/ 裡有檔案被別的程式開著。關掉再跑一次。")
        sys.exit(1)
    shutil.rmtree(old_src, ignore_errors=True)   # 舊的 source/ 已經完整複製在 示範/source/
    out = ROOT / "output"
    if out.exists():
        shutil.rmtree(out, ignore_errors=True)   # 舊的成品是示範論文的，留著會搞混（PDF 已經收進 示範/）

    print(f"示範論文收到 示範/（source/{'、main.pdf' if (DEMO / 'main.pdf').exists() else ''}）。")
    print("新的 source/：main.tex（空白骨架）、refs.bib（0 篇）、abstracts/（空的）、data/（空的）、topic.json、make_data.py、analyze.py、fig1.gp")
    print(f"題目：{topic['title']}；第一個變項：{topic['x_name']}（{topic['x_unit']}），第二個變項：{topic['y_name']}（{topic['y_unit']}）")
    if custom:
        print("注意：數字設定先用通用值（第一個變項 0 到 10、第二個變項 0 到 100），英文軸標是 Variable X／Y；"
              "請打開 source/topic.json 改成合理的範圍和英文軸標。")
    if chosen is not None:
        print(f"建議的英文搜尋關鍵字：{'；'.join(chosen.get('keywords', []))}")
    print("數字設定在 source/topic.json，要改先改它（欄位說明見 AGENTS.md〈換題目〉），再做資料。")
    print("下一步：uv run tools/papers.py search \"英文關鍵字\" 找文獻；uv run source/make_data.py 做練習資料。")
    print(f"NEW OK title={topic['title']} refs=0")


if __name__ == "__main__":
    main()
