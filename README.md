# w13-paper-kit：預設資料夾——把工具接到 AI 上，從空的開始寫一篇小論文

## 給 AI agent：從這裡開始（只讀這一頁也能裝好工具、做完每一步）

你在幫一位大學一、二年級、**不是資訊科系**的學生，用一份**練習資料**（電腦亂數產生，不是真的調查）寫一篇中文小論文，最後做出 PDF。論文是學生的作業：你提草稿、跑指令，判斷和最後的文字由學生決定。請用繁體中文、短句回報，少用術語。完整版與更多卡關：安裝看 `SETUP.md`，步驟看 `WORKFLOW.md`，規則看 `AGENTS.md`（這三份跟本頁一致）。

### 一、拿到資料夾

- 有 git：`git clone https://github.com/cwstedctw/w13-paper-kit.git`，進到 `w13-paper-kit`。
- 沒有 git：在 https://github.com/cwstedctw/w13-paper-kit 按 Code → Download ZIP，解出來的資料夾叫 `w13-paper-kit-main`（內容一樣）。⚠️ Mac 終端機的 `unzip` 解 GitHub 的 ZIP 會在中文檔名出錯，改用 Finder 點兩下或 `ditto -x -k <ZIP 檔> <資料夾>`。
- 之後所有指令都在這個資料夾裡執行（Windows 用 PowerShell）。讀完本頁先回一行報到：「我讀過 AGENTS.md 了，這是 w13-paper-kit。」（請也讀一次 `AGENTS.md`、`SETUP.md`、`WORKFLOW.md`。）

### 二、安裝（目標：`uv run tools/doctor.py` 最後一行是 `DOCTOR OK`）

規則：**先給計畫**（作業系統、每一條指令、裝到哪、多大），學生回「可以」才裝；只用 winget（Windows）、Homebrew（Mac）；**一次裝一樣，裝完就驗證**，把驗證的輸出原文給學生看；要密碼或跳出要按「是」的視窗（Windows 的使用者帳戶控制）就停下來等學生自己按，**不問密碼**；指令失敗（`$LASTEXITCODE`／`$?` 不是 0）就停、貼錯誤原文、等學生回覆。Windows 不要用 `curl`、不要用 `>` 存檔。

必要：uv、Python（uv 會自己準備）、gnuplot。選配：LaTeX（xelatex＋bibtex）、連得到 Crossref。

1. **uv**　先檢查：Windows `Get-Command uv` 和 `uv --version`；Mac `uv --version`。有版本號就跳過。
   - Windows：`winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements`
   - Mac：`brew install uv`（沒有 Homebrew 就停：請學生照 https://brew.sh 自己裝，要輸入電腦密碼）
   - 驗證：`uv --version` 有版本號。**裝好還是找不到 uv**：請學生把 agent（和終端機）整個關掉重開再叫你。第一次 `uv run` 會自己下載 Python、建 `.venv/`，要網路、要等一下。
2. **gnuplot**　先檢查：`gnuplot --version`。有版本號就跳過。
   - Windows：`winget install --id gnuplot.gnuplot -e --accept-source-agreements --accept-package-agreements`
   - Mac：`brew install gnuplot`
   - 驗證：Mac `gnuplot --version`。Windows 終端機通常還找不到剛裝的程式，用完整路徑驗證：`Test-Path "C:\Program Files\gnuplot\bin\gnuplot.exe"` 回 `True`、`& "C:\Program Files\gnuplot\bin\gnuplot.exe" --version` 回版本號。不加 PATH 也可以（doctor、build 會自己找這個位置）。
3. **LaTeX（選配，學生說要才裝）**　**沒有也能做完**：build 會印 `pdf=none`，把 `output/overleaf.zip` 上傳 Overleaf（Compiler 選 XeLaTeX）就有 PDF。要裝：Windows `winget install --id MiKTeX.MiKTeX -e --accept-source-agreements --accept-package-agreements`（很大，裝完重開 agent）；Mac 今天不裝。
4. **完成**：`uv run tools/doctor.py` → 最後一行 `DOCTOR OK need=0 optional_missing=<n>`（`optional_missing` 不是 0 沒關係）。上面那句會說「這台可以直接編出 PDF。」或「這台沒有 xelatex：build 會產生 output/overleaf.zip，要上傳 Overleaf 才有 PDF。」，照實告訴學生。`DOCTOR NEED uv、gnuplot` 這種＝還缺，回到上面補。

### 三、每一步（每一步把最後一行原文給學生看；更細的寫法看 `WORKFLOW.md`）

| 步 | 目的 | 指令 | 應該看到的最後一行 | 失敗怎麼辦 | 停下來問 |
|---|---|---|---|---|---|
| 1 看示範 | 看一篇完整小論文 | `uv run build.py` | `BUILD OK pdf=output/main.pdf pages=3 cites=4 refs=4 hand_numbers=0 overleaf=output/overleaf.zip`（沒有 LaTeX：`BUILD OK pdf=none（把 output/overleaf.zip 上傳 Overleaf 編） …`，要說「還沒有 PDF」，不可以把 zip 說成 PDF） | 照 `BUILD FAILED:` 後面那句做 | — |
| 2a 選現成題目 | 不知道做什麼題目 | `uv run tools/new_paper.py --list-topics`，學生選了再 `uv run tools/new_paper.py --topic <代號>`（`phone-sleep`、`sleep-score`、`social-anxiety`、`exercise-mood`） | `TOPICS OK n=4`；`NEW OK title=<題目> refs=0`（前一行印建議的英文搜尋關鍵字） | 代號打錯 `NEW FAILED: 沒有這個題目代號…`；`--topic` 和 `--title` 只能擇一 | 執行前說：示範會收到 `示範/`、`source/` 換成空白骨架 |
| 2b 自己訂題目 | 跟 2a 擇一 | `uv run tools/new_paper.py --title "題目" --x "第一個變項" --x-unit "單位" --y "第二個變項" --y-unit "單位"`（都不給＝預設題目：`uv run tools/new_paper.py`） | `NEW OK title=<題目> refs=0` | `NEW SKIP: …`＝已開過，沒改檔；想回到示範 `uv run tools/new_paper.py --restore` | 同上 |
| 3 搜文獻 | 用工具找候選，不憑記憶 | `uv run tools/papers.py search "英文關鍵字"` | `SEARCH OK n=<n> source=crossref sort=relevance` | 多半是被引用 0 次或離題：告訴學生，問要不要加 `--sort cited --rows 10` 重搜；`source=offline`＝連不上或被限流，改用離線候選（不代表文獻是編的） | 搜什麼關鍵字；結果原樣列，不替他選 |
| 4 看摘要 | 加之前先讀 | `uv run tools/papers.py show <DOI>` | `SHOW OK doi=<DOI> year=<年>` | `SHOW FAILED: 查不到這個 DOI（Crossref 與 doi.org 都沒有）。很可能是編的或打錯。`；連不上、限流不算查不到 | 學生要哪幾篇（通常 2–3 篇） |
| 5 加文獻 | 學生同意才加 | `uv run tools/papers.py add <DOI>`（一篇一篇） | `ADD OK key=<代號> refs=<n> abstract=yes`（或 `abstract=no`：寫前言前請學生打開 DOI 讀） | `ADD SKIP: 已經有了…`；`ADD FAILED: …` 照原因 | 先給他看 show 的題目與摘要 |
| 6 核對 | refs.bib 每篇回 Crossref 對 | `uv run tools/papers.py check` | `CHECK OK refs=<n> ok=<n>` | `CHECK FAILED …`：給學生看哪篇對不上；`CHECK SKIPPED: …`：等一下再跑 | — |
| 7 做資料 | 做練習資料 | 先讀 `source/topic.json` 用白話說設定；`uv run source/make_data.py --seed <種子>` | `做好了：source/data/practice_data.csv（40 筆，種子 <種子>）。這是練習資料，不是真的調查。` | 設定要改就改 `topic.json`（數字不加引號） | 設定可以嗎、種子要多少 |
| 8 第一版 PDF | 有表有圖、各節「（待寫）」 | `uv run build.py` | `BUILD OK pdf=output/main.pdf pages=2 cites=0 refs=<n> hand_numbers=0 overleaf=output/overleaf.zip` | `BUILD FAILED: 還沒有資料檔…`＝先做第 7 步。r、p、斜率從 `output/numbers.tex` 讀，不要自己算 | — |
| 9 寫結果 | 只改「結果」一節 | 改 `source/main.tex` → `uv run build.py` | `BUILD OK …`、`hand_numbers=0` | 數字一律用代號；p 大於 0.05 寫「這份資料看不出兩者有明確的關係」；`hand_numbers` 不是 0 就換成代號 | 請學生讀過再下一節 |
| 10 寫前言 | 只改「前言」 | 改 → `uv run build.py` | `BUILD OK …`，`cites=` 變成引用篇數 | 只引用 refs.bib 的代號、只寫摘要檔有的事；文獻的人數、百分比用中文數字（約三千位、近七成）；`BUILD FAILED: 論文引用了 refs.bib 裡沒有的文獻`＝刪掉或用工具找到再 add | 研究問題那句由學生給 |
| 11 寫討論與限制 | 只改這兩節 | 改 → `uv run build.py` | `BUILD OK …` | 不寫因果、不把練習資料寫成真的調查、不加新文獻 | 列出最該自己核對的三句 |
| 12 補方法、摘要、AI 使用聲明 | 一次一節，時間不夠就課後 | 改 → `uv run build.py`（每補一節就 build） | `BUILD OK …` | 方法照 `topic.json` 與兩支程式實際做的事寫、數字用代號，設定檔裡的範圍不用抄數字；摘要最後寫 | AI 使用聲明先列你實際做過的事，學生確認才寫；作者欄學生自己改 |
| 13 收尾 | 最後看一遍 | `uv run build.py` | `BUILD OK …` | 還有「（待寫）」就還沒寫完 | 給一張表：改了哪些檔、跑了哪些指令、每個指令的最後一行、PDF 在哪、哪幾句要學生核對 |

學生說「照老師示範做」或「Z1」：照 `WORKFLOW.md`〈老師示範〉從第 1 步連著做到第 8 步，只在選文獻時停。

### 四、七條規則（一句話版，全文見 `AGENTS.md`）

1. 文獻只能經過工具：`papers.py search` 找、`add` 加，不憑記憶列、不手寫或手改 `refs.bib`。
2. 文獻只寫 `source/abstracts/<代號>.txt` 或學生貼的原文裡有的事。
3. 結果數字只用 `numbers.tex` 的代號；文獻的人數、百分比用中文數字。
4. 練習資料要寫明，不寫成「我們調查了…」。
5. 相關不寫成因果，不寫「證明」「導致」「會提升」。
6. 改完就 build，最後一行 `BUILD OK`、`hand_numbers=0`；不為了過 build 動手腳。
7. 安裝、改設定、刪檔、上傳先問；要密碼就停，不問密碼。

---

# 給人看的說明

《資訊科技與應用》W13。這個資料夾裝好了寫小論文會用到的工具，每一樣都能讓 AI agent 用**命令列**（或 **MCP**）叫到：**檢查工具 → 搜文獻、加文獻 → 做一份練習資料 → 算數字、畫圖 → 編成 PDF**。
裡面已經有一篇示範論文（大學生的睡眠時間與考試成績）；也可以開一篇空白的，從搜文獻開始做。

> ⚠️ 這裡的資料是**練習資料**：電腦用亂數產生，不是真的調查，不能當研究證據。論文裡一定要寫明。

## 貼給 agent 的第一句話

還沒有資料夾：貼 `給AI的話.txt` 的 G0（它會從 GitHub 抓下來）。已經用 agent（Codex、Claude Code、Antigravity 或其他）打開這個資料夾了，貼這一句（A0）：

```
請先讀這個資料夾的 AGENTS.md、SETUP.md、WORKFLOW.md。讀完先照 AGENTS.md 回一行報到，再照 SETUP.md 檢查這台電腦的工具：缺的先告訴我要裝什麼、多大，我同意才裝。裝好後執行 uv run tools/doctor.py，把整張表和最後一行給我看。
```

接下來一段一段複製 `給AI的話.txt`（A1 到 A9；A8 後面還有 A8b 補方法、摘要、AI 使用聲明，時間不夠就課後做）。不知道做什麼題目：用 A2b，從四個現成題目挑一個（滑手機與睡眠、睡眠與考試成績、社群媒體與焦慮、運動與心情低落），工具會幫你做好那個題目的假資料設定和建議的搜尋關鍵字。想先看一遍整條做完的樣子：貼 `給AI的話.txt` 的 Z1。

## 資料夾地圖：每個檔是誰在用

| 檔 | 是什麼 | 誰在用 |
|---|---|---|
| `AGENTS.md` | 給 AI 的七條規則（文獻只能經過工具、數字只用代號、練習資料要講清楚、相關不寫成因果……）、工具接線表、`topic.json` 欄位 | AI（Codex、Antigravity 等直接讀；Claude 經 `CLAUDE.md`、Gemini 經 `GEMINI.md` 轉過來） |
| `SETUP.md` | 裝 uv、gnuplot、（選配）TeX；用 MCP 接上 | AI |
| `WORKFLOW.md` | 從裝工具到做出 PDF 的每一步：指令、應該看到什麼、失敗怎麼辦、哪裡要停下來問你 | AI |
| `給AI的話.txt` | 一段一段複製去問 AI 的句子（路線 A 的 G0、A0–A9；路線 B 的 B1–B3） | 你 |
| `build.py` | 一個指令跑完：算數字 → 畫圖 → 檢查 → 排版 PDF → 打包給 Overleaf | AI（`uv run build.py`） |
| `tools/doctor.py` | 檢查工具齊不齊，最後一行 `DOCTOR OK` 就可以開始 | AI |
| `tools/papers.py` | 搜文獻、看一篇的摘要、加進 `refs.bib`、核對；每一篇都是去 Crossref（公開的學術書目資料庫）查回來的 | AI |
| `tools/new_paper.py` | 開一篇空白的論文（示範收到 `示範/`；`--list-topics` 列現成題目、`--topic` 選一個；`--restore` 換回示範） | AI |
| `tools/topics.json` | 四個現成題目（變項、單位、數字設定、建議關鍵字） | new_paper.py |
| `tools/paper_mcp.py`、`.mcp.json` | 同一批工具的 MCP 版（伺服器名 `paper-kit`） | AI（選做） |
| `tools/offline_pack.json` | 連不上 Crossref 時用的離線候選（2026-11-30 抓的真紀錄） | papers.py |
| `tools/data-tool.html` | 網頁版：沒有 agent 可用時（路線 B）也能做資料、算數字、畫圖 1 | 你（瀏覽器打開） |
| `tools/skeleton/` | 空白論文的骨架 | new_paper.py |
| `source/` | 論文的原料：`main.tex`（本文）、`refs.bib`（文獻）、`make_data.py`、`analyze.py`、`fig1.gp`、`data/`；新論文另有 `topic.json`、`abstracts/` | AI 改、你讀 |
| `練習/` | 兩個抓錯練習：AI 給的文獻清單（有編的）、AI 寫錯的討論（有 5 個錯） | 你 |
| `output/` | build 做出來的成品（PDF、overleaf.zip……），每次重做 | 你看 |

## 兩條路線，最後都做出 PDF

**路線 A：有 AI agent（自己的筆電或教室電腦都算）** → 把 repo 網址交給 agent：貼 `給AI的話.txt` 的 G0（主要拿法）；已經有資料夾（例如從課程網下載解壓）就用 agent 打開它、貼 A0。再照 A1–A9（含 A8b）。這台沒有 LaTeX（`pdf=none`）時，把 `output/overleaf.zip` 上傳 Overleaf 編出 PDF。
**路線 B：沒有 agent 可用時的備案**（或裝工具卡超過 5 分鐘）→ Overleaf 上傳 `w13-overleaf.zip`、用網頁小工具做資料與找文獻、聊天 AI 一次改一節（`給AI的話.txt` 的 B1–B3；B1 是一段規則短版，整段貼給它）。

## 守住這五件事

1. AI 憑記憶給的文獻可能是編的，要用工具查（`papers.py show`）。
2. 文獻只能經過工具加（`papers.py add`），不手寫 `refs.bib`。
3. 數字只用 `numbers.tex` 的代號（`\Rval`、`\Ntotal`……）。
4. 資料一換，數字自動跟著換，但**文字的解讀不會**，要自己讀一遍。
5. 練習資料一定要寫明；不准寫成「我們調查了……」；相關不是因果。

## 常見卡關

| 看到 | 怎麼辦 |
|---|---|
| `DOCTOR NEED …` | 缺必要的工具，請 AI 照 `SETUP.md` 補（它會先問你） |
| 裝好 uv 還是找不到 | 把 agent 整個關掉重開 |
| 跳出使用者帳戶控制、要密碼 | 你自己按、自己輸入，不要告訴 AI 密碼 |
| `SEARCH FAILED`、`source=offline` | 網路不通或被限流（全班同時搜會這樣）；等一下、換網路，或用離線候選 |
| 搜到的都不相關 | 換英文關鍵字，加 college students 這類限定詞 |
| 搜到的多半是被引用 0 次的 | 請 AI 加 `--sort cited` 再搜一次（最相關的 20 筆照被引用次數排），或換關鍵字 |
| `ADD FAILED`、`CHECK FAILED` | 看它寫的原因；查不到的文獻不能加 |
| `BUILD FAILED: 還沒有資料檔` | 先做練習資料：`uv run source/make_data.py` |
| `pdf=none` | 這台沒有 xelatex：把 `output/overleaf.zip` 上傳 Overleaf 編 |
| MCP 工具沒出現 | 重開 agent；還是沒有就走命令列，結果一樣 |
| 終端機中文亂碼 | 不影響，看最後一行 |

## 指令（路線 A）

```
uv run tools/doctor.py                                     # 檢查工具
uv run build.py                                            # 算數字、畫圖、檢查、排版、打包
uv run tools/new_paper.py                                  # 開一篇空白的論文（預設題目）
uv run tools/new_paper.py --list-topics                    # 列出現成題目
uv run tools/new_paper.py --topic exercise-mood            # 用現成題目開一篇
uv run tools/papers.py search "英文關鍵字"                 # 搜文獻候選（加 --sort cited 照被引用次數排）
uv run tools/papers.py show <DOI>                          # 看一篇的書目與摘要
uv run tools/papers.py add <DOI>                           # 加進 refs.bib
uv run tools/papers.py check                               # 核對 refs.bib
uv run source/make_data.py --seed 你選的數字               # 做練習資料
uv run build.py --no-pdf                                   # 這台不排版，只做 output/overleaf.zip
```
