"""算出論文要用的所有數字：讀 source/data/practice_data.csv，寫到 output/。

    output/numbers.tex     論文裡的數字，每個數字一個代號（例如 \\Rval＝相關係數），論文只准用代號
    output/table1.tex      表 1：兩個變項的平均、標準差、最小、最大
    output/fig1_points.dat、fig1_line.dat、fig1_labels.gp   給 gnuplot 畫圖 1 的資料

平常不用自己跑：build.py 會先跑這支。網頁版（tools/data-tool.html）用同樣的算法，
同一份資料算出來的 numbers.tex、table1.tex 一個字都不差。
只用 Python 內建模組，不用裝任何套件。
"""
import math
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "source" / "data" / "practice_data.csv"
OUT = ROOT / "output"

# ===== 設定：兩個變項在論文裡叫什麼（換題目就改這裡） =====
X_COL, Y_COL = "sleep_hours", "score"
X_NAME, X_UNIT, X_LABEL_EN = "每晚平均睡眠時間", "小時", "Sleep per night (hours)"
Y_NAME, Y_UNIT, Y_LABEL_EN = "期中考分數", "分", "Exam score (points)"
X_DEC, Y_DEC = 1, 0        # 原始資料的小數位數（表 1 的最小、最大照這個印）
Y_MIN_AXIS, Y_MAX_AXIS = 0, 100   # 圖 1 的 Y 軸範圍：從最低可能值畫到最高（不截斷；W12 學過截斷的圖會騙人）
# =========================================================

TOPIC = ROOT / "source" / "topic.json"   # 有這個檔（tools/new_paper.py 開的新論文）就照它的設定；沒有就用上面的示範設定


def load_topic(path=TOPIC):
    """讀 source/topic.json，把名稱、單位、英文軸標、Y 軸範圍換成它寫的值。"""
    global X_COL, Y_COL, X_NAME, X_UNIT, X_LABEL_EN, Y_NAME, Y_UNIT, Y_LABEL_EN, Y_MIN_AXIS, Y_MAX_AXIS
    if not path.exists():
        return False
    import json
    t = json.loads(path.read_text(encoding="utf-8-sig"))
    X_COL, Y_COL = str(t["x_col"]), str(t["y_col"])
    X_NAME, X_UNIT, X_LABEL_EN = str(t["x_name"]), str(t["x_unit"]), str(t["x_label_en"])
    Y_NAME, Y_UNIT, Y_LABEL_EN = str(t["y_name"]), str(t["y_unit"]), str(t["y_label_en"])
    Y_MIN_AXIS, Y_MAX_AXIS = int(t["y_min"]), int(t["y_max"])
    return True

Z975 = 1.959963984540054   # 95% 信賴區間用的常數（設計上的固定值）


def fmt(x, d):
    """四捨五入到 d 位（0.125 → 0.13，跟 Excel 一樣）。"""
    q = Decimal(1).scaleb(-d)
    return str(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def lgamma(z):
    """Lanczos 近似的 ln Γ(z)。網頁版照抄同一組係數，兩邊算出來一樣。"""
    g = 7
    c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313,
         -176.61503916999185, 12.507343278686905, -0.13857109526572012,
         9.9843695780195716e-6, 1.5056327351493116e-7]
    z -= 1
    x = c[0]
    for i in range(1, g + 2):
        x += c[i] / (z + i)
    t = z + g + 0.5
    return 0.5 * math.log(2 * math.pi) + (z + 0.5) * math.log(t) - t + math.log(x)


def betacf(a, b, x):
    """不完全 beta 函數的連分數（Numerical Recipes 的 Lentz 法）。"""
    fpmin = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1 / d
    h = d
    for m in range(1, 301):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 3e-16:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * betacf(a, b, x) / a
    return 1 - bt * betacf(b, a, 1 - x) / b


def read_rows(text):
    lines = [ln for ln in text.replace("﻿", "").splitlines() if ln.strip() and not ln.startswith("#")]
    head = [h.strip() for h in lines[0].split(",")]
    if X_COL not in head or Y_COL not in head:
        raise ValueError(f"資料第一列要有 {X_COL} 和 {Y_COL} 兩欄，現在是：{','.join(head)}")
    ix, iy = head.index(X_COL), head.index(Y_COL)
    xs, ys = [], []
    for n, ln in enumerate(lines[1:], start=2):
        cells = [c.strip() for c in ln.split(",")]
        try:
            xs.append(float(cells[ix]))
            ys.append(float(cells[iy]))
        except (ValueError, IndexError):
            raise ValueError(f"資料第 {n} 列讀不出數字：{ln}")
    seed = re.search(r"種子 (\d+)", text)
    return xs, ys, (seed.group(1) if seed else "")


def stats(xs, ys):
    n = len(xs)
    # 用最普通的一個一個加（不用 sum()：Python 3.12 起 sum() 會做誤差補償，網頁版沒有，最後一位會不一樣）
    sx = sy = sxx = syy = sxy = 0.0
    for x in xs:
        sx += x
    for y in ys:
        sy += y
    mx, my = sx / n, sy / n
    for x in xs:
        sxx += (x - mx) * (x - mx)
    for y in ys:
        syy += (y - my) * (y - my)
    for x, y in zip(xs, ys):
        sxy += (x - mx) * (y - my)
    r = sxy / math.sqrt(sxx * syy)
    df = n - 2
    t = r * math.sqrt(df / (1 - r * r))
    p = betai(df / 2, 0.5, df / (df + t * t))
    z = 0.5 * math.log((1 + r) / (1 - r))
    se = 1 / math.sqrt(n - 3)
    slope = sxy / sxx
    return dict(n=n, mx=mx, my=my, sdx=math.sqrt(sxx / (n - 1)), sdy=math.sqrt(syy / (n - 1)),
                minx=min(xs), maxx=max(xs), miny=min(ys), maxy=max(ys), r=r, t=t, df=df, p=p,
                rlo=math.tanh(z - Z975 * se), rhi=math.tanh(z + Z975 * se),
                slope=slope, icpt=my - slope * mx)


def pstr(p):
    """p 值：小於 0.001 寫「< 0.001」，其他寫「= 0.012」這樣。"""
    return "< 0.001" if p < 0.0005 else "= " + fmt(p, 3)


def numbers_tex(s, seed):
    rows = [
        ("Seed", seed, "練習資料的種子"),
        ("Ntotal", str(s["n"]), "人數"),
        ("XName", X_NAME, "第一個變項的名字"), ("XUnit", X_UNIT, "第一個變項的單位"),
        ("YName", Y_NAME, "第二個變項的名字"), ("YUnit", Y_UNIT, "第二個變項的單位"),
        ("XMean", fmt(s["mx"], 2), "第一個變項的平均"), ("XSD", fmt(s["sdx"], 2), "第一個變項的標準差"),
        ("XMin", fmt(s["minx"], X_DEC), "第一個變項的最小值"), ("XMax", fmt(s["maxx"], X_DEC), "第一個變項的最大值"),
        ("YMean", fmt(s["my"], 1), "第二個變項的平均"), ("YSD", fmt(s["sdy"], 1), "第二個變項的標準差"),
        ("YMin", fmt(s["miny"], Y_DEC), "第二個變項的最小值"), ("YMax", fmt(s["maxy"], Y_DEC), "第二個變項的最大值"),
        ("Rval", fmt(s["r"], 2), "皮爾森相關係數 r"),
        ("Rlow", fmt(s["rlo"], 2), "r 的 95% 信賴區間下限"), ("Rhigh", fmt(s["rhi"], 2), "r 的 95% 信賴區間上限"),
        ("Tval", fmt(s["t"], 2), "t 值"), ("DF", str(s["df"]), "自由度"),
        ("Pval", pstr(s["p"]), "p 值（含 = 或 <）"),
        ("Rsq", fmt(s["r"] * s["r"] * 100, 1), "r 平方（百分比）：第二個變項的差異有多少跟第一個變項一起變"),
        ("Slope", fmt(s["slope"], 2), "迴歸斜率：第一個變項每多 1 單位，第二個變項平均多幾單位"),
        ("Intercept", fmt(s["icpt"], 1), "迴歸截距"),
    ]
    out = ["% numbers.tex：analyze.py 從資料算出來的，不要手改；要改就改資料或 analyze.py，再跑 build。",
           "% 論文裡的結果數字一律用這些代號，不准自己打數字。"]
    for name, val, note in rows:
        out.append(f"\\newcommand{{\\{name}}}{{{val}}}% {note}")
    return "\n".join(out) + "\n"


def table1_tex(s):
    return "\n".join([
        "% table1.tex：analyze.py 產生，不要手改。",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "變項 & 平均 & 標準差 & 最小 & 最大 \\\\",
        "\\midrule",
        f"{X_NAME}（{X_UNIT}） & {fmt(s['mx'], 2)} & {fmt(s['sdx'], 2)} & {fmt(s['minx'], X_DEC)} & {fmt(s['maxx'], X_DEC)} \\\\",
        f"{Y_NAME}（{Y_UNIT}） & {fmt(s['my'], 1)} & {fmt(s['sdy'], 1)} & {fmt(s['miny'], Y_DEC)} & {fmt(s['maxy'], Y_DEC)} \\\\",
        "\\bottomrule",
        "\\end{tabular}",
    ]) + "\n"


def main():
    try:
        load_topic()
    except (ValueError, KeyError) as e:
        print(f"source/topic.json 讀不懂（{e}）。請照 AGENTS.md〈換題目〉的欄位改，數字不要加引號。", file=sys.stderr)
        sys.exit(3)
    if not DATA.exists():
        print(f"找不到資料檔 {DATA.relative_to(ROOT).as_posix()}。先跑 uv run source/make_data.py 做一份練習資料。", file=sys.stderr)
        sys.exit(3)
    text = DATA.read_text(encoding="utf-8")
    try:
        xs, ys, seed = read_rows(text)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(3)
    if len(xs) < 10:
        print("資料不到 10 筆，算不出可以看的相關。", file=sys.stderr)
        sys.exit(3)
    s = stats(xs, ys)
    OUT.mkdir(exist_ok=True)
    (OUT / "numbers.tex").write_text(numbers_tex(s, seed), encoding="utf-8", newline="\n")
    (OUT / "table1.tex").write_text(table1_tex(s), encoding="utf-8", newline="\n")
    (OUT / "fig1_points.dat").write_text("".join(f"{x} {y}\n" for x, y in zip(xs, ys)), encoding="utf-8", newline="\n")
    lo, hi = s["minx"], s["maxx"]
    (OUT / "fig1_line.dat").write_text(
        f"{lo} {s['icpt'] + s['slope'] * lo:.4f}\n{hi} {s['icpt'] + s['slope'] * hi:.4f}\n", encoding="utf-8", newline="\n")
    (OUT / "fig1_labels.gp").write_text(
        f"xlab = '{X_LABEL_EN.replace(chr(39), '')}'\nylab = '{Y_LABEL_EN.replace(chr(39), '')}'\nttl = 'PRACTICE DATA, not a real survey (n = {s['n']})'\n"
        f"ylo = {Y_MIN_AXIS}\nyhi = {Y_MAX_AXIS}\n", encoding="utf-8", newline="\n")
    print(f"  {s['n']} 筆；r = {fmt(s['r'], 2)}，p {pstr(s['p'])}；寫好 output/numbers.tex、table1.tex、fig1 資料")


if __name__ == "__main__":
    main()
