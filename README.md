# w13-paper-kit：預設資料夾——把工具接到 AI 上，從空的開始寫一篇小論文

《資訊科技與應用》W13。這個資料夾裝好了寫小論文會用到的工具，每一樣都能讓 AI agent 用**命令列**（或 **MCP**）叫到：**檢查工具 → 搜文獻、加文獻 → 做一份練習資料 → 算數字、畫圖 → 編成 PDF**。
裡面已經有一篇示範論文（大學生的睡眠時間與考試成績）；也可以開一篇空白的，從搜文獻開始做。

> ⚠️ 這裡的資料是**練習資料**：電腦用亂數產生，不是真的調查，不能當研究證據。論文裡一定要寫明。

## 貼給任何一個 agent 的第一句話

用 Codex、Claude Code、Antigravity 或其他 agent 打開這個資料夾，貼這一句：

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
| `給AI的話.txt` | 一段一段複製去問 AI 的句子（路線 A、B） | 你 |
| `build.py` | 一個指令跑完：算數字 → 畫圖 → 檢查 → 排版 PDF → 打包給 Overleaf | AI（`uv run build.py`） |
| `tools/doctor.py` | 檢查工具齊不齊，最後一行 `DOCTOR OK` 就可以開始 | AI |
| `tools/papers.py` | 搜文獻、看一篇的摘要、加進 `refs.bib`、核對；每一篇都是去 Crossref（公開的學術書目資料庫）查回來的 | AI |
| `tools/new_paper.py` | 開一篇空白的論文（示範收到 `示範/`；`--list-topics` 列現成題目、`--topic` 選一個；`--restore` 換回示範） | AI |
| `tools/topics.json` | 四個現成題目（變項、單位、數字設定、建議關鍵字） | new_paper.py |
| `tools/paper_mcp.py`、`.mcp.json` | 同一批工具的 MCP 版（伺服器名 `paper-kit`） | AI（選做） |
| `tools/offline_pack.json` | 連不上 Crossref 時用的離線候選（2026-11-30 抓的真紀錄） | papers.py |
| `tools/data-tool.html` | 網頁版：沒有 Python 的電腦也能做資料、算數字、畫圖 1（路線 B） | 你（瀏覽器打開） |
| `tools/skeleton/` | 空白論文的骨架 | new_paper.py |
| `source/` | 論文的原料：`main.tex`（本文）、`refs.bib`（文獻）、`make_data.py`、`analyze.py`、`fig1.gp`、`data/`；新論文另有 `topic.json`、`abstracts/` | AI 改、你讀 |
| `練習/` | 兩個抓錯練習：AI 給的文獻清單（有編的）、AI 寫錯的討論（有 5 個錯） | 你 |
| `output/` | build 做出來的成品（PDF、overleaf.zip……），每次重做 | 你看 |

## 兩條路線，最後都做出 PDF

**路線 A：自己筆電有 AI agent** → 照上面那句話開始，再照 `給AI的話.txt` A1–A9（含 A8b）。
**路線 B：教室電腦（不能裝東西）** → Overleaf 上傳 `w13-overleaf.zip`、用網頁小工具做資料與找文獻、聊天 AI 一次改一節（`給AI的話.txt` 的 B1–B3；B1 是一段規則短版，整段貼給它）。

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
