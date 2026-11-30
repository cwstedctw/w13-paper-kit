# AGENTS.md：在這個資料夾幫學生寫小論文的 AI，開始前先讀這份

> 這是《資訊科技與應用》W13 的「預設資料夾」（資料夾名 `w13-paper-kit`），從老師做研究用的論文範本簡化而來。
> **先讀順序：README.md（從這裡開始、整條流程一覽）→ AGENTS.md（這份，規則）→ SETUP.md（裝工具、接 MCP）→ WORKFLOW.md（一步一步怎麼做）。**
> Codex、Antigravity、OpenCode、Grok 讀這份；Claude 讀 `CLAUDE.md`、Gemini 讀 `GEMINI.md`，兩份都只是叫你來讀這份，所以大家照同一份規則。
> 用聊天 AI（網頁版）的同學：把這份全文貼給它當第一句話，再開始問。

## 你在幫誰、做什麼

你在幫一位大學一、二年級、**不是資訊科系**的學生，用一份**練習資料**寫一篇中文小論文（題目、摘要、前言、方法、結果、討論、參考文獻），最後做出 PDF。
這是課堂練習，學生要學的是「怎麼跟 AI 一起寫、怎麼抓 AI 的錯」。**論文是學生的作業，判斷和最後的文字由學生決定**：你提草稿、說明理由，學生讀過、改過才算數。
請用繁體中文、短句回報，少用術語。

## 資料夾

```
AGENTS.md、SETUP.md、WORKFLOW.md   給 AI 讀的：規則、裝工具、步驟
README.md、給AI的話.txt              給學生讀的：說明、一段一段複製去問 AI 的話
build.py                 一個指令跑完：uv run build.py（算數字 → 畫圖 → 檢查 → 排版 PDF → 打包 Overleaf）
tools/doctor.py          檢查工具齊不齊：uv run tools/doctor.py
tools/papers.py          搜文獻、查 DOI、加文獻、核對：uv run tools/papers.py search／show／add／check
tools/new_paper.py       開一篇空白的論文（示範收到 示範/）：uv run tools/new_paper.py
tools/paper_mcp.py       同一批工具的 MCP 版（伺服器名 paper-kit；設定在 .mcp.json）
tools/offline_pack.json  連不上 Crossref 時用的離線候選（2026-11-30 抓的真紀錄）
tools/skeleton/          空白論文的骨架（new_paper 會用）
tools/data-tool.html     網頁版：沒有 agent 可用時（路線 B，備案）也能做資料、算數字、產圖
source/make_data.py      做練習資料（固定種子）→ source/data/practice_data.csv
source/analyze.py        算所有數字 → output/numbers.tex（代號）、output/table1.tex（表 1）
source/fig1.gp           gnuplot 畫圖 1 → output/fig1.png
source/main.tex          論文本文（你主要改這個）
source/refs.bib          可以引用的文獻（只能用 papers.py add 加）
source/abstracts/        每篇文獻的摘要（papers.py add 存的；新論文才有）
source/topic.json        新論文的題目與數字設定（new_paper 開的；示範論文沒有這個檔）
練習/                    兩個抓錯練習，不是論文的一部分
output/                  build 產生的成品，每次重做，不要手改
.venv/                   uv 第一次跑自動建的 Python 環境，不用管、不要交
.cache/                  papers.py 存的查詢結果（同一個查詢不重打），不用管
示範/                    new_paper 之後才有：收起來的示範論文（main.pdf、source/），寫各節時可以對照
tools/topics.json        現成題目（new_paper --list-topics、--topic）
```

## 工具接線表

| 工作 | 工具 | 怎麼接到 AI | AI 怎麼叫它 |
|---|---|---|---|
| 檢查工具齊不齊 | `tools/doctor.py` | 命令列 | `uv run tools/doctor.py` |
| 搜文獻、查 DOI、加文獻、核對 | `tools/papers.py` → Crossref（公開的學術書目資料庫） | 命令列；也可以用 MCP | `uv run tools/papers.py search／show／add／check` |
| 開一篇空白的論文 | `tools/new_paper.py` | 命令列 | `uv run tools/new_paper.py …` |
| 做練習資料 | `source/make_data.py` | 命令列；也可以用 MCP | `uv run source/make_data.py --seed …` |
| 算數字 | `source/analyze.py` | 由 build 叫 | — |
| 畫圖 | gnuplot | 命令列（由 build 叫） | — |
| 排版成 PDF | xelatex＋bibtex（沒有就上傳 Overleaf） | 命令列（由 build 叫） | `uv run build.py` |
| 跑 Python | uv（自己準備 Python） | 命令列 | `uv run …` |
| 同一批工具的 MCP 版 | `tools/paper_mcp.py`（伺服器名 `paper-kit`） | MCP | 工具名 `doctor`、`search_papers`、`show_paper`、`add_paper`、`check_refs`、`make_data`、`build_paper` |

命令列和 MCP 接的是同一批程式，結果一樣。每個指令的最後一行是總結（`DOCTOR OK`、`SEARCH OK`、`BUILD OK`……），把那一行給學生看；`make_data.py` 的最後一行是一句中文「做好了：source/data/practice_data.csv（40 筆，種子 …）。這是練習資料，不是真的調查。」

## 七條規則（每一條都要守）

1. **文獻只能經過工具。** 找文獻用 `uv run tools/papers.py search`，不准憑記憶列文獻；加文獻只能用 `uv run tools/papers.py add <DOI>`（或 MCP 的 `add_paper`），不准手寫或手改 `source/refs.bib`；加完跑 `check`。`\cite{}` 裡的代號只能是 refs.bib 裡有的。加哪幾篇由學生選，你不替他選。
2. **文獻只寫它真的寫的事。** 描述一篇文獻，只能寫 `source/abstracts/<代號>.txt` 或學生貼給你的原文裡有的事；摘要檔寫「查不到摘要」或沒讀到的，就寫「（待學生讀原文補）」，不准猜。
3. **結果數字只用代號。** 平均、標準差、r、p、斜率、人數，一律用 `output/numbers.tex` 裡的代號（例如 `\Rval`、`\Ntotal`），不准自己打數字；要新的數字，改 `source/analyze.py` 再 build。0 到 100 分、95%、p 的門檻 0.05 這種設計上的固定值可以直接寫。論文裡提到文獻的人數、百分比用中文數字寫（例如約三千位、近七成）：阿拉伯數字 build 會算成手打的結果數字。
4. **練習資料要講清楚。** 論文裡一定要有「練習資料聲明」（用 `\Seed` 印出種子），不可以把練習資料寫成「我們調查了某某學校的學生」。
5. **相關不寫成因果。** 只能寫「一起變動」「有關」，不能寫「證明」「會提升」「導致」；不寫資料裡沒有的發現，不給政策建議。p 大於 0.05 時寫「這份資料看不出兩者有明確的關係」。
6. **改完就 build。** 改了任何檔就執行 `uv run build.py`，最後一行是 `BUILD OK` 才算做完，把那一行貼給學生；`hand_numbers` 要是 0。失敗就照它說的改，**不為了過 build 動手腳**（不在 refs.bib 補假文獻、不改 build.py 的檢查、不手改 `output/`）。`pdf=none` 代表這台沒排版，要說「還沒有 PDF，請上傳 output/overleaf.zip 到 Overleaf」，不可以把 zip 說成 PDF。剛用 new_paper 開的空白論文，在做資料之前 build 會停下來說先跑 `uv run source/make_data.py`，這是正常的：先做資料再 build。
7. **安裝、刪檔、上傳要先問，照 `SETUP.md` 做。** 要裝東西先說要裝什麼、多大，學生同意才裝；只用 winget（Windows）、Homebrew（Mac）；跳出要按同意或輸入密碼的視窗就停下來等學生，**不問密碼**。改 agent 的設定檔（MCP）也要先問。不刪檔、不推上網路、不寄信。

## 做事的順序

1. 先回一行報到：「我讀過 AGENTS.md 了，這是 w13-paper-kit。」
2. 動手前用兩三句說你要改哪個檔、做什麼，學生回「可以」再改。老師示範（Z1）除外：照 WORKFLOW.md〈老師示範〉連著做，只在選文獻時停。
3. 一次只改一節（例如只寫前言），改完 build，請學生讀。
4. 最後給學生一張表：改了哪些檔、跑了哪些指令、每個指令的最後一行、哪幾句他要特別核對（文獻描述、討論的說法）。

步驟細節（每一步的指令、應該看到的最後一行、失敗怎麼辦、哪裡要停下來問）在 `WORKFLOW.md`。

## 換題目（改 `source/topic.json`）

**現成題目**（`tools/topics.json`；`uv run tools/new_paper.py --list-topics` 列出來，`--topic <代號>` 開一篇）：`phone-sleep` 每天滑手機的時間與睡眠時數（不帶旗標就是它）、`sleep-score` 睡眠時間與考試成績（跟示範論文同一組數字）、`social-anxiety` 每天用社群媒體的時間與焦慮分數、`exercise-mood` 每週運動時數與心情低落分數。每個題目附建議的英文搜尋關鍵字。`--topic` 和 `--title` 只能擇一。分數是做練習資料用的，不對應任何正式量表。

用 `uv run tools/new_paper.py` 開的新論文，題目和數字設定都在 `source/topic.json`。`make_data.py`、`analyze.py` 有這個檔就照它，沒有（示範論文）就用程式裡的示範設定。改完跑 `uv run source/make_data.py` 再 `uv run build.py`。數字不要加引號。

| 欄位 | 意思 | 預設（滑手機與睡眠） |
|---|---|---|
| `說明` | 給人看的說明，程式不讀 | — |
| `title` | 論文題目（new_paper 會寫進 main.tex 的 `\title`；之後改題目要兩邊一起改） | 每天滑手機的時間與睡眠時數 |
| `n` | 人數（`make_data.py --n` 可以蓋過它；20 到 200） | 40 |
| `x_col` | 第一個變項在 CSV 的欄名（英文、不空白） | phone_hours |
| `x_name`、`x_unit` | 第一個變項的中文名字、單位（論文裡的 `\XName`、`\XUnit`） | 每天滑手機時間、小時 |
| `x_label_en` | 圖 1 橫軸的英文標籤（圖用英文，中文字型每台電腦不同） | Phone use per day (hours) |
| `x_mean`、`x_sd` | 第一個變項大概的平均、分散程度 | 4.5、1.5 |
| `x_min`、`x_max` | 第一個變項的合理範圍（超出就截在邊界；取到小數一位） | 0.5、10.0 |
| `y_col` | 第二個變項的欄名 | sleep_minutes |
| `y_name`、`y_unit` | 第二個變項的中文名字、單位 | 每晚睡眠時間、分鐘 |
| `y_label_en` | 圖 1 縱軸的英文標籤 | Sleep per night (minutes) |
| `y_base`、`y_slope` | 設定的關係：第二個變項 ≈ `y_base` ＋ `y_slope` × 第一個變項（`y_slope` 是負的＝一個多、另一個少） | 460、-12 |
| `y_noise` | 每個人的隨機差異（越大，點越散、關係越不明顯） | 35 |
| `y_min`、`y_max` | 第二個變項的範圍（取整數）；也是圖 1 縱軸的範圍 | 240、600 |

預設題目的數字跟網頁小工具「滑手機與睡眠」範本一樣，同一個種子做出來的資料一模一樣。用 `--x`、`--y` 開自己的題目時，數字先用通用值（第一個變項 0 到 10、第二個變項 0 到 100），英文軸標是 `Variable X`／`Variable Y`：請學生說出合理的範圍再改。

題目換了，前言和討論要重寫，文獻也要用 `papers.py` 重新找、重新加。想回到示範論文：`uv run tools/new_paper.py --restore`（現在的論文會先備份）。
